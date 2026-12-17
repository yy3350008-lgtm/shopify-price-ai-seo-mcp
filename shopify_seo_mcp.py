#!/usr/bin/env python3
"""Shopify Price/Stock Monitor & AI SEO / GEO Schema Auditor — CLI + MCP Server."""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

SHOPIFY_ACTOR = "ponderable_zeitgeist~ecommerce-shopify-price-stock-monitor"
AI_SEO_ACTOR = "ponderable_zeitgeist~ai-seo-geo-schema-auditor"
SHOPIFY_STORE_URL = "https://apify.com/ponderable_ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor"
AI_SEO_STORE_URL = "https://apify.com/ponderable_ponderable_zeitgeist/ai-seo-geo-schema-auditor"
ROOT = Path(__file__).resolve().parent


def _load_demo(filename: str) -> list[dict[str, Any]]:
    path = ROOT / "examples" / filename
    return json.loads(path.read_text(encoding="utf-8"))


def call_apify_actor(actor_slug: str, payload: dict[str, Any], token: str | None = None, timeout: int = 120) -> list[dict[str, Any]]:
    api_token = (token or os.environ.get("APIFY_TOKEN", "")).strip()
    if not api_token:
        raise RuntimeError(
            "APIFY_TOKEN is not set. Run with --demo for an instant offline sample, "
            "or grab a free Apify API token ($5/mo free credits, no card needed) at "
            "https://console.apify.com/settings/integrations"
        )
    qs = urllib.parse.urlencode({"token": api_token, "clean": "true", "format": "json"})
    url = f"https://api.apify.com/v2/acts/{actor_slug}/run-sync-get-dataset-items?{qs}"
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": "shopify-price-ai-seo-mcp/0.1.0"},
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


MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "monitor_shopify_store",
        "description": (
            "Extract real-time Shopify product prices, compare-at discounts, stock availability, "
            "SKUs/barcodes, and discount alert flags via Apify Actor "
            "ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor."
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
                "serverInfo": {"name": "shopify-price-ai-seo-mcp", "version": "0.1.0"},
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
                items = monitor_shopify_store(
                    store_url=args.get("store_url", "https://tentree.com"),
                    max_products=int(args.get("max_products", 10)),
                    target_currency=str(args.get("target_currency", "USD")),
                    include_variants=bool(args.get("include_variants", False)),
                    demo=bool(args.get("demo", False)),
                )
            elif name == "audit_ai_seo_geo":
                items = audit_ai_seo_geo(
                    url=args.get("url", "https://apify.com"),
                    check_llms_txt=bool(args.get("check_llms_txt", True)),
                    check_ai_bots=bool(args.get("check_ai_bots", True)),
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
                    "content": [{"type": "text", "text": json.dumps(items, indent=2, ensure_ascii=False)}],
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


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="shopify-seo-mcp",
        description="CLI & MCP Server for Shopify Competitor Price Monitoring and AI SEO / GEO Auditing.",
    )
    sub = p.add_subparsers(dest="cmd")

    sp_shop = sub.add_parser("shopify", help="Monitor a Shopify store for prices, discounts, and stock")
    sp_shop.add_argument("url", nargs="?", default="https://tentree.com", help="Shopify store or product URL")
    sp_shop.add_argument("--max-products", type=int, default=5, help="Max products to fetch (1-250)")
    sp_shop.add_argument("--currency", default="USD", help="Normalized currency code (e.g. USD, EUR)")
    sp_shop.add_argument("--variants", action="store_true", help="Include every individual variant row")
    sp_shop.add_argument("--demo", action="store_true", help="Run instant offline demo with real sample dataset")

    sp_seo = sub.add_parser("seo", help="Audit a URL for AI SEO, GEO score, llms.txt, AI bots & Schema.org")
    sp_seo.add_argument("url", nargs="?", default="https://apify.com", help="Webpage URL to audit")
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
        print(json.dumps(items, indent=2, ensure_ascii=False))
        if args.demo:
            print(
                f"[Demo Mode] Live cloud Actor: {SHOPIFY_STORE_URL} — Set APIFY_TOKEN (free $5/mo tier = ~1,500+ runs) and omit --demo to monitor any live Shopify store.",
                file=sys.stderr,
            )
        return 0
    if args.cmd == "seo":
        items = audit_ai_seo_geo(url=args.url, demo=args.demo)
        print(json.dumps(items, indent=2, ensure_ascii=False))
        if args.demo:
            print(
                f"[Demo Mode] Live cloud Actor: {AI_SEO_STORE_URL} — Set APIFY_TOKEN (free $5/mo tier = ~1,500+ runs) and omit --demo to audit any live website.",
                file=sys.stderr,
            )
        return 0
    build_parser().print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())