#!/usr/bin/env python3
"""Shopify Price/Stock Monitor & AI SEO / GEO Schema Auditor — Zero-Dependency CLI, GitHub Action & MCP Server."""
from __future__ import annotations

import argparse
import copy
import datetime as _dt
import hashlib as _hashlib
import html as _html
import json
import os
from pathlib import Path
import re as _re
import sys
import time as _time
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

__version__ = "0.3.2"

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


SHOPIFY_ACTOR = "ponderable_zeitgeist~ecommerce-shopify-price-stock-monitor"
AI_SEO_ACTOR = "ponderable_zeitgeist~ai-seo-geo-schema-auditor"
SHOPIFY_STORE_URL = "https://apify.com/ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor"
AI_SEO_STORE_URL = "https://apify.com/ponderable_zeitgeist/ai-seo-geo-schema-auditor"
ROOT = Path(__file__).resolve().parent

AI_BOTS: tuple[str, ...] = (
    "GPTBot",
    "OAI-SearchBot",
    "ChatGPT-User",
    "ClaudeBot",
    "PerplexityBot",
    "Google-Extended",
    "Applebot-Extended",
    "CCBot",
    "Amazonbot",
    "Bytespider",
)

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


def _normalize_http_url(raw_url: str) -> str:
    u = (raw_url or "").strip()
    if not u:
        return "https://tentree.com"
    if not u.startswith(("http://", "https://")):
        u = "https://" + u
    return u


def _default_headers(accept: str = "text/html,application/json,*/*") -> dict[str, str]:
    return {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": accept,
        "Accept-Language": "en-US,en;q=0.9",
    }


class _RedirectCounter(urllib.request.HTTPRedirectHandler):
    def __init__(self) -> None:
        super().__init__()
        self.count = 0

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        self.count += 1
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _fetch_url(url: str, accept: str = "text/html,application/json,*/*", timeout: int = 20, max_bytes: int = 800_000) -> dict[str, Any]:
    redir = _RedirectCounter()
    opener = urllib.request.build_opener(redir)
    req = urllib.request.Request(url, headers=_default_headers(accept=accept))
    t0 = _time.perf_counter()
    try:
        with opener.open(req, timeout=timeout) as resp:
            raw = resp.read(max_bytes) if max_bytes > 0 else resp.read()
            elapsed_ms = int(round((_time.perf_counter() - t0) * 1000))
            ctype = str(resp.headers.get("Content-Type") or "")
            return {
                "ok": True,
                "status": int(getattr(resp, "status", 200) or 200),
                "final_url": str(resp.geturl() or url),
                "redirects": redir.count,
                "elapsed_ms": elapsed_ms,
                "content_type": ctype,
                "text": raw.decode("utf-8", errors="replace"),
            }
    except urllib.error.HTTPError as exc:
        elapsed_ms = int(round((_time.perf_counter() - t0) * 1000))
        body = ""
        try:
            body = exc.read(40_000).decode("utf-8", errors="replace")
        except Exception:
            pass
        return {
            "ok": False,
            "status": int(exc.code),
            "final_url": str(exc.geturl() or url),
            "redirects": redir.count,
            "elapsed_ms": elapsed_ms,
            "content_type": str(exc.headers.get("Content-Type") if exc.headers else ""),
            "text": body,
        }
    except Exception as exc:
        elapsed_ms = int(round((_time.perf_counter() - t0) * 1000))
        return {
            "ok": False,
            "status": 0,
            "final_url": url,
            "redirects": redir.count,
            "elapsed_ms": elapsed_ms,
            "content_type": "",
            "text": "",
            "error": str(exc),
        }


def _to_float(val: Any) -> float | None:
    if val is None or val == "":
        return None
    try:
        f = float(val)
        return round(f, 2) if f > 0 else (0.0 if f == 0 else None)
    except Exception:
        return None


def parse_shopify_products_payload(
    products: list[dict[str, Any]],
    base_url: str,
    store_domain: str,
    currency: str = "USD",
    include_variants: bool = False,
    max_products: int = 10,
) -> list[dict[str, Any]]:
    now_iso = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out: list[dict[str, Any]] = []
    for prod in products[:max(1, max_products)]:
        if not isinstance(prod, dict):
            continue
        pid = str(prod.get("id") or "")
        ptitle = str(prod.get("title") or "").strip()
        handle = str(prod.get("handle") or "").strip()
        vendor = str(prod.get("vendor") or store_domain).strip()
        ptype = str(prod.get("product_type") or "").strip()
        raw_tags = prod.get("tags") or []
        if isinstance(raw_tags, str):
            tags = [t.strip() for t in raw_tags.split(",") if t.strip()]
        elif isinstance(raw_tags, list):
            tags = [str(t).strip() for t in raw_tags if str(t).strip()]
        else:
            tags = []
        images = prod.get("images") or []
        img_url = ""
        if isinstance(images, list) and images and isinstance(images[0], dict):
            img_url = str(images[0].get("src") or "")
        elif isinstance(prod.get("image"), dict):
            img_url = str(prod["image"].get("src") or "")
        prod_url = f"{base_url.rstrip('/')}/products/{handle}" if handle else base_url

        variants = [v for v in (prod.get("variants") or []) if isinstance(v, dict)]
        if not variants:
            continue
        total_v = len(variants)
        avail_v = sum(1 for v in variants if bool(v.get("available", True)))

        if include_variants:
            target_variants = variants
        else:
            in_stock_vars = [v for v in variants if bool(v.get("available", True))]
            pool = in_stock_vars if in_stock_vars else variants
            pool_sorted = sorted(pool, key=lambda x: (_to_float(x.get("price")) is None, _to_float(x.get("price")) or 0.0))
            target_variants = [pool_sorted[0]]

        for v in target_variants:
            vid = str(v.get("id") or "")
            price = _to_float(v.get("price"))
            cmp_price = _to_float(v.get("compare_at_price"))
            disc_pct = 0.0
            if price is not None and cmp_price is not None and cmp_price > price and cmp_price > 0:
                disc_pct = round(((cmp_price - price) / cmp_price) * 100.0, 1)
            in_stock = bool(v.get("available", True)) if include_variants else (avail_v > 0)
            vtitle = (
                str(v.get("title") or "Default Title")
                if include_variants
                else f"Summary ({avail_v}/{total_v} variants in stock)"
            )
            alerts: list[str] = []
            if disc_pct >= 30.0:
                alerts.append("DISCOUNT_30PCT_PLUS")
            elif disc_pct >= 15.0:
                alerts.append("DISCOUNT_15PCT_PLUS")
            if not in_stock:
                alerts.append("OUT_OF_STOCK")
            elif 0 < avail_v <= 1 and total_v >= 3:
                alerts.append("LOW_STOCK")

            inv_qty = v.get("inventory_quantity") if isinstance(v.get("inventory_quantity"), int) else None
            snap_id = _hashlib.sha1(f"{store_domain}:{pid}:{vid}".encode("utf-8")).hexdigest()[:16]
            out.append({
                "snapshotId": snap_id,
                "scrapedAt": now_iso,
                "platform": "shopify",
                "storeDomain": store_domain,
                "brand": vendor,
                "productId": pid,
                "productTitle": ptitle,
                "productType": ptype,
                "variantId": vid,
                "variantTitle": vtitle,
                "sku": str(v.get("sku") or "").strip(),
                "barcode": str(v.get("barcode") or "").strip(),
                "currency": currency,
                "price": price,
                "compareAtPrice": cmp_price,
                "discountPct": disc_pct,
                "normalizedCurrency": currency,
                "priceNormalized": price,
                "compareAtNormalized": cmp_price,
                "inStock": in_stock,
                "totalVariants": total_v,
                "availableVariants": avail_v,
                "inventoryQuantity": inv_qty,
                "alertFlags": alerts,
                "tags": tags[:15],
                "imageUrl": img_url,
                "productUrl": prod_url,
            })
    return out


def _direct_shopify_monitor(
    store_url: str,
    max_products: int = 10,
    target_currency: str = "USD",
    include_variants: bool = False,
) -> list[dict[str, Any]]:
    norm = _normalize_http_url(store_url)
    parsed = urllib.parse.urlparse(norm)
    base = f"{parsed.scheme}://{parsed.netloc}"
    limit = max(1, min(int(max_products), 250))
    path = parsed.path or ""

    if "/products/" in path:
        handle = path.split("/products/", 1)[1].strip("/").split("/")[0].split(".")[0]
        api_url = f"{base}/products/{handle}.json"
    elif "/collections/" in path:
        col = path.split("/collections/", 1)[1].strip("/").split("/")[0]
        api_url = f"{base}/collections/{col}/products.json?limit={limit}"
    else:
        api_url = f"{base}/products.json?limit={limit}"

    res = _fetch_url(api_url, accept="application/json,*/*", timeout=20, max_bytes=2_500_000)
    if not res["ok"] and res["status"] in (403, 429) and "/products.json" in api_url and "/collections/" not in api_url:
        alt_url = f"{base}/collections/all/products.json?limit={limit}"
        alt_res = _fetch_url(alt_url, accept="application/json,*/*", timeout=20, max_bytes=2_500_000)
        if alt_res["ok"]:
            res = alt_res
    if not res["ok"] and res["status"] in (403, 429):
        # Retry once bypassing ambient HTTP_PROXY if shared proxy IP is rate-limited
        try:
            no_px_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _RedirectCounter())
            req_np = urllib.request.Request(api_url, headers=_default_headers(accept="application/json,*/*"))
            with no_px_opener.open(req_np, timeout=15) as r_np:
                raw_np = r_np.read(2_500_000)
                res = {
                    "ok": True,
                    "status": int(getattr(r_np, "status", 200) or 200),
                    "final_url": str(r_np.geturl() or api_url),
                    "redirects": 0,
                    "elapsed_ms": 0,
                    "content_type": str(r_np.headers.get("Content-Type") or ""),
                    "text": raw_np.decode("utf-8", errors="replace"),
                }
        except Exception:
            pass
    if not res["ok"]:
        err_msg = res.get("error") or f"HTTP {res['status']}"
        raise RuntimeError(
            f"Direct Shopify /products.json request to {api_url} returned {err_msg}. "
            f"Ensure {base} is a public Shopify storefront, or set APIFY_TOKEN for cloud proxy extraction."
        )
    final_parsed = urllib.parse.urlparse(res["final_url"])
    final_base = f"{final_parsed.scheme}://{final_parsed.netloc}"
    store_domain = final_parsed.netloc.lower().removeprefix("www.")
    try:
        payload = json.loads(res["text"])
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Non-JSON response from {api_url}; target may not expose public Shopify /products.json.") from exc

    if isinstance(payload, dict) and isinstance(payload.get("product"), dict):
        products = [payload["product"]]
    elif isinstance(payload, dict) and isinstance(payload.get("products"), list):
        products = payload["products"]
    else:
        products = []

    detected_ccy = (target_currency or "USD").upper()
    cart_res = _fetch_url(f"{final_base}/cart.js", accept="application/json,*/*", timeout=4, max_bytes=30_000)
    if cart_res["ok"] and cart_res["text"]:
        try:
            cart_obj = json.loads(cart_res["text"])
            if isinstance(cart_obj, dict) and cart_obj.get("currency"):
                detected_ccy = str(cart_obj["currency"]).upper()
        except Exception:
            pass

    return parse_shopify_products_payload(
        products=products,
        base_url=final_base,
        store_domain=store_domain,
        currency=detected_ccy,
        include_variants=include_variants,
        max_products=limit,
    )


def parse_robots_ai_bots(robots_txt: str) -> tuple[dict[str, str], list[str], bool]:
    """Parse robots.txt for 10 AI crawlers and Sitemap presence."""
    groups: list[tuple[list[str], list[tuple[str, str]]]] = []
    cur_agents: list[str] = []
    cur_rules: list[tuple[str, str]] = []
    has_sitemap_line = False

    for raw_line in robots_txt.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = line.split(":", 1)
        key = k.strip().lower()
        val = v.strip()
        if key == "sitemap" and val:
            has_sitemap_line = True
            continue
        if key == "user-agent":
            if cur_rules:
                groups.append((cur_agents, cur_rules))
                cur_agents = []
                cur_rules = []
            cur_agents.append(val.lower())
        elif key in ("allow", "disallow"):
            if not cur_agents:
                cur_agents = ["*"]
            cur_rules.append((key, val))
    if cur_agents or cur_rules:
        groups.append((cur_agents, cur_rules))

    def _eval_rules(rules: list[tuple[str, str]]) -> bool:
        best_len = -1
        allowed = True
        for directive, pattern in rules:
            p = pattern.strip()
            if not p:
                if directive == "disallow" and best_len < 0:
                    allowed = True
                continue
            if p == "/" or "/".startswith(p.rstrip("*")):
                plen = len(p)
                if plen > best_len or (plen == best_len and directive == "allow"):
                    best_len = plen
                    allowed = (directive == "allow")
        return allowed

    wildcard_rules: list[tuple[str, str]] = []
    bot_specific: dict[str, list[tuple[str, str]]] = {}
    for agents, rules in groups:
        if "*" in agents:
            wildcard_rules.extend(rules)
        for bot in AI_BOTS:
            bl = bot.lower()
            if any(a == bl or bl.startswith(a.rstrip("*")) for a in agents if a != "*"):
                bot_specific.setdefault(bot, []).extend(rules)

    wildcard_ok = _eval_rules(wildcard_rules) if wildcard_rules else True
    access: dict[str, str] = {}
    blocked: list[str] = []
    for bot in AI_BOTS:
        if bot in bot_specific:
            ok = _eval_rules(bot_specific[bot])
            access[bot] = "allowed_explicit" if ok else "blocked_explicit"
            if not ok:
                blocked.append(bot)
        else:
            access[bot] = "allowed_wildcard" if wildcard_ok else "blocked_wildcard"
            if not wildcard_ok:
                blocked.append(bot)
    return access, blocked, has_sitemap_line


def _extract_jsonld_types(html_text: str) -> tuple[list[str], list[str]]:
    types: set[str] = set()
    errors: list[str] = []
    pattern = _re.compile(r"""<script[^>]+type=["']application/ld\+json["'][^>]*>(.*?)</script>""", _re.IGNORECASE | _re.DOTALL)
    blocks = pattern.findall(html_text)

    def _walk(node: Any) -> None:
        if isinstance(node, dict):
            t = node.get("@type")
            if isinstance(t, str) and t.strip():
                types.add(t.strip())
            elif isinstance(t, list):
                for item in t:
                    if isinstance(item, str) and item.strip():
                        types.add(item.strip())
            for v in node.values():
                if isinstance(v, (dict, list)):
                    _walk(v)
        elif isinstance(node, list):
            for item in node:
                _walk(item)

    for idx, raw_block in enumerate(blocks, start=1):
        cleaned = raw_block.strip()
        if not cleaned:
            continue
        try:
            obj = json.loads(cleaned)
            _walk(obj)
        except Exception as exc:
            errors.append(f"JSON-LD block #{idx}: {str(exc)[:100]}")
    return sorted(types), errors


def evaluate_ai_seo_geo_signals(
    requested_url: str,
    final_url: str,
    domain: str,
    status_code: int,
    redirect_count: int,
    response_time_ms: int,
    html_text: str,
    has_robots_txt: bool,
    robots_txt: str,
    has_llms_txt: bool,
    has_llms_full_txt: bool,
    has_sitemap_xml: bool,
    check_ai_bots: bool = True,
) -> dict[str, Any]:
    issues: list[dict[str, str]] = []

    title_m = _re.search(r"<title[^>]*>(.*?)</title>", html_text, flags=_re.IGNORECASE | _re.DOTALL)
    title_txt = _re.sub(r"\s+", " ", _html.unescape(title_m.group(1))).strip() if title_m else ""

    desc_m = _re.search(
        r"""<meta[^>]+name=["']description["'][^>]+content=["']([^"']*)["']""",
        html_text,
        flags=_re.IGNORECASE,
    ) or _re.search(
        r"""<meta[^>]+content=["']([^"']*)["'][^>]+name=["']description["']""",
        html_text,
        flags=_re.IGNORECASE,
    )
    desc_txt = _html.unescape(desc_m.group(1)).strip() if desc_m else ""

    has_canonical = bool(_re.search(r"""<link[^>]+rel=["'][^"']*canonical[^"']*["']""", html_text, flags=_re.IGNORECASE))
    has_og = bool(_re.search(r"""<meta[^>]+property=["']og:(?:title|description)["']""", html_text, flags=_re.IGNORECASE))
    robots_meta_m = _re.search(r"""<meta[^>]+name=["']robots["'][^>]+content=["']([^"']*)["']""", html_text, flags=_re.IGNORECASE)
    has_noindex = bool(robots_meta_m and "noindex" in robots_meta_m.group(1).lower())

    h1_matches = _re.findall(r"<h1\b[^>]*>(.*?)</h1>", html_text, flags=_re.IGNORECASE | _re.DOTALL)
    h23_matches = _re.findall(r"<h[23]\b[^>]*>(.*?)</h[23]>", html_text, flags=_re.IGNORECASE | _re.DOTALL)
    qa_headings = 0
    for raw_h in h23_matches:
        ht = _re.sub(r"<[^>]+>", " ", _html.unescape(raw_h)).strip()
        if "?" in ht or _re.match(r"^(what|how|why|when|where|who|which|can|does|is|are|should)\b", ht, _re.IGNORECASE):
            qa_headings += 1

    schema_types, schema_errors = _extract_jsonld_types(html_text)

    if check_ai_bots and has_robots_txt:
        ai_access, blocked_bots, robots_has_sitemap = parse_robots_ai_bots(robots_txt)
        has_sitemap_xml = has_sitemap_xml or robots_has_sitemap
    elif check_ai_bots:
        ai_access = {b: "no_robots_txt" for b in AI_BOTS}
        blocked_bots = []
    else:
        ai_access = {b: "unchecked" for b in AI_BOTS}
        blocked_bots = []
    allowed_count = len(AI_BOTS) - len(blocked_bots)

    seo_score = 0
    if 200 <= status_code < 300 and not has_noindex:
        seo_score += 25
    else:
        issues.append({
            "severity": "critical",
            "category": "SEO",
            "code": "NON_INDEXABLE_OR_HTTP_ERROR",
            "message": f"Page returned HTTP {status_code} or carries a noindex directive.",
            "fix": "Ensure the target page returns HTTP 200 without meta robots noindex.",
        })
    if 10 <= len(title_txt) <= 75:
        seo_score += 20
    elif title_txt:
        seo_score += 12
    else:
        issues.append({
            "severity": "critical",
            "category": "SEO",
            "code": "MISSING_TITLE",
            "message": "Missing <title> element.",
            "fix": "Add a concise 30-65 character <title> tag describing primary entity and value proposition.",
        })
    if len(desc_txt) >= 50:
        seo_score += 20
    elif desc_txt:
        seo_score += 10
    else:
        issues.append({
            "severity": "warning",
            "category": "SEO",
            "code": "MISSING_META_DESCRIPTION",
            "message": "Missing meta description tag.",
            "fix": "Add a 120-160 character <meta name='description'> summary for search & AI snippet grounding.",
        })
    if len(h1_matches) >= 1:
        seo_score += 15
    else:
        issues.append({
            "severity": "warning",
            "category": "SEO",
            "code": "MISSING_H1",
            "message": "No <h1> heading detected in initial HTML response.",
            "fix": "Render a clear primary <h1> heading in server-rendered HTML.",
        })
    if has_canonical:
        seo_score += 10
    if has_og:
        seo_score += 5
    if has_sitemap_xml:
        seo_score += 5

    geo_score = 0
    bot_pts = int(round(35.0 * (allowed_count / max(1, len(AI_BOTS)))))
    geo_score += bot_pts
    if blocked_bots:
        issues.append({
            "severity": "warning" if len(blocked_bots) < 5 else "critical",
            "category": "GEO",
            "code": "AI_CRAWLERS_BLOCKED",
            "message": f"robots.txt blocks {len(blocked_bots)} AI crawler(s): {', '.join(blocked_bots[:6])}.",
            "fix": "Allow search/assistant citation bots (OAI-SearchBot, ChatGPT-User, ClaudeBot, PerplexityBot) in robots.txt.",
        })
    if has_llms_txt:
        geo_score += 25
        if has_llms_full_txt:
            geo_score = min(100, geo_score + 5)
    else:
        issues.append({
            "severity": "opportunity",
            "category": "GEO",
            "code": "MISSING_LLMS_TXT",
            "message": "No /llms.txt index detected at domain root.",
            "fix": "Publish a concise Markdown /llms.txt summarizing canonical docs, pricing, and API/product pages for LLM agents.",
        })
    if schema_types and not schema_errors:
        geo_score += 25
    elif schema_types:
        geo_score += 15
    else:
        issues.append({
            "severity": "warning",
            "category": "GEO",
            "code": "MISSING_JSONLD_SCHEMA",
            "message": "No Schema.org application/ld+json structured data detected.",
            "fix": "Embed Organization, WebSite, Product, or FAQPage JSON-LD so AI answer engines verify entity facts.",
        })
    if schema_errors:
        issues.append({
            "severity": "warning",
            "category": "GEO",
            "code": "INVALID_JSONLD_SYNTAX",
            "message": "; ".join(schema_errors[:2]),
            "fix": "Validate all <script type='application/ld+json'> blocks as strict RFC 8259 JSON.",
        })
    if qa_headings > 0 or "FAQPage" in schema_types:
        geo_score += 15
    else:
        issues.append({
            "severity": "opportunity",
            "category": "GEO",
            "code": "NO_QA_HEADINGS_OR_FAQ",
            "message": "No question-style H2/H3 headings or FAQPage schema detected.",
            "fix": "Add an FAQ section with natural-language question headings matching conversational AI prompts.",
        })

    seo_score = max(0, min(100, seo_score))
    geo_score = max(0, min(100, geo_score))
    overall = int(round(0.55 * geo_score + 0.45 * seo_score))
    if overall >= 93:
        grade = "A+"
    elif overall >= 85:
        grade = "A"
    elif overall >= 75:
        grade = "B"
    elif overall >= 60:
        grade = "C"
    elif overall >= 45:
        grade = "D"
    else:
        grade = "F"

    crit_cnt = sum(1 for i in issues if i["severity"] == "critical")
    warn_cnt = sum(1 for i in issues if i["severity"] == "warning")
    opp_cnt = sum(1 for i in issues if i["severity"] == "opportunity")

    return {
        "url": final_url,
        "requestedUrl": requested_url,
        "domain": domain,
        "statusCode": status_code,
        "redirectCount": redirect_count,
        "responseTimeMs": response_time_ms,
        "title": title_txt,
        "grade": grade,
        "overallScore": overall,
        "geoScore": geo_score,
        "seoScore": seo_score,
        "criticalIssuesCount": crit_cnt,
        "warningIssuesCount": warn_cnt,
        "opportunityCount": opp_cnt,
        "hasLlmsTxt": has_llms_txt,
        "hasLlmsFullTxt": has_llms_full_txt,
        "hasRobotsTxt": has_robots_txt,
        "hasSitemapXml": has_sitemap_xml,
        "allowedAiBotsCount": allowed_count,
        "blockedAiBots": blocked_bots,
        "aiCrawlerAccess": ai_access,
        "schemaTypes": schema_types,
        "schemaErrors": schema_errors,
        "issues": issues,
    }


def _looks_like_plain_or_markdown(res: dict[str, Any]) -> bool:
    if not res.get("ok") or int(res.get("status") or 0) != 200:
        return False
    ctype = str(res.get("content_type") or "").lower()
    txt = str(res.get("text") or "").lstrip()
    if not txt or len(txt) < 16:
        return False
    head_low = txt[:200].lower()
    if "text/html" in ctype or head_low.startswith("<!doctype html") or head_low.startswith("<html"):
        return False
    return True


def _direct_audit_ai_seo_geo(
    url: str,
    check_llms_txt: bool = True,
    check_ai_bots: bool = True,
) -> list[dict[str, Any]]:
    norm = _normalize_http_url(url)
    page_res = _fetch_url(norm, accept="text/html,application/xhtml+xml,*/*", timeout=20, max_bytes=900_000)
    final_url = page_res["final_url"]
    parsed = urllib.parse.urlparse(final_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    domain = parsed.netloc.lower().removeprefix("www.")

    has_robots = False
    robots_body = ""
    if check_ai_bots:
        r_res = _fetch_url(f"{origin}/robots.txt", accept="text/plain,*/*", timeout=10, max_bytes=200_000)
        if _looks_like_plain_or_markdown(r_res):
            has_robots = True
            robots_body = r_res["text"]

    has_llms = False
    has_llms_full = False
    if check_llms_txt:
        l_res = _fetch_url(f"{origin}/llms.txt", accept="text/plain,text/markdown,*/*", timeout=10, max_bytes=200_000)
        has_llms = _looks_like_plain_or_markdown(l_res)
        lf_res = _fetch_url(f"{origin}/llms-full.txt", accept="text/plain,text/markdown,*/*", timeout=8, max_bytes=200_000)
        has_llms_full = _looks_like_plain_or_markdown(lf_res)

    has_sitemap = "sitemap:" in robots_body.lower()
    if not has_sitemap:
        sm_res = _fetch_url(f"{origin}/sitemap.xml", accept="application/xml,text/xml,*/*", timeout=8, max_bytes=30_000)
        has_sitemap = bool(
            sm_res["ok"]
            and sm_res["status"] == 200
            and ("<urlset" in sm_res["text"].lower() or "<sitemapindex" in sm_res["text"].lower())
        )

    report = evaluate_ai_seo_geo_signals(
        requested_url=norm,
        final_url=final_url,
        domain=domain,
        status_code=page_res["status"],
        redirect_count=page_res["redirects"],
        response_time_ms=page_res["elapsed_ms"],
        html_text=page_res["text"],
        has_robots_txt=has_robots,
        robots_txt=robots_body,
        has_llms_txt=has_llms,
        has_llms_full_txt=has_llms_full,
        has_sitemap_xml=has_sitemap,
        check_ai_bots=check_ai_bots,
    )
    return [report]


def _load_demo(filename: str) -> list[dict[str, Any]]:
    path = ROOT / "examples" / filename
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    if filename in _EMBEDDED_DEMO_FIXTURES:
        return copy.deepcopy(_EMBEDDED_DEMO_FIXTURES[filename])
    raise FileNotFoundError(f"Demo fixture not found: {filename}")


def call_apify_actor(actor_slug: str, payload: dict[str, Any], token: str | None = None, timeout: int = 120) -> list[dict[str, Any]]:
    api_token = (token or (os.environ.get("APIFY_TOKEN") or os.environ.get("APIFY_API_TOKEN") or "")).strip()
    if not api_token:
        store_link = SHOPIFY_STORE_URL if "shopify" in actor_slug else AI_SEO_STORE_URL
        raise RuntimeError(
            f"APIFY_TOKEN is not set. Omit APIFY_TOKEN to run direct stdlib mode, pass demo=true (or --demo), "
            f"or grab a free Apify API token at {store_link}"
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
    api_token = (token or (os.environ.get("APIFY_TOKEN") or os.environ.get("APIFY_API_TOKEN") or "")).strip()
    if api_token:
        payload = {
            "storeUrls": [store_url],
            "maxProductsPerStore": max(1, min(int(max_products), 250)),
            "targetCurrency": target_currency.upper(),
            "includeAllVariants": bool(include_variants),
        }
        return call_apify_actor(SHOPIFY_ACTOR, payload, token=api_token)
    return _direct_shopify_monitor(
        store_url=store_url,
        max_products=max_products,
        target_currency=target_currency,
        include_variants=include_variants,
    )


def compare_shopify_competitors(
    store_urls: list[str] | None = None,
    max_products_per_store: int = 10,
    target_currency: str = "USD",
    demo: bool = False,
    token: str | None = None,
) -> dict[str, Any]:
    urls = [u.strip() for u in (store_urls or ["https://tentree.com"]) if u and u.strip()][:5]
    api_token = (token or (os.environ.get("APIFY_TOKEN") or os.environ.get("APIFY_API_TOKEN") or "")).strip()
    if demo:
        items = _load_demo("tentree_shopify_sample.json")
    elif api_token:
        payload = {
            "storeUrls": urls,
            "maxProductsPerStore": max(1, min(int(max_products_per_store), 100)),
            "targetCurrency": target_currency.upper(),
            "includeAllVariants": False,
        }
        items = call_apify_actor(SHOPIFY_ACTOR, payload, token=api_token, timeout=180)
    else:
        items = []
        for u in urls:
            items.extend(
                _direct_shopify_monitor(
                    store_url=u,
                    max_products=max(1, min(int(max_products_per_store), 100)),
                    target_currency=target_currency.upper(),
                    include_variants=False,
                )
            )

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
    result: dict[str, Any] = {"storesCompared": len(summaries), "currency": target_currency.upper(), "storeSummaries": summaries, "items": items}
    if not api_token:
        result["oneClickCloudBatchUrl"] = "https://console.apify.com/actors/ponderable_zeitgeist~ecommerce-shopify-price-stock-monitor/input"
        result["cloudBatchNote"] = (
            "Zero-key direct mode ran sequentially. For scheduled price-drop webhooks, 250+ SKUs/store, "
            "or anti-bot cloud proxies ($5/mo free credit, no card): "
            "https://console.apify.com/actors/ponderable_zeitgeist~ecommerce-shopify-price-stock-monitor/input"
        )
    return result


def audit_ai_seo_geo(
    url: str = "https://apify.com",
    check_llms_txt: bool = True,
    check_ai_bots: bool = True,
    demo: bool = False,
    token: str | None = None,
) -> list[dict[str, Any]]:
    if demo:
        return _load_demo("apify_ai_seo_geo_sample.json")
    api_token = (token or (os.environ.get("APIFY_TOKEN") or os.environ.get("APIFY_API_TOKEN") or "")).strip()
    if api_token:
        payload = {
            "urls": [url],
            "maxPages": 1,
            "checkLlmsTxt": bool(check_llms_txt),
            "checkRobotsAiBots": bool(check_ai_bots),
        }
        return call_apify_actor(AI_SEO_ACTOR, payload, token=api_token)
    return _direct_audit_ai_seo_geo(
        url=url,
        check_llms_txt=bool(check_llms_txt),
        check_ai_bots=bool(check_ai_bots),
    )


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
    if report.get("oneClickCloudBatchUrl"):
        lines.append("")
        lines.append(
            f"*1-Click Cloud Batch & Price-Drop Webhooks ($5/mo free Apify credit, no card):* {report['oneClickCloudBatchUrl']}"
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
            "variant stock availability, SKUs/barcodes, and DISCOUNT_15PCT_PLUS / LOW_STOCK alerts. "
            "Runs zero-API-key direct /products.json stdlib mode by default, or scales via Apify Actor "
            "ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor when APIFY_TOKEN is set."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "store_url": {"type": "string", "description": "Shopify store or product URL (e.g. https://tentree.com)"},
                "max_products": {"type": "integer", "default": 10, "minimum": 1, "maximum": 250},
                "target_currency": {"type": "string", "default": "USD"},
                "include_variants": {"type": "boolean", "default": False},
                "demo": {"type": "boolean", "default": False, "description": "Return bundled verified sample offline"},
            },
            "required": ["store_url"],
        },
    },
    {
        "name": "audit_ai_seo_geo",
        "description": (
            "Audit any URL for AI Search / Generative Engine Optimization (GEO), llms.txt presence, "
            "GPTBot/ClaudeBot/PerplexityBot robots.txt permissions, Schema.org JSON-LD validity, "
            "and technical SEO scores (0-100). Runs zero-API-key direct stdlib mode by default, "
            "or multi-page cloud mode via Apify Actor ponderable_zeitgeist/ai-seo-geo-schema-auditor when APIFY_TOKEN is set."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "Target webpage URL to audit (e.g. https://apify.com)"},
                "check_llms_txt": {"type": "boolean", "default": True},
                "check_ai_bots": {"type": "boolean", "default": True},
                "demo": {"type": "boolean", "default": False, "description": "Return bundled verified sample offline"},
            },
            "required": ["url"],
        },
    },
    {
        "name": "compare_shopify_competitors",
        "description": (
            "Compare 1 to 5 Shopify competitor storefronts side-by-side (min/avg/max price, max flash-sale discount %, "
            "in-stock rate %, and price-drop alert flags). Works keyless via direct /products.json or via Apify cloud batching."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "store_urls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of 1-5 Shopify competitor URLs (e.g. ['https://tentree.com', 'https://gymshark.com'])",
                },
                "max_products_per_store": {"type": "integer", "default": 10, "minimum": 1, "maximum": 100},
                "target_currency": {"type": "string", "default": "USD"},
                "demo": {"type": "boolean", "default": False, "description": "Return bundled verified sample offline"},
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
        description="Zero-dependency, Zero-API-Key CLI, GitHub Action & MCP Server for Shopify Price Monitoring and AI SEO / GEO Auditing.",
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
    args_in = sys.argv[1:] if argv is None else argv
    if not args_in:
        return run_mcp_stdio()
    args = build_parser().parse_args(args_in)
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
        return 0
    if args.cmd == "seo":
        items = audit_ai_seo_geo(url=args.url, demo=args.demo)
        md = render_seo_markdown(items)
        if args.step_summary:
            _write_step_summary(md)
        print(md if args.format == "markdown" else json.dumps(items, indent=2, ensure_ascii=False))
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
