#!/usr/bin/env python3
"""Shopify Price/Stock Monitor & AI SEO / GEO Schema Auditor — Zero-Dependency CLI, GitHub Action & MCP Server."""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

__version__ = "0.2.1"

SHOPIFY_ACTOR = "ponderable_zeitgeist~ecommerce-shopify-price-stock-monitor"
AI_SEO_ACTOR = "ponderable_zeitgeist~ai-seo-geo-schema-auditor"
SHOPIFY_STORE_URL = "https://apify.com/ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor"
AI_SEO_STORE_URL = "https://apify.com/ponderable_zeitgeist/ai-seo-geo-schema-auditor"
ROOT = Path(__file__).resolve().parent

_EMBEDDED_DEMO_FIXTURES: dict[str, list[dict[str, Any]]] = {
    "tentree_shopify_sample.json": [
        {
            "snapshotId": "f06a46beee69e168",
            "scrapedAt": "2026-12-16T23:47:06Z",
            "platform": "shopify",
            "storeDomain": "tentree.com",
            "brand": "tentree",
            "productId": "8143577153722",
            "productTitle": "Nimbus Insulated Rain Jacket",
            "productType": "Womens",
            "variantId": "44905231319226",
            "variantTitle": "Summary (5/5 variants in stock)",
            "sku": "TCW5970-0164-XS",
            "barcode": "661814772226",
            "currency": "USD",
            "price": 222.4,
            "compareAtPrice": 278,
            "discountPct": 20,
            "normalizedCurrency": "USD",
            "priceNormalized": 222.4,
            "compareAtNormalized": 278,
            "inStock": True,
            "totalVariants": 5,
            "availableVariants": 5,
            "inventoryQuantity": None,
            "alertFlags": ["DISCOUNT_15PCT_PLUS"],
            "tags": ["best-sellers", "in-stock", "jackets-coats", "outerwear"],
            "imageUrl": "https://cdn.shopify.com/s/files/1/2341/3995/files/A004905-R1-16-17_2.jpg?v=1795652779",
            "productUrl": "https://tentree.com/products/nimbus-insulated-rain-jacket-meteorite-black",
        }
    ],
    "apify_ai_seo_geo_sample.json": [
        {
            "url": "https://apify.com",
            "requestedUrl": "https://apify.com",
            "domain": "apify.com",
            "statusCode": 200,
            "redirectCount": 0,
            "responseTimeMs": 172,
            "grade": "A+",
            "overallScore": 97,
            "geoScore": 94,
            "seoScore": 100,
            "criticalIssuesCount": 0,
            "warningIssuesCount": 0,
            "opportunityCount": 1,
            "hasLlmsTxt": True,
            "hasLlmsFullTxt": False,
            "hasRobotsTxt": True,
            "hasSitemapXml": True,
            "allowedAiBotsCount": 10,
            "blockedAiBots": [],
            "aiCrawlerAccess": {
                "GPTBot": "allowed_wildcard",
                "OAI-SearchBot": "allowed_wildcard",
                "ChatGPT-User": "allowed_wildcard",
                "ClaudeBot": "allowed_wildcard",
                "PerplexityBot": "allowed_wildcard",
                "Google-Extended": "allowed_wildcard",
                "Applebot-Extended": "allowed_wildcard",
                "CCBot": "allowed_wildcard",
                "Amazonbot": "allowed_wildcard",
                "Bytespider": "allowed_wildcard",
            },
            "schemaTypes": ["Organization", "SoftwareApplication", "WebSite"],
            "schemaErrors": [],
            "issues": [
                {
                    "severity": "opportunity",
                    "category": "GEO",
                    "code": "NO_QA_HEADINGS_OR_FAQ",
                    "message": "No question-style H2/H3 headings or FAQPage schema detected.",
                    "fix": "Add an FAQ section with natural-language question headings matching conversational AI prompts.",
                }
            ],
        }
    ],
}


def _load_demo(filename: str) -> list[dict[str, Any]]:
    path = ROOT / "examples" / filename
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    if filename in _EMBEDDED_DEMO_FIXTURES:
        return copy.deepcopy(_EMBEDDED_DEMO_FIXTURES[filename])
    raise FileNotFoundError(f"Demo fixture not found: {filename}")


def call_apify_actor(actor_slug: str, payload: dict[str, Any], token: str | None = None, timeout: int = 120) -> list[dict[str, Any]]:
    api_token = (token or os.environ.get("APIFY_TOKEN", "")).strip()
    if not api_token:
        store_link = SHOPIFY_STORE_URL if "shopify" in actor_slug else AI_SEO_STORE_URL
        raise RuntimeError(
            f"APIFY_TOKEN is not set. Pass demo=true (or --demo) for an instant offline preview, "
            f"try it free in your browser at {store_link}, or copy a free Apify API token "
            f"($5/mo free credits = ~1,500+ runs/mo, no credit card) at https://console.apify.com/settings/integrations"
        )
    qs = urllib.parse.urlencode({"token": api_token, "clean": "true", "format": "json"})
    url = f"https://api.apify.com/v2/acts/{actor_slug}/run-sync-get-dataset-items?{qs}"
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": f"shopify-price-ai-seo-mcp/{__version__}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            data = json.loads(raw)
            return data if isinstance(data, list) else [data]
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:400]
        raise RuntimeError(f"Apify API HTTP {exc.code}: {detail}") from exc


def monitor_shopify_store(
    store_url: str = "https://tentree.com",
    max_products: int = 10,
    target_currency: str = "USD",
    include_variants: bool = False,
    demo: bool = False,
    token: str | None = None,
) -> list[dict[str, Any]]:
    if demo:
        return _load_demo("tentree_shopify_sample.json")
    payload = {
        "storeUrls": [store_url],
        "maxProductsPerStore": max(1, min(int(max_products), 250)),
        "targetCurrency": target_currency.upper(),
        "includeAllVariants": bool(include_variants),
    }
    return call_apify_actor(SHOPIFY_ACTOR, payload, token=token)


def compare_shopify_competitors(
    store_urls: list[str] | None = None,
    max_products_per_store: int = 10,
    target_currency: str = "USD",
    demo: bool = False,
    token: str | None = None,
) -> dict[str, Any]:
    urls = [u.strip() for u in (store_urls or ["https://tentree.com"]) if u and u.strip()][:5]
    if demo:
        items = _load_demo("tentree_shopify_sample.json")
    else:
        payload = {
            "storeUrls": urls,
            "maxProductsPerStore": max(1, min(int(max_products_per_store), 100)),
            "targetCurrency": target_currency.upper(),
            "includeAllVariants": False,
        }
        items = call_apify_actor(SHOPIFY_ACTOR, payload, token=token, timeout=180)

    by_store: dict[str, list[dict[str, Any]]] = {}
    for it in items:
        dom = str(it.get("storeDomain") or it.get("storeUrl") or "unknown")
        by_store.setdefault(dom, []).append(it)

    summaries = []
    for dom, prods in by_store.items():
        prices = [float(p["price"]) for p in prods if isinstance(p.get("price"), (int, float))]
        discounts = [float(p.get("discountPct") or 0) for p in prods]
        in_stock_cnt = sum(1 for p in prods if p.get("inStock"))
        alerts = sorted({flag for p in prods for flag in (p.get("alertFlags") or [])})
        summaries.append({
            "storeDomain": dom,
            "productsSampled": len(prods),
            "avgPrice": round(sum(prices) / len(prices), 2) if prices else None,
            "minPrice": min(prices) if prices else None,
            "maxPrice": max(prices) if prices else None,
            "maxDiscountPct": round(max(discounts), 1) if discounts else 0.0,
            "inStockRatePct": round(100.0 * in_stock_cnt / len(prods), 1) if prods else 0.0,
            "alertFlags": alerts,
        })
    return {"storesCompared": len(summaries), "currency": target_currency.upper(), "storeSummaries": summaries, "items": items}


def audit_ai_seo_geo(
    url: str = "https://apify.com",
    check_llms_txt: bool = True,
    check_ai_bots: bool = True,
    demo: bool = False,
    token: str | None = None,
) -> list[dict[str, Any]]:
    if demo:
        return _load_demo("apify_ai_seo_geo_sample.json")
    payload = {
        "urls": [url],
        "maxPages": 1,
        "checkLlmsTxt": bool(check_llms_txt),
        "checkRobotsAiBots": bool(check_ai_bots),
    }
    return call_apify_actor(AI_SEO_ACTOR, payload, token=token)


def render_shopify_markdown(items: list[dict[str, Any]]) -> str:
    lines = [
        "### Shopify Price & Stock Telemetry",
        "",
        "| Store | Product | Price | Discount | Stock | SKU | Alerts |",
        "|---|---|---:|---:|---|---|---|",
    ]
    for it in items[:25]:
        price = f"{it.get('price', '-')} {it.get('currency', '')}".strip()
        disc = f"-{it.get('discountPct', 0)}%" if it.get("discountPct") else "0%"
        stock = "In Stock" if it.get("inStock") else "Sold Out"
        alerts = ", ".join(it.get("alertFlags") or []) or "-"
        title = str(it.get("productTitle") or it.get("title") or "-")[:48].replace("|", "/")
        lines.append(f"| {it.get('storeDomain', '-')} | {title} | {price} | {disc} | {stock} | `{it.get('sku') or '-'}` | {alerts} |")
    return "\n".join(lines)


def render_compare_markdown(report: dict[str, Any]) -> str:
    ccy = report.get("currency", "USD")
    lines = [
        f"### Multi-Store Shopify Competitor Benchmark ({ccy})",
        "",
        "| Store | Sampled | Avg Price | Min–Max | Max Discount | In-Stock Rate | Alerts |",
        "|---|---:|---:|---|---:|---:|---|",
    ]
    for s in report.get("storeSummaries") or []:
        avg_p = f"{s.get('avgPrice')} {ccy}" if s.get("avgPrice") is not None else "-"
        rng = f"{s.get('minPrice')}–{s.get('maxPrice')} {ccy}" if s.get("minPrice") is not None else "-"
        alerts = ", ".join(s.get("alertFlags") or []) or "-"
        lines.append(
            f"| {s.get('storeDomain', '-')} | {s.get('productsSampled', 0)} | {avg_p} | {rng} | "
            f"-{s.get('maxDiscountPct', 0)}% | {s.get('inStockRatePct', 0)}% | {alerts} |"
        )
    return "\n".join(lines)


def render_seo_markdown(items: list[dict[str, Any]]) -> str:
    lines = [
        "### AI SEO, GEO & Schema.org Readiness Report",
        "",
        "| Domain | Grade | Overall | GEO Score | SEO Score | `llms.txt` | JSON-LD Schemas |",
        "|---|---:|---:|---:|---:|---|---|",
    ]
    for it in items:
        llms = "Yes" if it.get("hasLlmsTxt") else "Missing"
        schemas = ", ".join(it.get("schemaTypes") or []) or str(it.get("schemaCount", 0))
        lines.append(
            f"| {it.get('domain') or it.get('url', '-')} | **{it.get('grade', '-')}** | "
            f"{it.get('overallScore', '-')}/100 | {it.get('geoScore', '-')}/100 | "
            f"{it.get('seoScore', '-')}/100 | {llms} | {schemas} |"
        )
    return "\n".join(lines)


MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "monitor_shopify_store",
        "description": (
            "Extract real-time Shopify product prices, compare-at markdowns, discount percentages, "
            "variant stock availability, SKUs/barcodes, and DISCOUNT_15PCT_PLUS / LOW_STOCK alerts "
            "via Apify Actor ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "store_url": {"type": "string", "description": "Shopify store or product URL (e.g. https://tentree.com)"},
                "max_products": {"type": "integer", "default": 10, "minimum": 1, "maximum": 250},
                "target_currency": {"type": "string", "default": "USD"},
                "include_variants": {"type": "boolean", "default": False},
                "demo": {"type": "boolean", "default": False, "description": "Return bundled verified sample without APIFY_TOKEN"},
            },
            "required": ["store_url"],
        },
    },
    {
        "name": "audit_ai_seo_geo",
        "description": (
            "Audit any URL for AI Search / Generative Engine Optimization (GEO), llms.txt presence, "
            "GPTBot/ClaudeBot/PerplexityBot robots.txt permissions, Schema.org JSON-LD validity, "
            "and technical SEO scores (0-100) via Apify Actor ponderable_zeitgeist/ai-seo-geo-schema-auditor."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Target webpage URL to audit (e.g. https://apify.com)"},
                "check_llms_txt": {"type": "boolean", "default": True},
                "check_ai_bots": {"type": "boolean", "default": True},
                "demo": {"type": "boolean", "default": False, "description": "Return bundled verified sample without APIFY_TOKEN"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "compare_shopify_competitors",
        "description": (
            "Compare 1 to 5 Shopify competitor storefronts side-by-side (min/avg/max price, max flash-sale discount %, "
            "in-stock rate %, and price-drop alert flags) in a single normalized currency."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "store_urls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of 1-5 Shopify competitor URLs (e.g. ['https://tentree.com', 'https://allbirds.com'])",
                },
                "max_products_per_store": {"type": "integer", "default": 10, "minimum": 1, "maximum": 100},
                "target_currency": {"type": "string", "default": "USD"},
                "demo": {"type": "boolean", "default": False, "description": "Return bundled verified sample without APIFY_TOKEN"},
            },
            "required": ["store_urls"],
        },
    },
]


def handle_mcp_request(msg: dict[str, Any]) -> dict[str, Any] | None:
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "notifications/initialized" or req_id is None:
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "shopify-price-ai-seo-mcp", "version": __version__},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": MCP_TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name == "monitor_shopify_store":
                payload: Any = monitor_shopify_store(
                    store_url=args.get("store_url", "https://tentree.com"),
                    max_products=int(args.get("max_products", 10)),
                    target_currency=str(args.get("target_currency", "USD")),
                    include_variants=bool(args.get("include_variants", False)),
                    demo=bool(args.get("demo", False)),
                )
            elif name == "audit_ai_seo_geo":
                payload = audit_ai_seo_geo(
                    url=args.get("url", "https://apify.com"),
                    check_llms_txt=bool(args.get("check_llms_txt", True)),
                    check_ai_bots=bool(args.get("check_ai_bots", True)),
                    demo=bool(args.get("demo", False)),
                )
            elif name == "compare_shopify_competitors":
                payload = compare_shopify_competitors(
                    store_urls=list(args.get("store_urls") or ["https://tentree.com"]),
                    max_products_per_store=int(args.get("max_products_per_store", 10)),
                    target_currency=str(args.get("target_currency", "USD")),
                    demo=bool(args.get("demo", False)),
                )
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {name}"},
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, indent=2, ensure_ascii=False)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_mcp_stdio() -> int:
    nl = chr(10)
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            continue
        resp = handle_mcp_request(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + nl)
            sys.stdout.flush()
    return 0


def _write_step_summary(md: str) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as fh:
            fh.write(md + "\n\n")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="shopify-price-ai-seo-mcp",
        description="Zero-dependency CLI, GitHub Action & MCP Server for Shopify Price Monitoring and AI SEO / GEO Auditing.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="cmd")

    sp_shop = sub.add_parser("shopify", help="Monitor a Shopify store for prices, discounts, and stock")
    sp_shop.add_argument("url", nargs="?", default="https://tentree.com", help="Shopify store or product URL")
    sp_shop.add_argument("--max-products", type=int, default=5, help="Max products to fetch (1-250)")
    sp_shop.add_argument("--currency", default="USD", help="Normalized currency code (e.g. USD, EUR)")
    sp_shop.add_argument("--variants", action="store_true", help="Include every individual variant row")
    sp_shop.add_argument("--format", choices=("json", "markdown"), default="json", help="Output format")
    sp_shop.add_argument("--step-summary", action="store_true", help="Append Markdown report to GITHUB_STEP_SUMMARY")
    sp_shop.add_argument("--demo", action="store_true", help="Run instant offline demo with real sample dataset")

    sp_cmp = sub.add_parser("compare", help="Compare 1-5 Shopify competitor stores side-by-side")
    sp_cmp.add_argument("urls", nargs="*", default=["https://tentree.com"], help="1-5 Shopify store URLs")
    sp_cmp.add_argument("--max-products", type=int, default=10, help="Max products per store (1-100)")
    sp_cmp.add_argument("--currency", default="USD", help="Normalized currency code")
    sp_cmp.add_argument("--format", choices=("json", "markdown"), default="json", help="Output format")
    sp_cmp.add_argument("--step-summary", action="store_true", help="Append Markdown report to GITHUB_STEP_SUMMARY")
    sp_cmp.add_argument("--demo", action="store_true", help="Run instant offline demo with real sample dataset")

    sp_seo = sub.add_parser("seo", help="Audit a URL for AI SEO, GEO score, llms.txt, AI bots & Schema.org")
    sp_seo.add_argument("url", nargs="?", default="https://apify.com", help="Webpage URL to audit")
    sp_seo.add_argument("--fail-under-geo-score", type=int, default=0, help="Exit non-zero if geoScore is below threshold (CI gate)")
    sp_seo.add_argument("--format", choices=("json", "markdown"), default="json", help="Output format")
    sp_seo.add_argument("--step-summary", action="store_true", help="Append Markdown report to GITHUB_STEP_SUMMARY")
    sp_seo.add_argument("--demo", action="store_true", help="Run instant offline demo with real sample dataset")

    sub.add_parser("mcp", help="Start stdio Model Context Protocol (MCP) JSON-RPC 2.0 server")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "mcp":
        return run_mcp_stdio()
    if args.cmd == "shopify":
        items = monitor_shopify_store(
            store_url=args.url,
            max_products=args.max_products,
            target_currency=args.currency,
            include_variants=args.variants,
            demo=args.demo,
        )
        md = render_shopify_markdown(items)
        if args.step_summary:
            _write_step_summary(md)
        print(md if args.format == "markdown" else json.dumps(items, indent=2, ensure_ascii=False))
        if args.demo:
            print(
                f"[Demo Mode] Live cloud Actor: {SHOPIFY_STORE_URL} — Set APIFY_TOKEN (free $5/mo tier = ~1,500+ runs) and omit --demo to monitor any live Shopify store.",
                file=sys.stderr,
            )
        return 0
    if args.cmd == "compare":
        report = compare_shopify_competitors(
            store_urls=args.urls,
            max_products_per_store=args.max_products,
            target_currency=args.currency,
            demo=args.demo,
        )
        md = render_compare_markdown(report)
        if args.step_summary:
            _write_step_summary(md)
        print(md if args.format == "markdown" else json.dumps(report, indent=2, ensure_ascii=False))
        if args.demo:
            print(
                f"[Demo Mode] Live cloud Actor: {SHOPIFY_STORE_URL} — Set APIFY_TOKEN (free $5/mo tier = ~1,500+ runs) and omit --demo to compare live Shopify competitors.",
                file=sys.stderr,
            )
        return 0
    if args.cmd == "seo":
        items = audit_ai_seo_geo(url=args.url, demo=args.demo)
        md = render_seo_markdown(items)
        if args.step_summary:
            _write_step_summary(md)
        print(md if args.format == "markdown" else json.dumps(items, indent=2, ensure_ascii=False))
        if args.demo:
            print(
                f"[Demo Mode] Live cloud Actor: {AI_SEO_STORE_URL} — Set APIFY_TOKEN (free $5/mo tier = ~1,500+ runs) and omit --demo to audit any live website.",
                file=sys.stderr,
            )
        if args.fail_under_geo_score > 0 and items:
            geo = int(items[0].get("geoScore") or items[0].get("overallScore") or 0)
            if geo < args.fail_under_geo_score:
                print(f"[CI Gate Failed] geoScore {geo} < required {args.fail_under_geo_score}", file=sys.stderr)
                return 2
        return 0
    build_parser().print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
