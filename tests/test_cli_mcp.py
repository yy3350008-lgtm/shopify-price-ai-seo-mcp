import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shopify_seo_mcp as mod  # noqa: E402


class TestCliAndMcp(unittest.TestCase):
    def test_store_urls_have_no_double_prefix(self):
        self.assertEqual(mod.SHOPIFY_STORE_URL, "https://apify.com/ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor")
        self.assertEqual(mod.AI_SEO_STORE_URL, "https://apify.com/ponderable_zeitgeist/ai-seo-geo-schema-auditor")

    def test_shopify_demo_cli_json_and_markdown(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / "shopify_seo_mcp.py"), "shopify", "--demo"],
            capture_output=True, text=True, encoding="utf-8", check=True
        )
        data = json.loads(r.stdout)
        self.assertEqual(data[0]["platform"], "shopify")
        self.assertEqual(data[0]["storeDomain"], "tentree.com")
        self.assertIn("DISCOUNT_15PCT_PLUS", data[0]["alertFlags"])

        r_md = subprocess.run(
            [sys.executable, str(ROOT / "shopify_seo_mcp.py"), "shopify", "--demo", "--format", "markdown"],
            capture_output=True, text=True, encoding="utf-8", check=True
        )
        self.assertIn("| tentree.com |", r_md.stdout)

    def test_seo_demo_cli_and_ci_gate(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / "shopify_seo_mcp.py"), "seo", "--demo", "--fail-under-geo-score", "85"],
            capture_output=True, text=True, encoding="utf-8", check=True
        )
        data = json.loads(r.stdout)
        self.assertEqual(data[0]["domain"], "apify.com")
        self.assertGreaterEqual(data[0]["overallScore"], 90)
        self.assertTrue(data[0]["hasLlmsTxt"])

    def test_mcp_jsonrpc_handshake_and_all_3_tools(self):
        init_resp = mod.handle_mcp_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "shopify-price-ai-seo-mcp")
        self.assertEqual(init_resp["result"]["serverInfo"]["version"], "0.2.0")

        tools_resp = mod.handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in tools_resp["result"]["tools"]]
        self.assertEqual(names, ["monitor_shopify_store", "audit_ai_seo_geo", "compare_shopify_competitors"])

        call1 = mod.handle_mcp_request({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "monitor_shopify_store", "arguments": {"store_url": "https://tentree.com", "demo": True}},
        })
        self.assertFalse(call1["result"]["isError"])
        parsed1 = json.loads(call1["result"]["content"][0]["text"])
        self.assertEqual(parsed1[0]["sku"], "TCW5970-0164-XS")

        call2 = mod.handle_mcp_request({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "audit_ai_seo_geo", "arguments": {"url": "https://apify.com", "demo": True}},
        })
        self.assertFalse(call2["result"]["isError"])
        parsed2 = json.loads(call2["result"]["content"][0]["text"])
        self.assertEqual(parsed2[0]["grade"], "A+")

        call3 = mod.handle_mcp_request({
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "compare_shopify_competitors", "arguments": {"store_urls": ["https://tentree.com"], "demo": True}},
        })
        self.assertFalse(call3["result"]["isError"])
        parsed3 = json.loads(call3["result"]["content"][0]["text"])
        self.assertEqual(parsed3["storesCompared"], 1)


if __name__ == "__main__":
    unittest.main()
