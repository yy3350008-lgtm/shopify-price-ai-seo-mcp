# Shopify Price/Stock Monitor & AI SEO / GEO Auditor — CLI + MCP Server

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)

A **zero-dependency** Python CLI and stdio **Model Context Protocol (MCP)** server connecting AI coding agents (**Claude Desktop, Cursor, Windsurf, Cline, VS Code Copilot**) and CI pipelines to two cloud-hosted data engines:

1. **[E-Commerce & Shopify Competitor Price/Stock Monitor](https://apify.com/ponderable_ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor)** (`ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor`) — Tracks live Shopify prices, compare-at markdowns, variant stock counts, SKUs/barcodes, and `DISCOUNT_15PCT_PLUS` / `LOW_STOCK` alert flags.
2. **[AI SEO, GEO & Schema.org Technical Website Auditor](https://apify.com/ponderable_ponderable_zeitgeist/ai-seo-geo-schema-auditor)** (`ponderable_zeitgeist/ai-seo-geo-schema-auditor`) — Audits any website for **Generative Engine Optimization (GEO)** (`0–100`), `llms.txt` / `llms-full.txt` presence, `GPTBot` / `ClaudeBot` / `PerplexityBot` / `OAI-SearchBot` crawler permissions, Schema.org JSON-LD validity, and actionable fixes.

> **Free Tier Friendly:** Apify's free starter plan includes **$5/month in platform credits** (no credit card required), which covers **~1,500+ live Shopify or AI SEO audits per month** (~$0.0001 per run).

## 10-Second Offline Demo (No API Key Required)

```bash
git clone https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp.git
cd shopify-price-ai-seo-mcp

# Preview real Shopify competitor price & stock telemetry (tentree.com snapshot)
python shopify_seo_mcp.py shopify --demo

# Preview real AI SEO + GEO + llms.txt + Schema.org audit report
python shopify_seo_mcp.py seo --demo
```

## Run Live Against Any Store or Domain

1. Copy your free API token from [Apify Console -> Integrations](https://console.apify.com/settings/integrations) (or try directly in your browser on the [Shopify Price Monitor Actor page](https://apify.com/ponderable_ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor) and [AI SEO & GEO Auditor Actor page](https://apify.com/ponderable_ponderable_zeitgeist/ai-seo-geo-schema-auditor)).
2. Run from terminal:

```bash
export APIFY_TOKEN="apify_api_your_token_here"

# Monitor top 15 products on any Shopify store with currency normalization
python shopify_seo_mcp.py shopify https://tentree.com --max-products 15 --currency USD

# Audit your landing page or docs site for ChatGPT / Claude / Perplexity discoverability
python shopify_seo_mcp.py seo https://yourdomain.com
```

## Connect as an MCP Server (Claude Desktop / Cursor / Windsurf)

Add to `claude_desktop_config.json` or `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "shopify-ai-seo": {
      "command": "python",
      "args": ["/absolute/path/to/shopify-price-ai-seo-mcp/shopify_seo_mcp.py", "mcp"],
      "env": {
        "APIFY_TOKEN": "apify_api_your_token_here"
      }
    }
  }
}
```

### Exposed MCP Tools

| Tool Name | Input Parameters | Key Returned Fields |
|---|---|---|
| `monitor_shopify_store` | `store_url`, `max_products` (1-250), `target_currency`, `include_variants`, `demo` | `price`, `compareAtPrice`, `discountPct`, `inStock`, `availableVariants`, `sku`, `barcode`, `alertFlags` |
| `audit_ai_seo_geo` | `url`, `check_llms_txt`, `check_ai_bots`, `demo` | `grade`, `overallScore`, `geoScore`, `seoScore`, `hasLlmsTxt`, `aiCrawlerAccess`, `schemaTypes`, `issues` |

## Real Cloud Output Samples

### 1. Shopify Competitor Price & Stock Snapshot (`examples/tentree_shopify_sample.json`)

```json
{
  "platform": "shopify",
  "storeDomain": "tentree.com",
  "productTitle": "Nimbus Insulated Rain Jacket",
  "sku": "TCW5970-0164-XS",
  "currency": "USD",
  "price": 222.4,
  "compareAtPrice": 278,
  "discountPct": 20,
  "inStock": true,
  "totalVariants": 5,
  "availableVariants": 5,
  "alertFlags": ["DISCOUNT_15PCT_PLUS"],
  "productUrl": "https://tentree.com/products/nimbus-insulated-rain-jacket-meteorite-black"
}
```

### 2. AI SEO, GEO & `llms.txt` Audit (`examples/apify_ai_seo_geo_sample.json`)

```json
{
  "url": "https://apify.com",
  "grade": "A+",
  "overallScore": 97,
  "geoScore": 94,
  "seoScore": 100,
  "hasLlmsTxt": true,
  "allowedAiBotsCount": 10,
  "schemaTypes": ["Organization", "SoftwareApplication", "WebSite"],
  "issues": [
    {
      "severity": "opportunity",
      "category": "GEO",
      "code": "NO_QA_HEADINGS_OR_FAQ",
      "fix": "Add an FAQ section with natural-language question headings matching conversational AI prompts."
    }
  ]
}
```

## Scheduled GitHub Actions Competitor & GEO Monitoring

Fork this repository, add `APIFY_TOKEN` under **Settings -> Secrets and variables -> Actions**, and run `examples/github-actions-daily-monitor.yml (copy to .github/workflows/daily-monitor.yml)` on demand or via daily cron to archive competitor markdown snapshots and GEO score regressions automatically.

## License

MIT
