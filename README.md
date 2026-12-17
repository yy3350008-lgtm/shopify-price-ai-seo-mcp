# Shopify Competitor Price/Stock Monitor & AI SEO / GEO Auditor — MCP Server, CLI & GitHub Action

<!-- mcp-name: io.github.yy3350008-lgtm/shopify-price-ai-seo-mcp -->

[![Glama MCP](https://img.shields.io/badge/Glama-Live_MCP_Server-00c896)](https://glama.ai/mcp/servers/yy3350008-lgtm/shopify-price-ai-seo-mcp)
[![Install in Cursor](https://img.shields.io/badge/Cursor-1--Click_Install_MCP-000000?logo=cursor)](https://cursor.com/en/install-mcp?name=shopify-ai-seo&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL3l5MzM1MDAwOC1sZ3RtL3Nob3BpZnktcHJpY2UtYWktc2VvLW1jcCIsInNob3BpZnktc2VvLW1jcCIsIm1jcCJdLCJlbnYiOnsiQVBJRllfVE9LRU4iOiJZT1VSX0ZSRUVfQVBJRllfVE9LRU4ifX0%3D)
[![Install in VS Code](https://img.shields.io/badge/VS_Code-1--Click_Install_MCP-007ACC?logo=visualstudiocode)](https://insiders.vscode.dev/redirect/mcp/install?name=shopify-ai-seo&config=%7B%22command%22%3A%22uvx%22%2C%22args%22%3A%5B%22--from%22%2C%22git%2Bhttps%3A//github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp%22%2C%22shopify-seo-mcp%22%2C%22mcp%22%5D%2C%22env%22%3A%7B%22APIFY_TOKEN%22%3A%22YOUR_FREE_APIFY_TOKEN%22%7D%7D)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A **zero-dependency** Python **Model Context Protocol (MCP)** server, CLI, and **GitHub Action** connecting AI coding agents (**Claude Desktop, Cursor, Windsurf, Cline, VS Code Copilot**) and CI/CD pipelines to two cloud data engines:

1. **[Shopify & E-Commerce Competitor Price/Stock Monitor](https://apify.com/ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor)** (`ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor`) — Real-time Shopify prices, compare-at markdowns, variant inventory, SKUs/barcodes, multi-store benchmarking, and `DISCOUNT_15PCT_PLUS` / `LOW_STOCK` alerts.
2. **[AI Search (GEO), `llms.txt` & Schema.org Website Auditor](https://apify.com/ponderable_zeitgeist/ai-seo-geo-schema-auditor)** (`ponderable_zeitgeist/ai-seo-geo-schema-auditor`) — Audits any domain for **Generative Engine Optimization (GEO)** (`0–100`), `llms.txt` / `llms-full.txt`, `GPTBot` / `ClaudeBot` / `PerplexityBot` / `OAI-SearchBot` crawler rules, and Schema.org JSON-LD structured data.

---

## Why Teams Switch to This Workflow

| Workflow / Stack | Monthly Cost | Anti-Bot & Currency Normalization | AI Search (`llms.txt` + `GPTBot` + JSON-LD) | Works Inside Claude / Cursor / GitHub CI |
|---|---:|---|---|---|
| **Prisync ($99) + Ahrefs ($129)** | **$228/mo** | Yes (closed dashboard) | Partial (no `llms.txt` CI gate) | No native stdio MCP or free PR gate |
| **DIY Local Playwright Scripts** | $0 + proxy maintenance | Breaks on residential blocks & multi-currency | Manual regex maintenance | Not packaged for MCP or Actions |
| **`shopify-price-ai-seo-mcp` + Apify Free Tier** | **$0/mo** (~1,500+ runs included in $5 free credit, no card) | Cloud proxies + auto FX normalization | Full GEO (`0–100`), `llms.txt`, 8 AI bots & JSON-LD | **1-Click `uvx` MCP + `.mcpb` + GitHub Action** |

---

## Zero-Clone Quickstart (10 Seconds)

### Option A — Run Instantly in Your Browser (Zero Install, Zero CLI)
- **Try Shopify Competitor Price Monitor in Browser:** [https://apify.com/ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor](https://apify.com/ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor)
- **Try AI SEO, GEO & `llms.txt` Auditor in Browser:** [https://apify.com/ponderable_zeitgeist/ai-seo-geo-schema-auditor](https://apify.com/ponderable_zeitgeist/ai-seo-geo-schema-auditor)

### Option B — 1-Line `uvx` CLI (No `git clone` Needed)
```bash
# Instant offline demo (no API token needed)
uvx --from git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp shopify-seo-mcp shopify --demo --format markdown
uvx --from git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp shopify-seo-mcp seo --demo --format markdown

# Run live against any Shopify store or website ($5/mo free Apify starter credit = ~1,500+ runs)
export APIFY_TOKEN="apify_api_your_free_token"
uvx --from git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp shopify-seo-mcp shopify https://tentree.com --max-products 15 --currency USD --format markdown
uvx --from git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp shopify-seo-mcp seo https://yourdomain.com --fail-under-geo-score 80 --format markdown
```

---

## Connect to Claude Desktop, Cursor, Windsurf & VS Code

Grab a free API token (no credit card required) at **[Apify Console → Integrations](https://console.apify.com/settings/integrations)**:

### Zero-Clone `uvx` MCP Config (Recommended)
Add to `claude_desktop_config.json`, `.cursor/mcp.json`, or `.vscode/mcp.json`:

```json
{
  "mcpServers": {
    "shopify-ai-seo": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp",
        "shopify-seo-mcp",
        "mcp"
      ],
      "env": {
        "APIFY_TOKEN": "apify_api_your_token_here"
      }
    }
  }
}
```

- **1-Click Claude Desktop Bundle (`.mcpb`)**: Download `shopify-price-ai-seo-mcp.mcpb` from [Releases](https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp/releases/latest) and double-click to install in Claude Desktop.
- **Hosted Cloud Container**: Deploy directly on **[Glama MCP Directory](https://glama.ai/mcp/servers/yy3350008-lgtm/shopify-price-ai-seo-mcp)**.

### Copy-Paste Prompts for Your AI Agent
1. **Competitor Flash-Sale Benchmark:** *"Use `compare_shopify_competitors` on `https://tentree.com` and `https://allbirds.com` in USD, and flag any SKUs with `DISCOUNT_15PCT_PLUS` or `LOW_STOCK`."*
2. **Pre-Launch ChatGPT / Perplexity Visibility Check:** *"Run `audit_ai_seo_geo` on `https://our-saas.com` and generate the exact `llms.txt`, `robots.txt`, and JSON-LD fixes needed to reach an A+ GEO grade."*
3. **Catalog Margin Audit:** *"Monitor the top 50 products on `https://competitor-shop.com` with `include_variants=true` and build a markdown pricing table."*

---

## GitHub Action: Automated AI SEO Gate & Daily Price Guard

Drop into `.github/workflows/ai-seo-gate.yml` to prevent deploys from accidentally blocking `GPTBot`/`ClaudeBot`, breaking `llms.txt`, or dropping Schema.org JSON-LD — and render a clean Markdown summary table on every workflow run:

```yaml
name: AI SEO & Competitor Price Guard
on:
  pull_request:
  schedule:
    - cron: "0 8 * * *"

jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - name: Fail CI if GEO score drops below 80
        uses: yy3350008-lgtm/shopify-price-ai-seo-mcp@v0.2.0
        with:
          mode: seo
          target-url: https://yourdomain.com
          fail-under-geo-score: "80"
          apify-token: ${{ secrets.APIFY_TOKEN }}

      - name: Daily Competitor Price Telemetry
        uses: yy3350008-lgtm/shopify-price-ai-seo-mcp@v0.2.0
        with:
          mode: shopify
          target-url: https://tentree.com
          max-products: "20"
          currency: USD
          apify-token: ${{ secrets.APIFY_TOKEN }}
```

---

## Exposed MCP Tools

| Tool Name | Input Parameters | Key Returned Fields |
|---|---|---|
| `monitor_shopify_store` | `store_url`, `max_products` (1–250), `target_currency`, `include_variants`, `demo` | `price`, `compareAtPrice`, `discountPct`, `inStock`, `availableVariants`, `sku`, `barcode`, `alertFlags` |
| `compare_shopify_competitors` | `store_urls` (1–5 stores), `max_products_per_store`, `target_currency`, `demo` | `storesCompared`, `storeSummaries` (`avgPrice`, `minPrice`, `maxDiscountPct`, `inStockRatePct`, `alertFlags`), `items` |
| `audit_ai_seo_geo` | `url`, `check_llms_txt`, `check_ai_bots`, `demo` | `grade`, `overallScore`, `geoScore`, `seoScore`, `hasLlmsTxt`, `aiBotsAllowed`, `schemaTypes`, `recommendations` |

## License

MIT — [LICENSE](LICENSE)
