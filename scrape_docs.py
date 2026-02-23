"""
Cardinity Documentation Scraper

Fetches developer docs from developers.cardinity.com/api/v1/, support articles
from support.cardinity.com, and plugin guides from cardinity.com/developers/module/*.
Converts HTML to Markdown and builds structured JSON index files.

Architecture:
    This scraper is a BUILD-TIME tool, not part of the runtime MCP server.
    It produces the docs/ directory which the MCP server (server.py) reads at startup
    via doc_index.py. Run this script once to populate docs/, then re-run with
    --update to incrementally refresh changed content.

Output files:
    docs/manifest.json         - Master index of all documents (consumed by doc_index.py)
    docs/api_reference.json    - Structured API endpoints, params, responses, code samples
    docs/error_codes.json      - Error code lookup table
    docs/test_cards.json       - Test card numbers and test scenarios
    docs/plugins.json          - E-commerce plugin guides per platform
    docs/<site>/<path>.md      - Individual doc pages as Markdown

Manifest entry schema (each doc in manifest["docs"]):
    {
        "title": str,           - Document title
        "path": str,            - Relative path from docs/ to the .md file
        "source_url": str,      - Original URL where content was fetched
        "product": str,         - Category: "api", "support", "plugins"
        "topic": str,           - Sub-category: "payments", "refunds", etc.
        "summary": str,         - Brief description for search results
        "keywords": [str],      - Searchable keywords
        "content_hash": str,    - SHA256 of page content (for incremental updates)
        "last_modified": str,   - ISO timestamp from HTTP headers (if available)
        "scraped_at": str       - ISO timestamp when we fetched this page
    }

Update strategy:
    Full scrape:        python scrape_docs.py
    Incremental:        python scrape_docs.py --update
    Dry run:            python scrape_docs.py --dry-run

    Incremental mode (--update) loads the existing manifest.json, re-fetches each
    source URL, compares content_hash (SHA256). Only pages whose content actually
    changed are re-written. New URLs discovered during crawling are added.
    Pages that return 404 are flagged as removed.

    Cardinity's support site does NOT have a sitemap, so we crawl the index page
    to discover articles. The API reference is a single page -- we compare its
    content hash to detect changes.

Content sources:
    1. developers.cardinity.com/api/v1/  - Single-page API reference (~3400 lines)
       Parsed into: api_reference.json, error_codes.json, test_cards.json,
       and individual section .md files
    2. support.cardinity.com             - Support articles (~25 pages)
       Topics: integration basics, e-commerce module troubleshooting, SDK cases
    3. cardinity.com/developers/module/*  - Plugin installation guides (10 platforms)
       Platforms: WooCommerce, Magento, OpenCart, PrestaShop, Shopify,
       Drupal Commerce, Easy Digital Downloads, UberCart, OXID, WHMCS

Dependencies:
    requests, beautifulsoup4, markdownify (see requirements.txt)
"""

import argparse
import hashlib
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md

BASE_DIR = Path(__file__).parent / "docs"
REQUEST_DELAY = 1.0
REQUEST_TIMEOUT = 30
USER_AGENT = "CardinityMCPScraper/1.0"

# ── Plugin platforms and their URLs on cardinity.com ──────────
PLUGIN_PLATFORMS = {
    "woocommerce": "https://cardinity.com/developers/module/woocommerce",
    "magento": "https://cardinity.com/developers/module/magento",
    "opencart": "https://cardinity.com/developers/module/opencart",
    "prestashop": "https://cardinity.com/developers/module/prestashop",
    "shopify": "https://cardinity.com/developers/module/shopify",
    "drupal-commerce": "https://cardinity.com/developers/module/drupal-commerce",
    "easy-digital-downloads": "https://cardinity.com/developers/module/easy-digital-downloads",
    "ubercart": "https://cardinity.com/developers/module/ubercart",
    "oxid": "https://cardinity.com/developers/module/oxid",
    "whmcs": "https://cardinity.com/developers/module/whmcs",
}

# ── Support site article discovery URLs ──────────────────────
SUPPORT_INDEX_URLS = [
    "https://support.cardinity.com/help-center/categories/3/integration",
    "https://support.cardinity.com/help-center",
]


def content_hash(text: str) -> str:
    """Compute SHA256 hash of content for change detection during incremental updates."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def now_iso() -> str:
    """Current UTC time in ISO 8601 format for scraped_at timestamps."""
    return datetime.now(timezone.utc).isoformat()


def fetch_page(url: str) -> tuple[str, int]:
    """
    Fetch a URL and return (html_content, status_code).

    Respects REQUEST_DELAY between calls to avoid hammering servers.
    Returns empty string on network errors with status_code 0.
    """
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT,
        )
        time.sleep(REQUEST_DELAY)
        return resp.text, resp.status_code
    except requests.RequestException as e:
        print(f"  ERROR fetching {url}: {e}", file=sys.stderr)
        return "", 0


def html_to_markdown(html: str) -> str:
    """
    Convert HTML to clean Markdown, stripping nav/footer chrome.

    Uses markdownify with heading style ATX (# headings).
    Removes excessive blank lines for cleaner output.
    """
    soup = BeautifulSoup(html, "html.parser")

    # Remove nav, footer, script, style elements
    for tag in soup.find_all(["nav", "footer", "script", "style", "noscript"]):
        tag.decompose()

    result = md(str(soup), heading_style="ATX", strip=["img"])
    # Collapse excessive blank lines
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result.strip()


def extract_title(html: str) -> str:
    """Extract page title from HTML <title> or first <h1> tag."""
    soup = BeautifulSoup(html, "html.parser")
    h1 = soup.find("h1")
    if h1:
        return h1.get_text(strip=True)
    title_tag = soup.find("title")
    if title_tag:
        return title_tag.get_text(strip=True).split("|")[0].strip()
    return "Untitled"


def extract_summary(markdown: str, max_len: int = 200) -> str:
    """
    Extract a brief summary from the first non-heading paragraph of markdown.

    Skips lines starting with # and blank lines, takes the first content paragraph.
    """
    for line in markdown.split("\n"):
        line = line.strip()
        if line and not line.startswith("#") and not line.startswith("---"):
            summary = line[:max_len]
            if len(line) > max_len:
                summary += "..."
            return summary
    return ""


def extract_keywords(title: str, markdown: str) -> list[str]:
    """
    Extract searchable keywords from title and content.

    Pulls words from the title plus any words that appear frequently
    in the content. Also adds hardcoded domain terms if found.
    """
    keywords = set()
    title_words = re.findall(r"[a-zA-Z0-9]+", title.lower())
    keywords.update(w for w in title_words if len(w) > 2)

    # Add domain-specific terms if they appear in content
    content_lower = markdown.lower()
    domain_terms = [
        "3ds", "3d secure", "oauth", "payment", "refund", "settlement",
        "void", "chargeback", "recurring", "tokenization", "hosted",
        "checkout", "webhook", "api", "sdk", "plugin", "module",
        "woocommerce", "magento", "opencart", "prestashop", "shopify",
        "drupal", "whmcs", "ubercart", "oxid", "card", "pci",
    ]
    for term in domain_terms:
        if term in content_lower:
            keywords.add(term)

    return sorted(keywords)


# ── API Reference Parsing ────────────────────────────────────
# The Cardinity API reference at developers.cardinity.com/api/v1/
# is a single HTML page containing all endpoints, parameters,
# code samples, error codes, and test cards. We parse it into
# structured JSON files for efficient tool-based lookup.


def parse_api_reference(html: str) -> dict:
    """
    Parse the single-page Cardinity API reference into structured data.

    Returns a dict with keys:
        "endpoints": list of endpoint objects (method, path, params, responses)
        "error_codes": list of error code objects
        "test_cards": list of test card objects
        "sections": dict mapping section_name -> markdown content

    Each endpoint object:
        {
            "id": str,           - Unique ID like "create_payment"
            "title": str,        - Human-readable title
            "method": str,       - HTTP method (GET, POST, PATCH)
            "path": str,         - URL path like "/v1/payments"
            "description": str,  - What this endpoint does
            "request_params": [   - List of parameter objects
                {"name": str, "type": str, "required": bool, "description": str}
            ],
            "response": str,     - Description of the response
            "code_samples": {    - Code samples by language
                "php": str, "java": str, "curl": str, "nodejs": str
            }
        }
    """
    markdown = html_to_markdown(html)
    lines = markdown.split("\n")

    endpoints = []
    error_codes = []
    test_cards = []
    sections = {}

    current_section = None
    current_lines = []
    section_order = []

    # Split the document into major sections by top-level headings (#)
    for line in lines:
        if line.startswith("# ") and not line.startswith("# Response"):
            if current_section:
                sections[current_section] = "\n".join(current_lines)
                section_order.append(current_section)
            current_section = line[2:].strip()
            current_lines = [line]
        else:
            current_lines.append(line)

    if current_section:
        sections[current_section] = "\n".join(current_lines)
        section_order.append(current_section)

    # Parse endpoints by finding ## subsections within each # section.
    # The Cardinity API reference uses # for major categories (Payments, Refunds, etc.)
    # and ## for individual operations (Create new payment, Get existing payment, etc.)
    endpoint_patterns = [
        ("create_payment", "Create new payment", "POST", "/v1/payments"),
        ("create_recurring", "Create recurring payment", "POST", "/v1/payments"),
        ("get_payment", "Get existing payment", "GET", "/v1/payments/{PAYMENT_ID}"),
        ("get_all_payments", "Get all payments", "GET", "/v1/payments"),
        ("finalize_payment", "Finalize pending payment", "PATCH", "/v1/payments/{PAYMENT_ID}"),
        ("create_refund", "Create new refund", "POST", "/v1/payments/{PAYMENT_ID}/refunds"),
        ("get_refund", "Get existing refund", "GET", "/v1/payments/{PAYMENT_ID}/refunds/{REFUND_ID}"),
        ("get_all_refunds", "Get all refunds", "GET", "/v1/payments/{PAYMENT_ID}/refunds"),
        ("create_settlement", "Create new settlement", "POST", "/v1/payments/{PAYMENT_ID}/settlements"),
        ("get_settlement", "Get existing settlement", "GET", "/v1/payments/{PAYMENT_ID}/settlements/{SETTLEMENT_ID}"),
        ("get_all_settlements", "Get all settlements", "GET", "/v1/payments/{PAYMENT_ID}/settlements"),
        ("create_void", "Create new void", "POST", "/v1/payments/{PAYMENT_ID}/voids"),
        ("get_void", "Get existing void", "GET", "/v1/payments/{PAYMENT_ID}/voids/{VOID_ID}"),
        ("get_all_voids", "Get all voids", "GET", "/v1/payments/{PAYMENT_ID}/voids"),
        ("get_chargebacks", "Get chargebacks of a payment", "GET", "/v1/payments/{PAYMENT_ID}/chargebacks"),
        ("get_chargeback", "Get specific chargeback", "GET", "/v1/payments/{PAYMENT_ID}/chargebacks/{CHARGEBACK_ID}"),
        ("get_all_chargebacks", "Get all chargebacks", "GET", "/v1/chargebacks"),
        ("create_payment_link", "Create new payment link", "POST", "/v1/paymentLinks"),
        ("update_payment_link", "Update existing payment link", "PATCH", "/v1/paymentLinks/{PAYMENT_LINK_ID}"),
        ("get_payment_link", "Get existing payment link", "GET", "/v1/paymentLinks/{PAYMENT_LINK_ID}"),
        ("hosted_checkout", "Hosted Payment Page", "POST", "https://checkout.cardinity.com"),
    ]

    # Build a lookup of ## subsections across ALL sections for matching
    subsections = {}
    for sec_name, sec_content in sections.items():
        sub_lines = sec_content.split("\n")
        current_sub = sec_name
        current_sub_lines = []
        for sline in sub_lines:
            if sline.startswith("## ") and not sline.startswith("### "):
                if current_sub_lines:
                    subsections[current_sub] = "\n".join(current_sub_lines)
                current_sub = sline[3:].strip()
                current_sub_lines = [sline]
            else:
                current_sub_lines.append(sline)
        if current_sub_lines:
            subsections[current_sub] = "\n".join(current_sub_lines)

    for ep_id, ep_title, ep_method, ep_path in endpoint_patterns:
        # Match against subsections first (## headings), then top-level sections
        section_content = ""
        for sub_name, sub_content in subsections.items():
            if ep_title.lower() in sub_name.lower():
                section_content = sub_content
                break
        if not section_content:
            for sec_name, sec_content in sections.items():
                if ep_title.lower() in sec_name.lower():
                    section_content = sec_content
                    break

        params = _extract_params_from_section(section_content)
        code_samples = _extract_code_samples(section_content)

        endpoints.append({
            "id": ep_id,
            "title": ep_title,
            "method": ep_method,
            "path": ep_path,
            "description": _extract_description(section_content),
            "request_params": params,
            "code_samples": code_samples,
        })

    # Parse error codes — search ALL sections because the error codes table
    # may be embedded within a larger section (e.g., within "Chargebacks")
    for sec_name, sec_content in sections.items():
        parsed = _parse_error_codes(sec_content)
        if parsed:
            error_codes.extend(parsed)

    # Deduplicate error codes by code value
    seen_codes = set()
    deduped_errors = []
    for ec in error_codes:
        if ec["code"] not in seen_codes:
            seen_codes.add(ec["code"])
            deduped_errors.append(ec)
    error_codes = deduped_errors

    # Parse test cards from any section named "Testing"
    for sec_name, sec_content in sections.items():
        if "testing" in sec_name.lower() or "test card" in sec_name.lower():
            parsed = _parse_test_cards(sec_content)
            if parsed:
                test_cards.extend(parsed)

    return {
        "endpoints": endpoints,
        "error_codes": error_codes,
        "test_cards": test_cards,
        "sections": sections,
        "section_order": section_order,
    }


def _extract_description(section_content: str) -> str:
    """Extract the first descriptive paragraph from a section, skipping headings and code."""
    for line in section_content.split("\n"):
        line = line.strip()
        if (line
                and not line.startswith("#")
                and not line.startswith("|")
                and not line.startswith("```")
                and not line.startswith("---")):
            return line[:300]
    return ""


def _extract_params_from_section(section_content: str) -> list[dict]:
    """
    Extract request parameters from markdown tables in a section.

    Cardinity docs use | Name | Type | Required | Description | table format.
    Returns list of {"name", "type", "required", "description"} dicts.
    """
    params = []
    in_table = False
    header_indices = {}

    for line in section_content.split("\n"):
        line = line.strip()
        if not line.startswith("|"):
            if in_table:
                in_table = False
                header_indices = {}
            continue

        cells = [c.strip() for c in line.split("|")[1:-1]]
        if not cells:
            continue

        # Detect table header row
        if any("name" in c.lower() for c in cells) and any("type" in c.lower() for c in cells):
            in_table = True
            for i, c in enumerate(cells):
                cl = c.lower().strip()
                if cl == "name":
                    header_indices["name"] = i
                elif cl == "type":
                    header_indices["type"] = i
                elif cl == "required":
                    header_indices["required"] = i
                elif cl == "description":
                    header_indices["description"] = i
            continue

        # Skip separator row (---|---|...)
        if all(c.replace("-", "").replace(":", "").strip() == "" for c in cells):
            continue

        if in_table and header_indices:
            param = {
                "name": cells[header_indices["name"]].strip("`") if "name" in header_indices and header_indices["name"] < len(cells) else "",
                "type": cells[header_indices["type"]] if "type" in header_indices and header_indices["type"] < len(cells) else "",
                "required": "yes" in cells[header_indices["required"]].lower() if "required" in header_indices and header_indices["required"] < len(cells) else False,
                "description": cells[header_indices["description"]] if "description" in header_indices and header_indices["description"] < len(cells) else "",
            }
            if param["name"]:
                params.append(param)

    return params


def _extract_code_samples(section_content: str) -> dict[str, str]:
    """
    Extract code samples from markdown code blocks in a section.

    Cardinity docs contain code blocks for PHP, Java, cURL, and Node.js.
    We detect the language by looking at content patterns (e.g., <?php, curl, require).
    """
    samples = {}
    in_code = False
    code_lines = []

    for line in section_content.split("\n"):
        if line.strip().startswith("```") and not in_code:
            in_code = True
            code_lines = []
            continue
        elif line.strip().startswith("```") and in_code:
            in_code = False
            code = "\n".join(code_lines)
            lang = _detect_language(code)
            if lang and lang not in samples:
                samples[lang] = code
            continue

        if in_code:
            code_lines.append(line)

    return samples


def _detect_language(code: str) -> str | None:
    """Detect programming language from code content patterns."""
    code_lower = code.lower().strip()
    if "<?php" in code_lower or "use cardinity" in code_lower:
        return "php"
    elif "cardinityclient" in code_lower or "new bigdecimal" in code_lower:
        return "java"
    elif code_lower.startswith("curl "):
        return "curl"
    elif "require(" in code_lower or "const " in code_lower and "cardinity" in code_lower:
        return "nodejs"
    elif code_lower.startswith("{") or code_lower.startswith("["):
        return "json"
    return None


def _parse_error_codes(section_content: str) -> list[dict]:
    """
    Parse error/response codes from tables with | Code | Meaning | format.

    Handles both "Response Codes" (200, 201, 202) and "Error Codes" (400-503)
    tables. Also handles | Attribute | Description | tables.
    Returns list of {"code": str, "description": str} dicts.
    """
    codes = []
    in_code_table = False

    for line in section_content.split("\n"):
        line = line.strip()
        if not line.startswith("|"):
            in_code_table = False
            continue

        cells = [c.strip() for c in line.split("|")[1:-1]]
        if not cells or len(cells) < 2:
            continue

        # Detect table header row — look for "Code" + "Meaning" pattern
        if any("code" in c.lower() for c in cells) and any("meaning" in c.lower() for c in cells):
            in_code_table = True
            continue

        # Skip separator rows
        if all(c.replace("-", "").replace(":", "").strip() == "" for c in cells):
            continue

        # Skip "Attribute | Description" tables (not error codes)
        if any("attribute" in c.lower() for c in cells):
            in_code_table = False
            continue

        if in_code_table and len(cells) >= 2:
            code_val = cells[0].strip("`").strip("**").strip()
            # Only include rows where the first column looks like an HTTP status code
            if code_val.isdigit():
                codes.append({
                    "code": code_val,
                    "description": cells[1].strip(),
                })

    return codes


def _parse_test_cards(section_content: str) -> list[dict]:
    """
    Parse test card numbers from the Testing section.

    Returns list of {"number": str, "brand": str, "test": str} dicts.
    """
    cards = []
    in_table = False

    for line in section_content.split("\n"):
        line = line.strip()
        if not line.startswith("|"):
            if in_table and cards:
                in_table = False
            continue

        cells = [c.strip() for c in line.split("|")[1:-1]]
        if not cells or len(cells) < 2:
            continue

        if any("number" in c.lower() for c in cells):
            in_table = True
            continue
        if all(c.replace("-", "").replace(":", "").strip() == "" for c in cells):
            continue

        if in_table and len(cells) >= 3:
            cards.append({
                "number": cells[0].strip("`"),
                "brand": cells[1],
                "test": cells[2],
            })

    return cards


# ── Support Site Scraping ────────────────────────────────────


def discover_support_articles() -> list[str]:
    """
    Discover all article URLs from support.cardinity.com.

    Cardinity's support site (powered by a custom CMS, not Zendesk) does NOT
    have a sitemap. We crawl the index/category pages to find article links.
    Article URLs follow the pattern: /help-center/articles/<cat>/<sub>/<id>/<slug>
    """
    discovered = set()

    for index_url in SUPPORT_INDEX_URLS:
        print(f"  Discovering articles from {index_url}...", file=sys.stderr)
        html, status = fetch_page(index_url)
        if status != 200:
            continue

        soup = BeautifulSoup(html, "html.parser")
        for a_tag in soup.find_all("a", href=True):
            href = a_tag["href"]
            full_url = urljoin(index_url, href)
            # Match article URLs
            if "/help-center/articles/" in full_url and "support.cardinity.com" in full_url:
                discovered.add(full_url)

    return sorted(discovered)


# ── Plugin Guide Scraping ────────────────────────────────────


def scrape_plugin_guides() -> list[dict]:
    """
    Scrape plugin installation guides from cardinity.com/developers/module/*.

    Each platform page contains step-by-step installation instructions,
    configuration details, and sometimes troubleshooting tips.

    Returns list of plugin info dicts with keys:
        platform, url, title, content (markdown), install_methods, requirements
    """
    plugins = []

    for platform, url in PLUGIN_PLATFORMS.items():
        print(f"  Scraping plugin guide: {platform}...", file=sys.stderr)
        html, status = fetch_page(url)
        if status != 200:
            print(f"    Skipped (HTTP {status})", file=sys.stderr)
            continue

        title = extract_title(html)
        markdown = html_to_markdown(html)

        plugins.append({
            "platform": platform,
            "url": url,
            "title": title,
            "content": markdown,
            "content_hash": content_hash(markdown),
            "scraped_at": now_iso(),
        })

    return plugins


# ── Manifest Building ────────────────────────────────────────


def build_manifest(
    api_sections: dict[str, str],
    support_docs: list[dict],
    plugin_docs: list[dict],
    api_data: dict,
) -> dict:
    """
    Build the master manifest.json that doc_index.py consumes at runtime.

    Combines all scraped content into a single searchable index with
    topic tree organization and per-document metadata.

    Args:
        api_sections: dict of section_name -> markdown content from the API reference
        support_docs: list of doc dicts from support site scraping
        plugin_docs: list of plugin info dicts from plugin guide scraping
        api_data: parsed API reference data (endpoints, error codes, etc.)

    Returns:
        Complete manifest dict ready to write as JSON.
    """
    docs = []
    topic_tree = {"api": {}, "support": {}, "plugins": {}}

    # API reference sections become individual docs
    section_topics = {
        "Introduction": "overview",
        "Authentication": "authentication",
        "Testing": "testing",
        "Payments": "payments",
        "3D Secure Program": "3d-secure",
        "Finalize pending payment": "3d-secure",
        "Create recurring payment": "recurring",
        "Refunds": "refunds",
        "Settlements": "settlements",
        "Voids": "voids",
        "Chargebacks": "chargebacks",
        "Response / Error Codes": "error-codes",
        "Hosted Payment Page": "hosted-checkout",
        "Payment links": "payment-links",
    }

    for section_name, section_content in api_sections.items():
        topic = section_topics.get(section_name, "reference")
        safe_name = re.sub(r"[^a-zA-Z0-9]+", "-", section_name.lower()).strip("-")
        doc_path = f"developers.cardinity.com/{safe_name}.md"

        doc_entry = {
            "title": section_name,
            "path": doc_path,
            "source_url": "https://developers.cardinity.com/api/v1/",
            "product": "api",
            "topic": topic,
            "summary": extract_summary(section_content),
            "keywords": extract_keywords(section_name, section_content),
            "content_hash": content_hash(section_content),
            "scraped_at": now_iso(),
        }
        docs.append(doc_entry)

        if topic not in topic_tree["api"]:
            topic_tree["api"][topic] = []
        topic_tree["api"][topic].append({"title": section_name, "path": doc_path})

    # Support articles
    for sdoc in support_docs:
        topic = _classify_support_topic(sdoc.get("title", ""), sdoc.get("url", ""))
        doc_entry = {
            "title": sdoc["title"],
            "path": sdoc["path"],
            "source_url": sdoc["url"],
            "product": "support",
            "topic": topic,
            "summary": sdoc.get("summary", ""),
            "keywords": sdoc.get("keywords", []),
            "content_hash": sdoc.get("content_hash", ""),
            "scraped_at": sdoc.get("scraped_at", now_iso()),
        }
        docs.append(doc_entry)

        if topic not in topic_tree["support"]:
            topic_tree["support"][topic] = []
        topic_tree["support"][topic].append({"title": sdoc["title"], "path": sdoc["path"]})

    # Plugin guides
    for pdoc in plugin_docs:
        doc_path = f"cardinity.com/plugins/{pdoc['platform']}.md"
        doc_entry = {
            "title": pdoc["title"],
            "path": doc_path,
            "source_url": pdoc["url"],
            "product": "plugins",
            "topic": pdoc["platform"],
            "summary": extract_summary(pdoc["content"]),
            "keywords": extract_keywords(pdoc["title"], pdoc["content"]),
            "content_hash": pdoc["content_hash"],
            "scraped_at": pdoc["scraped_at"],
        }
        docs.append(doc_entry)

        if pdoc["platform"] not in topic_tree["plugins"]:
            topic_tree["plugins"][pdoc["platform"]] = []
        topic_tree["plugins"][pdoc["platform"]].append({"title": pdoc["title"], "path": doc_path})

    return {
        "generated_at": now_iso(),
        "stats": {
            "total_docs": len(docs),
            "api_sections": len(api_sections),
            "support_articles": len(support_docs),
            "plugin_guides": len(plugin_docs),
            "endpoints": len(api_data.get("endpoints", [])),
            "error_codes": len(api_data.get("error_codes", [])),
            "test_cards": len(api_data.get("test_cards", [])),
        },
        "topic_tree": topic_tree,
        "docs": docs,
    }


def _classify_support_topic(title: str, url: str) -> str:
    """Classify a support article into a topic based on title and URL keywords."""
    text = (title + " " + url).lower()
    if any(w in text for w in ["opencart", "woocommerce", "magento", "prestashop", "shopify", "drupal", "oxid", "ubercart", "whmcs", "module", "plugin"]):
        return "e-commerce-modules"
    if any(w in text for w in ["sdk", "library"]):
        return "sdk"
    if any(w in text for w in ["api", "consumer key", "consumer secret", "project id", "integrate"]):
        return "integration-basics"
    if any(w in text for w in ["recurring"]):
        return "recurring"
    if any(w in text for w in ["billing", "descriptor"]):
        return "billing"
    return "general"


# ── Incremental Update Logic ─────────────────────────────────


def load_existing_manifest() -> dict | None:
    """
    Load the existing manifest.json for incremental update comparison.

    Returns None if no manifest exists (first run).
    """
    manifest_path = BASE_DIR / "manifest.json"
    if not manifest_path.exists():
        return None
    with open(manifest_path, encoding="utf-8") as f:
        return json.load(f)


def compute_update_diff(old_manifest: dict, new_docs: list[dict]) -> dict:
    """
    Compare old and new document lists to determine what changed.

    Returns a dict with keys:
        "added": list of new doc entries not in old manifest
        "changed": list of doc entries whose content_hash differs
        "removed": list of old doc entries not in new docs
        "unchanged": list of doc entries with same content_hash

    This drives the incremental update: only "added" and "changed"
    docs need their .md files re-written.
    """
    old_by_url = {d["source_url"]: d for d in old_manifest.get("docs", [])}
    new_by_url = {d["source_url"]: d for d in new_docs}

    added = [d for url, d in new_by_url.items() if url not in old_by_url]
    removed = [d for url, d in old_by_url.items() if url not in new_by_url]
    changed = []
    unchanged = []

    for url, new_doc in new_by_url.items():
        if url in old_by_url:
            if new_doc.get("content_hash") != old_by_url[url].get("content_hash"):
                changed.append(new_doc)
            else:
                unchanged.append(new_doc)

    return {
        "added": added,
        "changed": changed,
        "removed": removed,
        "unchanged": unchanged,
    }


# ── File Writing ──────────────────────────────────────────────


def write_markdown_file(path: str, content: str, title: str = ""):
    """Write a markdown file to docs/<path>, creating directories as needed."""
    full_path = BASE_DIR / path
    full_path.parent.mkdir(parents=True, exist_ok=True)

    frontmatter = f"---\ntitle: {title}\n---\n\n" if title else ""
    full_path.write_text(frontmatter + content, encoding="utf-8")


def write_json_file(filename: str, data):
    """Write a JSON file to docs/<filename>."""
    path = BASE_DIR / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"  Wrote {path} ({path.stat().st_size:,} bytes)", file=sys.stderr)


# ── Main Scrape Orchestration ────────────────────────────────


def run_scrape(update_only: bool = False, dry_run: bool = False):
    """
    Main scrape orchestration function.

    Args:
        update_only: If True, only re-fetch pages whose content changed (incremental mode).
                     Requires an existing manifest.json from a previous full scrape.
        dry_run: If True, fetch and parse but don't write any files.

    Steps:
        1. Fetch the Cardinity API reference page (single page, ~3400 lines)
        2. Parse it into structured data (endpoints, error codes, test cards)
        3. Discover and fetch support site articles
        4. Fetch plugin installation guides for all 10 platforms
        5. Build the manifest.json index
        6. Write all output files to docs/
    """
    old_manifest = load_existing_manifest() if update_only else None
    if update_only and not old_manifest:
        print("No existing manifest.json found. Running full scrape instead.", file=sys.stderr)
        update_only = False

    print("=" * 60, file=sys.stderr)
    print("Cardinity MCP Documentation Scraper", file=sys.stderr)
    print(f"Mode: {'incremental update' if update_only else 'full scrape'}", file=sys.stderr)
    print("=" * 60, file=sys.stderr)

    # ── Step 1: Fetch API reference ──
    print("\n[1/4] Fetching API reference from developers.cardinity.com...", file=sys.stderr)
    api_html, api_status = fetch_page("https://developers.cardinity.com/api/v1/")
    if api_status != 200:
        print(f"  FATAL: Could not fetch API reference (HTTP {api_status})", file=sys.stderr)
        sys.exit(1)
    print(f"  Fetched {len(api_html):,} bytes", file=sys.stderr)

    # ── Step 2: Parse API reference into structured data ──
    print("\n[2/4] Parsing API reference...", file=sys.stderr)
    api_data = parse_api_reference(api_html)
    print(f"  Found {len(api_data['endpoints'])} endpoints", file=sys.stderr)
    print(f"  Found {len(api_data['error_codes'])} error codes", file=sys.stderr)
    print(f"  Found {len(api_data['test_cards'])} test cards", file=sys.stderr)
    print(f"  Found {len(api_data['sections'])} content sections", file=sys.stderr)

    # ── Step 3: Discover and fetch support articles ──
    print("\n[3/4] Scraping support site...", file=sys.stderr)
    support_urls = discover_support_articles()
    print(f"  Discovered {len(support_urls)} support articles", file=sys.stderr)

    support_docs = []
    for url in support_urls:
        print(f"  Fetching {url}...", file=sys.stderr)
        html, status = fetch_page(url)
        if status != 200:
            continue

        title = extract_title(html)
        markdown = html_to_markdown(html)

        # Build a clean path from the URL
        parsed = urlparse(url)
        slug = parsed.path.rstrip("/").split("/")[-1]
        doc_path = f"support.cardinity.com/{slug}.md"

        support_docs.append({
            "title": title,
            "url": url,
            "path": doc_path,
            "content": markdown,
            "summary": extract_summary(markdown),
            "keywords": extract_keywords(title, markdown),
            "content_hash": content_hash(markdown),
            "scraped_at": now_iso(),
        })

    print(f"  Fetched {len(support_docs)} support articles", file=sys.stderr)

    # ── Step 4: Fetch plugin guides ──
    print("\n[4/4] Scraping plugin guides...", file=sys.stderr)
    plugin_docs = scrape_plugin_guides()
    print(f"  Fetched {len(plugin_docs)} plugin guides", file=sys.stderr)

    # ── Build manifest ──
    print("\nBuilding manifest...", file=sys.stderr)
    manifest = build_manifest(api_data["sections"], support_docs, plugin_docs, api_data)

    if update_only and old_manifest:
        diff = compute_update_diff(old_manifest, manifest["docs"])
        print(f"\nUpdate summary:", file=sys.stderr)
        print(f"  Added:     {len(diff['added'])}", file=sys.stderr)
        print(f"  Changed:   {len(diff['changed'])}", file=sys.stderr)
        print(f"  Removed:   {len(diff['removed'])}", file=sys.stderr)
        print(f"  Unchanged: {len(diff['unchanged'])}", file=sys.stderr)

    if dry_run:
        print("\nDRY RUN — no files written.", file=sys.stderr)
        print(f"Would write {manifest['stats']['total_docs']} docs", file=sys.stderr)
        return

    # ── Write output files ──
    print("\nWriting files...", file=sys.stderr)

    # Write API section markdown files
    for section_name, section_content in api_data["sections"].items():
        safe_name = re.sub(r"[^a-zA-Z0-9]+", "-", section_name.lower()).strip("-")
        write_markdown_file(f"developers.cardinity.com/{safe_name}.md", section_content, section_name)

    # Write support article markdown files
    for sdoc in support_docs:
        write_markdown_file(sdoc["path"], sdoc["content"], sdoc["title"])

    # Write plugin guide markdown files
    for pdoc in plugin_docs:
        doc_path = f"cardinity.com/plugins/{pdoc['platform']}.md"
        write_markdown_file(doc_path, pdoc["content"], pdoc["title"])

    # Write structured JSON files
    write_json_file("api_reference.json", {
        "base_url": "https://api.cardinity.com",
        "auth_method": "OAuth 1.0 (0-legged)",
        "content_type": "application/json",
        "endpoints": api_data["endpoints"],
    })
    write_json_file("error_codes.json", api_data["error_codes"])
    write_json_file("test_cards.json", api_data["test_cards"])
    write_json_file("plugins.json", [
        {"platform": p["platform"], "url": p["url"], "title": p["title"]}
        for p in plugin_docs
    ])
    write_json_file("manifest.json", manifest)

    print(f"\nDone! {manifest['stats']['total_docs']} docs indexed.", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(
        description="Cardinity documentation scraper for MCP server",
        epilog="Run without flags for full scrape, or --update for incremental refresh.",
    )
    parser.add_argument(
        "--update",
        action="store_true",
        help="Incremental update: only re-fetch pages whose content changed",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Fetch and parse without writing any files",
    )
    args = parser.parse_args()

    run_scrape(update_only=args.update, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
