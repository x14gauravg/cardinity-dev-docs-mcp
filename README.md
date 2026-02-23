# Cardinity MCP Server

A read-only Model Context Protocol (MCP) server for the **Cardinity** payment gateway, part of the Nomupay ecosystem. Helps developers integrate with Cardinity's REST API, Hosted Checkout, and e-commerce plugins.

## What This Covers

- **REST API** (api.cardinity.com/v1/) — Payments, Refunds, Settlements, Voids, Chargebacks, Payment Links
- **Hosted Payment Page** (checkout.cardinity.com) — HMAC-SHA256 signed form POST
- **3D Secure v2** — Cardholder authentication with browser info collection
- **Recurring Payments** — Using stored payment credentials
- **E-commerce Plugins** — WooCommerce, Magento, OpenCart, PrestaShop, Shopify, Drupal Commerce, Easy Digital Downloads, WHMCS
- **SDKs** — PHP, Java, Node.js (official Cardinity GitHub repos)

## Architecture

```
scrape_docs.py (build-time)
    │
    ├── Fetches developers.cardinity.com/api/v1/  (single-page API reference)
    ├── Fetches support.cardinity.com articles     (support site)
    ├── Fetches cardinity.com/developers/module/*  (10 plugin platforms)
    │
    └── Produces docs/ directory:
         ├── manifest.json           (master index for doc_index.py)
         ├── api_reference.json      (structured endpoints + params + code samples)
         ├── error_codes.json        (HTTP error code lookup)
         ├── test_cards.json         (test card numbers)
         ├── plugins.json            (plugin platform list)
         ├── developers.cardinity.com/*.md   (API reference sections)
         ├── support.cardinity.com/*.md      (support articles)
         └── cardinity.com/plugins/*.md      (plugin installation guides)

server.py (runtime) ← FastMCP server
    │
    ├── doc_index.py  (loads docs/*.json, provides search/retrieval)
    │
    └── Exposes 16 MCP tools:
         ├── API Reference (5):  list_endpoints, get_endpoint_details,
         │                       get_request_schema, get_response_schema, search_api
         ├── Documentation (3):  list_doc_topics, search_docs, get_doc
         ├── Plugins (3):        list_plugins, get_plugin_guide, search_plugin_issues
         ├── Code Generation (3): generate_payment_code, generate_checkout_code,
         │                        generate_backoffice_code
         └── Reference (2):      list_error_codes, list_test_cards
```

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Populate the docs/ directory

```bash
python scrape_docs.py
```

This fetches all content from Cardinity's developer portal, support site, and plugin pages. Takes ~2 minutes.

### 3. Run the MCP server

```bash
python server.py                               # stdio transport (default)
python server.py --transport sse --port 8081    # SSE transport
```

### 4. Incremental updates

```bash
python scrape_docs.py --update     # Only re-fetch changed content
python scrape_docs.py --dry-run    # Preview what would change
```

## Key Integration Details

| Aspect | Cardinity |
|---|---|
| API Base URL | `https://api.cardinity.com/v1/` |
| Authentication | OAuth 1.0 (0-legged, HMAC-SHA1) |
| Request Format | JSON (`application/json`) |
| Response Format | JSON |
| Hosted Checkout | `https://checkout.cardinity.com` (HMAC-SHA256 signed) |
| Credentials | Consumer Key + Consumer Secret (API); Project Key + Project Secret (Checkout) |
| Test Mode | Use test Consumer Key/Secret (amount < 150 = approved, >= 150 = declined) |

## Differences from Other Nomupay Gateways

| | Cardinity | Nomupay Direct | ACI | Cardstream |
|---|---|---|---|---|
| Auth | OAuth 1.0 | JWS | Bearer token | HMAC-SHA256 |
| Format | JSON | JSON | form-encoded | form-encoded |
| Spec | REST (no OpenAPI) | OpenAPI 3.0 | Custom docs | PDF guide |
| MCP Server | cardinity-mcp | nomupay-mcp | aci-mcp | cardstream-mcp |

## File Structure

```
cardinity-mcp/
├── server.py           # MCP server (16 tools)
├── doc_index.py        # Runtime doc loader + search
├── scrape_docs.py      # Build-time scraper (3 sources)
├── requirements.txt    # Python dependencies
├── README.md           # This file
└── docs/               # Populated by scrape_docs.py
    ├── manifest.json
    ├── api_reference.json
    ├── error_codes.json
    ├── test_cards.json
    ├── plugins.json
    ├── developers.cardinity.com/   # API reference sections (.md)
    ├── support.cardinity.com/      # Support articles (.md)
    └── cardinity.com/plugins/      # Plugin guides (.md)
```

## For Future Maintainers

The scraper (`scrape_docs.py`) is heavily documented with module-level and function-level docstrings explaining:
- What each function does and why
- The data flow from source URLs to output files
- The manifest entry schema (what fields each doc entry contains)
- The incremental update strategy (content hashing via SHA256)

To add a new content source, add a new scrape function (like `scrape_plugin_guides()`), integrate it into `run_scrape()`, and update `build_manifest()` to include the new docs in the topic tree.
