# Shopify Competitor Price/Stock Monitor & AI SEO / GEO Auditor — MCP Server, CLI & GitHub Action

<!-- mcp-name: io.github.yy3350008-lgtm/shopify-price-ai-seo-mcp -->

[![Official MCP Registry v0.3.2](https://img.shields.io/badge/MCP_Registry-Official_v0.3.2-6e56cf?logo=anthropic)](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.yy3350008-lgtm%2Fshopify-price-ai-seo-mcp/versions/latest)
[![Glama MCP Server](https://img.shields.io/badge/Glama-Live_MCP_Server-00c896)](https://glama.ai/mcp/servers/yy3350008-lgtm/shopify-price-ai-seo-mcp)
[![Install in VS Code](https://img.shields.io/badge/VS_Code-1--Click_Install_MCP-007ACC?logo=visualstudiocode)](https://vscode.dev/redirect/mcp/install?name=shopify-ai-seo&config=%7B%22name%22%3A%22shopify-ai-seo%22%2C%22command%22%3A%22uvx%22%2C%22args%22%3A%5B%22--from%22%2C%22https%3A//github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp/releases/latest/download/shopify_price_ai_seo_mcp-0.3.2-py3-none-any.whl%22%2C%22shopify-price-ai-seo-mcp%22%5D%2C%22env%22%3A%7B%22APIFY_TOKEN%22%3A%22%22%7D%7D)
[![Install in VS Code Insiders](https://img.shields.io/badge/VS_Code_Insiders-Install_MCP-24bfa5?logo=visualstudiocode)](https://insiders.vscode.dev/redirect/mcp/install?name=shopify-ai-seo&config=%7B%22name%22%3A%22shopify-ai-seo%22%2C%22command%22%3A%22uvx%22%2C%22args%22%3A%5B%22--from%22%2C%22https%3A//github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp/releases/latest/download/shopify_price_ai_seo_mcp-0.3.2-py3-none-any.whl%22%2C%22shopify-price-ai-seo-mcp%22%5D%2C%22env%22%3A%7B%22APIFY_TOKEN%22%3A%22%22%7D%7D)
[![Install in Cursor](https://img.shields.io/badge/Cursor-1--Click_Install_MCP-000000?logo=cursor)](https://cursor.com/en/install-mcp?name=shopify-ai-seo&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJodHRwczovL2dpdGh1Yi5jb20veXkzMzUwMDA4LWxndG0vc2hvcGlmeS1wcmljZS1haS1zZW8tbWNwL3JlbGVhc2VzL2xhdGVzdC9kb3dubG9hZC9zaG9waWZ5X3ByaWNlX2FpX3Nlb19tY3AtMC4zLjItcHkzLW5vbmUtYW55LndobCIsInNob3BpZnktcHJpY2UtYWktc2VvLW1jcCJdLCJlbnYiOnsiQVBJRllfVE9LRU4iOiIifX0%3D)
[![Release v0.3.2](https://img.shields.io/badge/Release-v0.3.2_(.whl_%2B_.mcpb)-blue)](https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**[English](README.md) · [简体中文 Showcase](README_ZH.md) · [Companion SEC EDGAR & arXiv RAG MCP](https://github.com/yy3350008-lgtm/sec-edgar-arxiv-rag-mcp)**

![Terminal Demo](assets/terminal-demo.svg)

## 1-Command Zero-Clone & Zero-API-Key Live Run (`v0.3.2`)

**New in `v0.3.2` — Zero-API-Key Direct Stdlib Mode:** Run **live** against any public Shopify storefront (`/products.json`) and **live** against any website (`/robots.txt`, `/llms.txt`, HTML `application/ld+json` Schema.org) immediately with **zero API keys** and **zero third-party dependencies**. When `APIFY_TOKEN` is set, it automatically upgrades to high-concurrency Apify Cloud Actors with residential proxy rotation and multi-currency FX normalization.

Run immediately via **`uvx`**, **`npx`**, **`pip`**, **1-Click `.mcpb`**, or **in your browser** — zero third-party Python/Node dependencies required:

```bash
# 1) Zero-Clone & Zero-API-Key LIVE Run (no token, no git clone, <1s via prebuilt wheel or git)
uvx https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp/releases/latest/download/shopify_price_ai_seo_mcp-0.3.2-py3-none-any.whl shopify https://tentree.com --max-products 5 --format markdown
uvx https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp/releases/latest/download/shopify_price_ai_seo_mcp-0.3.2-py3-none-any.whl seo https://apify.com --format markdown
uvx git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp compare https://tentree.com https://deathwishcoffee.com --max-products 5 --format markdown

# 2) npx — For Node.js / TypeScript environments (uses system Python 3.10+)
npx -y github:yy3350008-lgtm/shopify-price-ai-seo-mcp shopify --demo --format markdown

# 3) pip — Global / virtualenv CLI install directly from GitHub Release wheel or git
pip install https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp/releases/latest/download/shopify_price_ai_seo_mcp-0.3.2-py3-none-any.whl
# (or: pip install git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp)
shopify-price-ai-seo-mcp shopify --demo --format markdown
```

- **Zero-Install Browser Playground ($5/mo free Apify starter credit = ~6,250 Shopify SKU variants or ~1,000 AI SEO/GEO page audits/mo free, no card needed):**
  - **[Run Shopify Competitor Price & Stock Monitor in Browser](https://apify.com/ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor)** (`ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor`)
  - **[Run AI Search (GEO), `llms.txt` & Schema.org Auditor in Browser](https://apify.com/ponderable_zeitgeist/ai-seo-geo-schema-auditor)** (`ponderable_zeitgeist/ai-seo-geo-schema-auditor`)
- **1-Click Claude Desktop Extension (`.mcpb`):** Download [`shopify-price-ai-seo-mcp.mcpb`](https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp/releases/latest/download/shopify-price-ai-seo-mcp.mcpb) and double-click to install.

---

## Connect to Claude Desktop, Cursor, Windsurf & VS Code

Works **out of the box with zero `env` variables** (direct stdlib mode). Optionally add a free `APIFY_TOKEN` from **[Apify Console → Integrations](https://console.apify.com/settings/integrations)** ($5/mo free starter credit, no card needed) to enable cloud proxy batching & multi-currency FX normalization:

### Option A — `uvx` Zero-Clone MCP Config (Recommended)
```json
{
  "mcpServers": {
    "shopify-ai-seo": {
      "command": "uvx",
      "args": [
        "git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp",
        "mcp"
      ],
      "env": {
        "APIFY_TOKEN": "apify_api_your_token_here"
      }
    }
  }
}
```

### Option B — `npx` Zero-Clone MCP Config
```json
{
  "mcpServers": {
    "shopify-ai-seo": {
      "command": "npx",
      "args": [
        "-y",
        "github:yy3350008-lgtm/shopify-price-ai-seo-mcp",
        "mcp"
      ],
      "env": {
        "APIFY_TOKEN": "apify_api_your_token_here"
      }
    }
  }
}
```

### Live CLI Examples (With Free `APIFY_TOKEN`)
```bash
export APIFY_TOKEN="apify_api_your_free_token"
uvx git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp shopify https://tentree.com --max-products 15 --currency USD --format markdown
uvx git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp compare https://tentree.com https://allbirds.com --currency USD --format markdown
uvx git+https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp seo https://yourdomain.com --fail-under-geo-score 80 --format markdown
```

---

## Why Teams Switch to This Workflow

| Workflow / Stack | Monthly Cost | Anti-Bot & Currency Normalization | AI Search (`llms.txt` + `GPTBot` + JSON-LD) | Works Inside Claude / Cursor / GitHub CI |
|---|---:|---|---|---|
| **Prisync ($99) + Ahrefs ($129)** | **$228/mo** | Yes (closed dashboard) | Partial (no `llms.txt` CI gate) | No native stdio MCP or free PR gate |
| **DIY Local Playwright Scripts** | $0 + proxy maintenance | Breaks on residential blocks & multi-currency | Manual regex maintenance | Not packaged for MCP or Actions |
| **`shopify-price-ai-seo-mcp` + Apify Free Tier** | **$0/mo** (~1,500+ runs included in $5 free credit, no card) | Cloud proxies + auto FX normalization | Full GEO (`0–100`), `llms.txt`, 10 AI bots & JSON-LD | **1-Line `uvx` / `npx` MCP + `.whl` + `.mcpb` + GitHub Action** |

---

## Copy-Paste Prompts for Your AI Agent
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
        uses: yy3350008-lgtm/shopify-price-ai-seo-mcp@v0.3.2
        with:
          mode: seo
          target-url: https://yourdomain.com
          fail-under-geo-score: "80"
          apify-token: ${{ secrets.APIFY_TOKEN }}

      - name: Daily Competitor Price Telemetry
        uses: yy3350008-lgtm/shopify-price-ai-seo-mcp@v0.3.2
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
| `audit_ai_seo_geo` | `url`, `check_llms_txt`, `check_ai_bots`, `demo` | `grade`, `overallScore`, `geoScore`, `seoScore`, `hasLlmsTxt`, `aiCrawlerAccess`, `schemaTypes`, `issues` |

---

## Self-Hosted Commercial Source Suite & Ready-to-Import n8n Workflows

Prefer **air-gapped self-hosting** (zero recurring cloud API usage fees) or **ready-to-import `.n8n.json` automation workflows**?

- **[10-in-1 Zero-Browser AI RAG & B2B Python + FastAPI + MCP Source Suite ($19)](https://6982433085133.gumroad.com/l/ai-rag-b2b-python-mcp-suite)** — Complete standalone commercial Python source for all 10 extraction engines (SEC EDGAR XBRL, Shopify SKU, AI Search/GEO, arXiv/PubMed, B2B Contacts, OpenAPI RAG, YouTube, GitHub, HN Buying Intent), unified FastAPI OpenAPI 3.0 Gateway, stdio MCP Server, and runnable Google Colab notebook.
- **[3x Commercial n8n AI, SEC EDGAR XBRL & Shopify Automation Workflows Pack ($9)](https://6982433085133.gumroad.com/l/n8n-ai-sec-shopify-workflows)** — Production `.n8n.json` templates: 20-Node SEC EDGAR XBRL Financial Risk Alert -> Slack/Sheets, Competitor Shopify Multi-Variant Price-Drop & Restock Monitor -> Slack/Gmail, and Inbound Domain B2B Contact + GEO Score Sales Router.

## License

MIT — [LICENSE](LICENSE)
