# One-Click Installation Guide for Cline & AI Coding Agents (`shopify-price-ai-seo-mcp`)

This MCP server has **zero third-party Python/Node dependencies** and works **immediately with zero API keys** (stdlib direct live mode for any public Shopify storefront `/products.json` and any website's `/llms.txt`, `/robots.txt`, and `application/ld+json` Schema.org). No `git clone` or build step is needed.

## Option 1: Zero-Clone `uvx` stdio MCP Server (Recommended — Zero API Key Needed)

Add `shopify-price-ai-seo` directly to Cline's `cline_mcp_settings.json` using the verified prebuilt GitHub Release wheel (starts in <1 second):

```json
{
  "mcpServers": {
    "shopify-price-ai-seo": {
      "command": "uvx",
      "args": [
        "--from",
        "https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp/releases/download/v0.3.2/shopify_price_ai_seo_mcp-0.3.2-py3-none-any.whl",
        "shopify-price-ai-seo-mcp",
        "mcp"
      ]
    }
  }
}
```

*(Optional Cloud Upgrade: If the user provides a free `APIFY_TOKEN` from https://console.apify.com/settings/integrations, add `"env": { "APIFY_TOKEN": "<USER_TOKEN>" }` to unlock cloud residential proxy rotation and multi-currency FX normalization; otherwise omit `env` completely.)*

## Option 2: Zero-Clone `npx` stdio MCP Server (Fallback if `uvx` is not installed)

Requires Node.js >= 18 and Python >= 3.10:

```json
{
  "mcpServers": {
    "shopify-price-ai-seo": {
      "command": "npx",
      "args": [
        "-y",
        "github:yy3350008-lgtm/shopify-price-ai-seo-mcp",
        "mcp"
      ]
    }
  }
}
```

## Verification Test Command

Verify the server responds cleanly over stdio JSON-RPC without any API key:

```bash
python -c "import json, subprocess; p=subprocess.Popen(['uvx','--from','https://github.com/yy3350008-lgtm/shopify-price-ai-seo-mcp/releases/download/v0.3.2/shopify_price_ai_seo_mcp-0.3.2-py3-none-any.whl','shopify-price-ai-seo-mcp','mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True); out,_=p.communicate(json.dumps({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'cline','version':'1.0'}}})+'\n'+json.dumps({'jsonrpc':'2.0','id':2,'method':'tools/list','params':{}})+'\n',timeout=20); print(out)"
```
