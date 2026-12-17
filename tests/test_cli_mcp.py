import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shopify_seo_mcp as mod  # noqa: E402


class TestCliAndMcp(unittest.TestCase):
    def test_shopify_demo_cli(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / "shopify_seo_mcp.py"), "shopify", "--demo"],
            capture_output=True, text=True, encoding="utf-8", check=True
        )
        data = json.loads(r.stdout)
        self.assertEqual(data[0]["platform"], "shopify")
        self.assertEqual(data[0]["storeDomain"], "tentree.com")
        self.assertIn("DISCOUNT_15PCT_PLUS", data[0]["alertFlags"])

    def test_seo_demo_cli(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / "shopify_seo_mcp.py"), "seo", "--demo"],
            capture_output=True, text=True, encoding="utf-8", check=True
        )
        data = json.loads(r.stdout)
        self.assertEqual(data[0]["domain"], "apify.com")
        self.assertGreaterEqual(data[0]["overallScore"], 90)
        self.assertTrue(data[0]["hasLlmsTxt"])

    def test_mcp_jsonrpc_handshake_and_calls(self):
        init_resp = mod.handle_mcp_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "shopify-price-ai-seo-mcp")

        tools_resp = mod.handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in tools_resp["result"]["tools"]]
        self.assertEqual(names, ["monitor_shopify_store", "audit_ai_seo_geo"])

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


if __name__ == "__main__":
    unittest.main()
