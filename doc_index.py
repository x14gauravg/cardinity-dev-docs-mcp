"""
Cardinity Doc Index — Runtime documentation loader and search engine.

Architecture:
    This module is loaded by server.py at startup. It reads the docs/ directory
    produced by scrape_docs.py and provides search, topic listing, and document
    retrieval via methods called by MCP tool handlers.

    It loads three types of data:
    1. manifest.json  — Master index with topic tree and per-doc metadata
    2. api_reference.json — Structured API endpoint data (endpoints, params, code samples)
    3. error_codes.json — Error code lookup table
    4. test_cards.json — Test card numbers and scenarios
    5. plugins.json — E-commerce plugin platform list

Data flow:
    scrape_docs.py (build time) --> docs/*.json + docs/**/*.md
    doc_index.py (runtime) loads docs/*.json, serves content from docs/**/*.md

Key data structures:
    self._docs: list[dict]    — All doc entries from manifest.json["docs"]
    self._topic_tree: dict    — Hierarchical topic organization {product: {topic: [docs]}}
    self._endpoints: list     — Parsed API endpoint objects from api_reference.json
    self._error_codes: list   — Error code entries from error_codes.json
    self._test_cards: list    — Test card entries from test_cards.json
    self._plugins: list       — Plugin platform entries from plugins.json
"""

import json
import re
from pathlib import Path

DOCS_DIR = Path(__file__).parent / "docs"


class DocIndex:
    """
    Runtime documentation index for the Cardinity MCP server.

    Call load() once at startup, then use search/get methods from tool handlers.
    All methods return plain dicts/lists suitable for JSON serialization.
    """

    def __init__(self):
        self._manifest: dict = {}
        self._docs: list[dict] = []
        self._topic_tree: dict = {}
        self._endpoints: list[dict] = []
        self._error_codes: list[dict] = []
        self._test_cards: list[dict] = []
        self._plugins: list[dict] = []
        self._loaded = False

    def load(self):
        """
        Load all JSON index files from the docs/ directory.

        Safe to call multiple times — subsequent calls are no-ops.
        Prints warnings to stderr if expected files are missing.
        """
        if self._loaded:
            return

        self._load_json("manifest.json", self._load_manifest)
        self._load_json("api_reference.json", self._load_api_reference)
        self._load_json("error_codes.json", self._load_error_codes)
        self._load_json("test_cards.json", self._load_test_cards)
        self._load_json("plugins.json", self._load_plugins)
        self._loaded = True

    def _load_json(self, filename: str, loader):
        """Helper: load a JSON file and pass its data to a loader function."""
        path = DOCS_DIR / filename
        if not path.exists():
            return
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        loader(data)

    def _load_manifest(self, data: dict):
        self._manifest = data
        self._docs = data.get("docs", [])
        self._topic_tree = data.get("topic_tree", {})

    def _load_api_reference(self, data):
        if isinstance(data, dict):
            self._endpoints = data.get("endpoints", [])
        else:
            self._endpoints = data

    def _load_error_codes(self, data):
        self._error_codes = data if isinstance(data, list) else []

    def _load_test_cards(self, data):
        self._test_cards = data if isinstance(data, list) else []

    def _load_plugins(self, data):
        self._plugins = data if isinstance(data, list) else []

    # ── Topic & Doc browsing ─────────────────────────────────

    def list_topics(self) -> dict:
        """
        Return the organized topic tree for browsing documentation.

        Returns {product: {topic: [{title, path}]}} structure.
        Products: "api", "support", "plugins"
        """
        result = {}
        for product, topics in sorted(self._topic_tree.items()):
            result[product] = {}
            for topic, docs in sorted(topics.items()):
                result[product][topic] = [
                    {"title": d["title"], "path": d["path"]}
                    for d in docs
                ]
        return result

    def search(self, query: str, product: str | None = None, limit: int = 15) -> list[dict]:
        """
        Keyword search across all indexed documents.

        Scores documents by term matches in title (10pts), topic (5pts),
        keywords (3pts), and summary (1pt). Returns ranked results.

        Args:
            query: Search string (split into terms by whitespace)
            product: Optional filter — "api", "support", or "plugins"
            limit: Maximum results to return
        """
        q = query.lower()
        terms = q.split()
        scored = []

        for doc in self._docs:
            if product and doc.get("product") != product:
                continue

            title = doc.get("title", "").lower()
            summary = doc.get("summary", "").lower()
            keywords = [k.lower() for k in doc.get("keywords", [])]
            topic = doc.get("topic", "").lower()

            score = 0
            for term in terms:
                if term in title:
                    score += 10
                if term in topic:
                    score += 5
                if term in keywords:
                    score += 3
                if term in summary:
                    score += 1

            if score > 0:
                snippet = self._extract_snippet(doc, terms)
                scored.append({
                    "score": score,
                    "title": doc.get("title", ""),
                    "product": doc.get("product", ""),
                    "topic": doc.get("topic", ""),
                    "path": doc.get("path", ""),
                    "snippet": snippet,
                    "source_url": doc.get("source_url", ""),
                })

        scored.sort(key=lambda x: x["score"], reverse=True)
        for r in scored:
            del r["score"]
        return scored[:limit]

    def _extract_snippet(self, doc: dict, terms: list[str]) -> str:
        """Extract a relevant text snippet from the doc file around the first matching term."""
        doc_path = DOCS_DIR / doc.get("path", "")
        if not doc_path.exists():
            return doc.get("summary", "")

        try:
            content = doc_path.read_text(encoding="utf-8")
            # Skip YAML frontmatter
            fm_end = content.find("---", content.find("---") + 3)
            if fm_end > 0:
                content = content[fm_end + 3:].strip()

            content_lower = content.lower()
            for term in terms:
                idx = content_lower.find(term)
                if idx >= 0:
                    start = max(0, idx - 80)
                    end = min(len(content), idx + len(term) + 120)
                    snippet = content[start:end].strip()
                    snippet = re.sub(r"\s+", " ", snippet)
                    if start > 0:
                        snippet = "..." + snippet
                    if end < len(content):
                        snippet += "..."
                    return snippet
        except Exception:
            pass

        return doc.get("summary", "")

    def get_doc(self, path: str) -> dict | None:
        """
        Get full document content by its path (relative to docs/).

        Falls back to partial path matching if exact path not found.
        Returns dict with title, product, topic, source_url, content.
        """
        doc_path = DOCS_DIR / path
        if not doc_path.exists():
            for doc in self._docs:
                if path.lower() in doc.get("path", "").lower():
                    doc_path = DOCS_DIR / doc["path"]
                    break

        if not doc_path.exists():
            return None

        try:
            content = doc_path.read_text(encoding="utf-8")
            meta = {}
            for doc in self._docs:
                if doc.get("path") == str(doc_path.relative_to(DOCS_DIR)):
                    meta = {
                        "title": doc.get("title", ""),
                        "product": doc.get("product", ""),
                        "topic": doc.get("topic", ""),
                        "source_url": doc.get("source_url", ""),
                    }
                    break
            return {"path": str(doc_path.relative_to(DOCS_DIR)), "content": content, **meta}
        except Exception as e:
            return {"error": str(e)}

    # ── API Reference methods ────────────────────────────────

    def list_endpoints(self) -> list[dict]:
        """
        List all Cardinity API endpoints.

        Returns list of {id, title, method, path} for each endpoint.
        """
        return [
            {"id": ep["id"], "title": ep["title"], "method": ep["method"], "path": ep["path"]}
            for ep in self._endpoints
        ]

    def get_endpoint(self, endpoint_id: str) -> dict | None:
        """
        Get full details for a specific endpoint by its ID.

        Returns the complete endpoint object including params, code samples.
        Matches by exact ID or partial title match.
        """
        for ep in self._endpoints:
            if ep["id"] == endpoint_id or endpoint_id.lower() in ep["title"].lower():
                return ep
        return None

    def search_api(self, query: str) -> list[dict]:
        """
        Search across API endpoints by keyword.

        Matches against endpoint title, path, description, and parameter names.
        """
        q = query.lower()
        results = []
        for ep in self._endpoints:
            searchable = " ".join([
                ep.get("title", ""),
                ep.get("path", ""),
                ep.get("description", ""),
                " ".join(p.get("name", "") for p in ep.get("request_params", [])),
            ]).lower()
            if q in searchable:
                results.append({
                    "id": ep["id"],
                    "title": ep["title"],
                    "method": ep["method"],
                    "path": ep["path"],
                    "description": ep.get("description", "")[:200],
                })
        return results

    # ── Error codes ──────────────────────────────────────────

    def list_error_codes(self) -> list[dict]:
        """Return all error codes with their descriptions."""
        return self._error_codes

    def lookup_error_code(self, code: str) -> dict | None:
        """Look up a specific error code by its code string."""
        for ec in self._error_codes:
            if ec.get("code") == code:
                return ec
        return None

    # ── Test cards ───────────────────────────────────────────

    def list_test_cards(self) -> list[dict]:
        """Return all test card numbers with their brands and test scenarios."""
        return self._test_cards

    # ── Plugins ──────────────────────────────────────────────

    def list_plugins(self) -> list[dict]:
        """
        List all supported e-commerce platforms.

        Returns list of {platform, url, title} for each platform.
        """
        return self._plugins

    def get_plugin_guide(self, platform: str) -> dict | None:
        """
        Get the full installation guide for a specific e-commerce platform.

        Accepts platform name (e.g., "woocommerce", "magento", "shopify").
        Reads the corresponding .md file from docs/cardinity.com/plugins/.
        """
        platform_lower = platform.lower().strip()

        # Try exact match first, then partial
        for p in self._plugins:
            if p["platform"] == platform_lower:
                doc_path = f"cardinity.com/plugins/{platform_lower}.md"
                return self.get_doc(doc_path)

        # Partial match fallback
        for p in self._plugins:
            if platform_lower in p["platform"] or p["platform"] in platform_lower:
                doc_path = f"cardinity.com/plugins/{p['platform']}.md"
                return self.get_doc(doc_path)

        return {
            "error": f"Plugin guide for '{platform}' not found",
            "available_platforms": [p["platform"] for p in self._plugins],
        }

    def search_plugin_issues(self, query: str) -> list[dict]:
        """
        Search support articles specifically about e-commerce module issues.

        Filters search results to the "e-commerce-modules" topic in support docs.
        Useful for finding troubleshooting guides for specific platforms.
        """
        results = self.search(query, product="support")
        # Prioritize e-commerce module articles
        module_results = [r for r in results if r.get("topic") == "e-commerce-modules"]
        other_results = [r for r in results if r.get("topic") != "e-commerce-modules"]
        return module_results + other_results

    # ── Stats ────────────────────────────────────────────────

    @property
    def stats(self) -> dict:
        """Return summary statistics for logging at startup."""
        return {
            "total_docs": len(self._docs),
            "endpoints": len(self._endpoints),
            "error_codes": len(self._error_codes),
            "test_cards": len(self._test_cards),
            "plugins": len(self._plugins),
        }
