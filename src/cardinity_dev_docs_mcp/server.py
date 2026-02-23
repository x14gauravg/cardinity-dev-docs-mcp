"""
Cardinity MCP Server — Developer Integration Reference

A read-only MCP server that helps developers integrate with the Cardinity
payment gateway (part of Nomupay). Covers the REST API, Hosted Checkout,
e-commerce plugins, and support documentation.

Architecture:
    server.py (this file) defines MCP tools and delegates to doc_index.py
    for data retrieval. doc_index.py loads structured JSON files produced
    by scrape_docs.py at build time. The server never makes live API calls
    or executes transactions.

    Cardinity gateway overview:
    - REST API (api.cardinity.com): OAuth 1.0 authenticated, JSON payloads
      Endpoints: Payments, Refunds, Settlements, Voids, Chargebacks, Payment Links
    - Hosted Checkout (checkout.cardinity.com): HMAC-SHA256 signed form POST
    - SDKs: PHP, Java, Node.js (all on GitHub under cardinity/)
    - E-commerce plugins: WooCommerce, Magento, OpenCart, PrestaShop, Shopify,
      Drupal Commerce, Easy Digital Downloads, UberCart, OXID, WHMCS

Tools (16):
    API Reference (5):  list_endpoints, get_endpoint_details, get_request_schema,
                        get_response_schema, search_api
    Documentation (3):  list_doc_topics, search_docs, get_doc
    Plugins (3):        list_plugins, get_plugin_guide, search_plugin_issues
    Code Generation (3): generate_payment_code, generate_checkout_code,
                         generate_backoffice_code
    Reference (2):      list_error_codes, list_test_cards

Usage:
    python server.py                               # stdio transport (default)
    python server.py --transport sse --port 8080    # SSE transport

Data directory:
    docs/manifest.json         — doc index (loaded by doc_index.py)
    docs/api_reference.json    — structured API endpoints
    docs/error_codes.json      — error code lookup
    docs/test_cards.json       — test card numbers
    docs/plugins.json          — plugin platform list
    docs/**/*.md               — individual doc pages
"""

import argparse
import json
import sys
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from .doc_index import DocIndex

mcp = FastMCP(
    "Cardinity Dev Docs",
    instructions=(
        "This server provides read-only tools for integrating with Cardinity, "
        "a Nomupay payment gateway. Cardinity supports card payments via a REST API "
        "(OAuth 1.0, JSON) and a Hosted Checkout page (HMAC-SHA256 signed). "
        "It also has SDKs for PHP, Java, and Node.js, and plugins for 10 e-commerce "
        "platforms (WooCommerce, Magento, OpenCart, PrestaShop, Shopify, etc.).\n\n"
        "Use API reference tools to explore endpoints, parameters, and responses. "
        "Use doc tools for guides, troubleshooting, and integration details. "
        "Use plugin tools for e-commerce platform integration guides.\n\n"
        "Key differences from other Nomupay gateways:\n"
        "- Cardinity uses OAuth 1.0 (not API keys or JWS like Nomupay Direct)\n"
        "- Cardinity uses JSON request/response (not form-encoded like ACI)\n"
        "- Cardinity API base URL: https://api.cardinity.com/v1/\n"
        "- Hosted Checkout URL: https://checkout.cardinity.com"
    ),
)

docs = DocIndex()


# ── API Reference Tools (5) ──────────────────────────────────


@mcp.tool()
def list_endpoints() -> str:
    """List all Cardinity API endpoints.

    Shows endpoint ID, title, HTTP method, and path for each endpoint.
    Cardinity API covers: Payments (with 3DS v2), Refunds, Settlements,
    Voids, Chargebacks, Payment Links, and Hosted Checkout.
    Returns ~21 endpoints total.
    """
    endpoints = docs.list_endpoints()
    if not endpoints:
        return "No endpoints loaded. Run scrape_docs.py first to populate the docs/ directory."
    return json.dumps(endpoints, indent=2)


@mcp.tool()
def get_endpoint_details(endpoint_id: str) -> str:
    """Get full details for a specific API endpoint by its ID.

    Returns: HTTP method, path, description, request parameters (with types,
    required flags, descriptions), and code samples in PHP, Java, cURL, Node.js.
    Use list_endpoints first to find the endpoint_id you need.

    Example endpoint IDs: 'create_payment', 'create_refund', 'hosted_checkout'
    """
    ep = docs.get_endpoint(endpoint_id)
    if not ep:
        available = [e["id"] for e in docs.list_endpoints()]
        return json.dumps({
            "error": f"Endpoint '{endpoint_id}' not found",
            "available_endpoints": available,
        }, indent=2)
    return json.dumps(ep, indent=2)


@mcp.tool()
def get_request_schema(endpoint_id: str) -> str:
    """Get the request parameters for a specific endpoint.

    Returns field names, types, required flags, and descriptions.
    Includes nested objects like payment_instrument, threeds2_data, browser_info.
    """
    ep = docs.get_endpoint(endpoint_id)
    if not ep:
        return f"Endpoint '{endpoint_id}' not found. Use list_endpoints to see available IDs."
    params = ep.get("request_params", [])
    if not params:
        return f"No request parameters found for '{endpoint_id}'. It may be a GET endpoint."
    return json.dumps({
        "endpoint": f"{ep['method']} {ep['path']}",
        "parameters": params,
    }, indent=2)


@mcp.tool()
def get_response_schema(endpoint_id: str) -> str:
    """Get the response format for a specific endpoint.

    Returns the response description and any documented response codes.
    For payment endpoints, describes the payment object structure including
    status values (approved, pending, declined) and error attributes.
    """
    ep = docs.get_endpoint(endpoint_id)
    if not ep:
        return f"Endpoint '{endpoint_id}' not found. Use list_endpoints to see available IDs."

    # Find the section doc that contains response details
    section_titles = {
        "create_payment": "Payments",
        "create_refund": "Refunds",
        "create_settlement": "Settlements",
        "create_void": "Voids",
        "get_chargebacks": "Chargebacks",
        "hosted_checkout": "Hosted Payment Page",
        "create_payment_link": "Payment links",
    }

    # Map endpoint to section for full response details
    base_id = endpoint_id.split("_", 1)[-1] if "_" in endpoint_id else endpoint_id
    for sec_key, sec_title in section_titles.items():
        if base_id in sec_key or sec_key in endpoint_id:
            doc = docs.get_doc(f"developers.cardinity.com/{sec_title.lower().replace(' ', '-').replace('/', '-')}.md")
            if doc:
                return json.dumps({
                    "endpoint": f"{ep['method']} {ep['path']}",
                    "description": ep.get("description", ""),
                    "documentation": doc.get("content", "")[:3000],
                }, indent=2)

    return json.dumps({
        "endpoint": f"{ep['method']} {ep['path']}",
        "description": ep.get("description", ""),
    }, indent=2)


@mcp.tool()
def search_api(query: str) -> str:
    """Search across Cardinity API endpoints by keyword.

    Matches against endpoint titles, paths, descriptions, and parameter names.
    Examples: 'refund', 'recurring', '3ds', 'payment link', 'chargeback'.
    """
    results = docs.search_api(query)
    if not results:
        return f"No API endpoints found matching '{query}'. Try broader terms."
    return json.dumps(results, indent=2)


# ── Documentation Tools (3) ──────────────────────────────────


@mcp.tool()
def list_doc_topics() -> str:
    """List all available Cardinity documentation organized by category.

    Returns a browseable tree with three categories:
    - api: API reference sections (payments, refunds, 3d-secure, etc.)
    - support: Support articles (integration basics, troubleshooting)
    - plugins: E-commerce plugin guides (woocommerce, magento, etc.)
    """
    topics = docs.list_topics()
    if not topics:
        return "No documentation loaded. Run scrape_docs.py first."
    return json.dumps(topics, indent=2)


@mcp.tool()
def search_docs(query: str, product: str | None = None) -> str:
    """Search across all Cardinity documentation by keyword.

    Searches titles, topics, keywords, and content. Returns ranked results
    with snippets. Use 'product' filter: 'api', 'support', or 'plugins'.
    Follow up with get_doc(path) to read the full document.

    Examples: '3D Secure', 'OAuth', 'WooCommerce error', 'recurring payment'.
    """
    results = docs.search(query, product)
    if not results:
        return f"No docs found for '{query}'. Try broader terms."
    return json.dumps(results, indent=2)


@mcp.tool()
def get_doc(path: str) -> str:
    """Get the full content of a specific documentation page by path.

    Use after search_docs or list_doc_topics to read a specific document.
    The path is relative to the docs directory.
    """
    result = docs.get_doc(path)
    if not result:
        return f"Document not found at '{path}'. Use search_docs or list_doc_topics."
    return json.dumps(result, indent=2)


# ── Plugin Tools (3) ─────────────────────────────────────────


@mcp.tool()
def list_plugins() -> str:
    """List all supported e-commerce platforms with Cardinity plugins.

    Returns platform name, documentation URL, and title for each.
    Supported platforms: WooCommerce, Magento, OpenCart, PrestaShop,
    Shopify, Drupal Commerce, Easy Digital Downloads, UberCart, OXID, WHMCS.
    """
    plugins = docs.list_plugins()
    if not plugins:
        return "No plugin data loaded. Run scrape_docs.py first."
    return json.dumps(plugins, indent=2)


@mcp.tool()
def get_plugin_guide(platform: str) -> str:
    """Get the full installation and configuration guide for an e-commerce platform.

    Accepts platform name: 'woocommerce', 'magento', 'opencart', 'prestashop',
    'shopify', 'drupal-commerce', 'easy-digital-downloads', 'ubercart', 'oxid', 'whmcs'.

    Returns step-by-step installation instructions, configuration details,
    required credentials (Consumer Key/Secret, Project Key/Secret), and
    links to download the plugin.
    """
    result = docs.get_plugin_guide(platform)
    if not result:
        return f"Plugin guide for '{platform}' not found."
    return json.dumps(result, indent=2)


@mcp.tool()
def search_plugin_issues(query: str) -> str:
    """Search for known issues and troubleshooting guides for e-commerce plugins.

    Prioritizes support articles about e-commerce modules. Useful for finding
    solutions to common problems like OpenCart redirect issues, SDK loading errors, etc.

    Examples: 'opencart redirect', 'SDK error', 'woocommerce setup'.
    """
    results = docs.search_plugin_issues(query)
    if not results:
        return f"No plugin issues found for '{query}'. Try broader terms."
    return json.dumps(results, indent=2)


# ── Code Generation Tools (3) ────────────────────────────────


@mcp.tool()
def generate_payment_code(language: str = "curl") -> str:
    """Generate code for creating a card payment with 3DS v2 support.

    Supports: 'php', 'java', 'curl', 'nodejs'.
    Includes OAuth 1.0 authentication setup, card details, 3DS v2 browser info,
    and handling of approved/pending/declined responses.

    This is the primary integration flow for accepting card payments.
    """
    ep = docs.get_endpoint("create_payment")
    if ep and language in ep.get("code_samples", {}):
        return f"# Create Payment — {language}\n# POST https://api.cardinity.com/v1/payments\n# Auth: OAuth 1.0\n\n{ep['code_samples'][language]}"

    # Fallback: generate from template
    templates = {
        "curl": _CURL_PAYMENT,
        "php": _PHP_PAYMENT,
        "nodejs": _NODE_PAYMENT,
        "java": _JAVA_PAYMENT,
    }
    code = templates.get(language.lower())
    if not code:
        return f"Unsupported language '{language}'. Supported: php, java, curl, nodejs."
    return code


@mcp.tool()
def generate_checkout_code(language: str = "php") -> str:
    """Generate Hosted Payment Page (checkout) integration code.

    Supports: 'php', 'nodejs', 'java'.
    Includes HMAC-SHA256 signature calculation, form generation for POST to
    https://checkout.cardinity.com, and response signature verification.

    Use this when you want Cardinity to handle the payment form UI.
    Requires Project ID and Project Secret (different from API Consumer Key/Secret).
    """
    ep = docs.get_endpoint("hosted_checkout")
    if ep and language in ep.get("code_samples", {}):
        return f"# Hosted Checkout — {language}\n# POST https://checkout.cardinity.com\n# Auth: HMAC-SHA256 signature\n\n{ep['code_samples'][language]}"

    return (
        f"# Hosted Payment Page integration code for '{language}'\n"
        "# Use get_endpoint_details('hosted_checkout') for full parameter reference\n"
        "# and get_doc() to read the Hosted Payment Page documentation section."
    )


@mcp.tool()
def generate_backoffice_code(operation: str = "refund", language: str = "curl") -> str:
    """Generate code for backoffice operations on existing payments.

    Operations: 'refund', 'settlement', 'void'.
    Supports: 'php', 'java', 'curl', 'nodejs'.

    All backoffice operations reference an original payment ID.
    - Refund: Return money to customer (full or partial)
    - Settlement: Capture a previously authorized payment
    - Void: Cancel an authorized payment before settlement
    """
    op_map = {
        "refund": "create_refund",
        "settlement": "create_settlement",
        "void": "create_void",
    }

    ep_id = op_map.get(operation.lower())
    if not ep_id:
        return f"Unknown operation '{operation}'. Supported: refund, settlement, void."

    ep = docs.get_endpoint(ep_id)
    if ep and language in ep.get("code_samples", {}):
        return f"# {operation.title()} — {language}\n# {ep['method']} https://api.cardinity.com{ep['path']}\n# Auth: OAuth 1.0\n\n{ep['code_samples'][language]}"

    return (
        f"# {operation.title()} code for '{language}'\n"
        f"# Use get_endpoint_details('{ep_id}') for full parameter reference."
    )


# ── Reference Tools (2) ──────────────────────────────────────


@mcp.tool()
def list_error_codes() -> str:
    """List all Cardinity API error and response codes with descriptions.

    Error codes indicate why a request failed. Common categories:
    - 400: Validation errors (invalid parameters)
    - 401: Authentication errors (bad OAuth credentials)
    - 402: Payment declined by issuer
    - 404: Resource not found
    - 405: Method not allowed
    - 500/503: Server errors
    """
    codes = docs.list_error_codes()
    if not codes:
        return "No error codes loaded. Run scrape_docs.py first."
    return json.dumps(codes, indent=2)


@mcp.tool()
def list_test_cards() -> str:
    """List all Cardinity test card numbers with their test scenarios.

    Test cards are used with test-mode Consumer Key/Secret credentials.
    Payments are never charged in test mode. Includes cards for:
    - Successful payments (amount < 150.00)
    - Declined payments (amount >= 150.00)
    - 3D Secure enrolled cards
    - Merchant advice code testing
    """
    cards = docs.list_test_cards()
    if not cards:
        return "No test cards loaded. Run scrape_docs.py first."
    return json.dumps(cards, indent=2)


# ── Code templates ────────────────────────────────────────────
# Fallback templates when scraped code samples are not available.
# These follow the official Cardinity documentation patterns.

_CURL_PAYMENT = '''# Create Payment with Cardinity — cURL
# Auth: OAuth 1.0 (compute signature per RFC 5849)
# Endpoint: POST https://api.cardinity.com/v1/payments

curl https://api.cardinity.com/v1/payments \\
  -H "Content-Type: application/json" \\
  -H "Authorization: OAuth oauth_consumer_key=\\"YOUR_KEY\\", \\
      oauth_signature_method=\\"HMAC-SHA1\\", \\
      oauth_timestamp=\\"TIMESTAMP\\", \\
      oauth_nonce=\\"UNIQUE_NONCE\\", \\
      oauth_version=\\"1.0\\", \\
      oauth_signature=\\"COMPUTED_SIGNATURE\\"" \\
  -d '{
    "amount": "50.00",
    "currency": "EUR",
    "settle": true,
    "description": "Order #12345",
    "order_id": "12345",
    "country": "LT",
    "payment_method": "card",
    "payment_instrument": {
        "pan": "4111111111111111",
        "exp_year": 2025,
        "exp_month": 12,
        "cvc": "456",
        "holder": "John Doe"
    },
    "threeds2_data": {
        "notification_url": "https://your-site.com/3ds-callback",
        "browser_info": {
            "accept_header": "text/html",
            "browser_language": "en-US",
            "screen_width": 1920,
            "screen_height": 1080,
            "challenge_window_size": "full-screen",
            "user_agent": "Mozilla/5.0...",
            "color_depth": 24,
            "time_zone": -60
        }
    }
}'

# Response: 201 (approved), 202 (pending — redirect to 3DS), 402 (declined)
'''

_PHP_PAYMENT = '''<?php
// Create Payment with Cardinity — PHP SDK
// Install: composer require cardinity/cardinity-sdk-php

use Cardinity\\Client;
use Cardinity\\Method\\Payment;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Payment\\Create([
    'amount' => 50.00,
    'currency' => 'EUR',
    'settle' => true,
    'description' => 'Order #12345',
    'order_id' => '12345',
    'country' => 'LT',
    'payment_method' => Payment\\Create::CARD,
    'payment_instrument' => [
        'pan' => '4111111111111111',
        'exp_year' => 2025,
        'exp_month' => 12,
        'cvc' => '456',
        'holder' => 'John Doe',
    ],
    'threeds2_data' => [
        'notification_url' => 'https://your-site.com/3ds-callback',
        'browser_info' => [
            'accept_header' => 'text/html',
            'browser_language' => 'en-US',
            'screen_width' => 1920,
            'screen_height' => 1080,
            'challenge_window_size' => 'full-screen',
            'user_agent' => $_SERVER['HTTP_USER_AGENT'],
            'color_depth' => 24,
            'time_zone' => -60,
        ],
    ],
]);

try {
    $payment = $client->call($method);
    if ($payment->getStatus() == 'approved') {
        // Payment successful
    } elseif ($payment->getStatus() == 'pending') {
        // Redirect to 3DS: $payment->getThreeds2Data()->getAcsUrl()
    }
} catch (\\Cardinity\\Exception\\Declined $e) {
    // Payment declined: $e->getErrors()
}
'''

_NODE_PAYMENT = '''// Create Payment with Cardinity — Node.js SDK
// Install: npm i cardinity-nodejs

const Cardinity = require('cardinity-nodejs');
const Client = Cardinity.client();
const Payment = Cardinity.payment();

const payment = new Payment({
    amount: '50.00',
    currency: 'EUR',
    settle: true,
    description: 'Order #12345',
    order_id: '12345',
    country: 'LT',
    payment_method: 'card',
    payment_instrument: {
        pan: '4111111111111111',
        exp_year: 2025,
        exp_month: 12,
        cvc: '456',
        holder: 'John Doe',
    },
    threeds2_data: {
        notification_url: 'https://your-site.com/3ds-callback',
        browser_info: {
            accept_header: 'text/html',
            browser_language: 'en-US',
            screen_width: 1920,
            screen_height: 1080,
            challenge_window_size: 'full-screen',
            user_agent: 'Mozilla/5.0...',
            color_depth: 24,
            time_zone: -60,
        },
    },
});

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET');
client.call(payment)
    .then(response => {
        if (response.status === 'approved') {
            // Payment successful
        } else if (response.status === 'pending') {
            // Redirect to 3DS ACS URL
        }
    })
    .catch(error => {
        // Handle error
    });
'''

_JAVA_PAYMENT = '''// Create Payment with Cardinity — Java SDK
// Dependency: com.cardinity:cardinity-sdk-java

CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Payment payment = new Payment();
payment.setAmount(new BigDecimal("50.00"));
payment.setCurrency("EUR");
payment.setCountry("LT");
payment.setPaymentMethod(Payment.Method.CARD);

Card card = new Card();
card.setPan("4111111111111111");
card.setCvc(456);
card.setExpYear(2025);
card.setExpMonth(12);
card.setHolder("John Doe");
payment.setPaymentInstrument(card);

// Set 3DS v2 data
Threeds2Data threeds2Data = new Threeds2Data();
threeds2Data.setNotificationUrl("https://your-site.com/3ds-callback");
payment.setThreeds2Data(threeds2Data);

Result<Payment> result = client.createPayment(payment);

if (result.isValid() && result.getItem().getStatus() == Payment.Status.APPROVED) {
    // Payment successful
} else if (result.isValid() && result.getItem().getStatus() == Payment.Status.PENDING) {
    // Redirect to 3DS ACS
    String acsUrl = result.getItem().getThreeds2AuthorizationInformation().getAcsUrl();
} else if (result.isValid()) {
    // Payment declined
    String error = result.getItem().getError();
} else {
    // Request error
    CardinityError error = result.getCardinityError();
}
'''


# ── Server Startup ────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(description="Cardinity MCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default="stdio",
        help="Transport protocol (default: stdio)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8081,
        help="Port for SSE transport (default: 8081)",
    )
    args = parser.parse_args()

    docs.load()

    stats = docs.stats
    print(
        f"Cardinity MCP Server loaded: {stats['endpoints']} endpoints, "
        f"{stats['total_docs']} docs, {stats['plugins']} plugins, "
        f"{stats['error_codes']} error codes",
        file=sys.stderr,
    )

    if args.transport == "sse":
        mcp.settings.port = args.port
        mcp.run(transport="sse")
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
