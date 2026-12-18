import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shopify_seo_mcp as mod  # noqa: E402


class TestCliAndMcp(unittest.TestCase):
    def test_zero_arg_defaults_to_mcp_stdio(self):
        req = json.dumps({"jsonrpc": "2.0", "id": 99, "method": "initialize"}) + "\n"
        r = subprocess.run([sys.executable, str(ROOT / "shopify_seo_mcp.py")], input=req, capture_output=True, text=True, encoding="utf-8", check=True)
        self.assertEqual(json.loads(r.stdout.strip())["result"]["serverInfo"]["version"], "0.3.2")

    def test_store_urls_have_no_double_prefix(self):
        self.assertEqual(mod.SHOPIFY_STORE_URL, "https://apify.com/ponderable_zeitgeist/ecommerce-shopify-price-stock-monitor")
        self.assertEqual(mod.AI_SEO_STORE_URL, "https://apify.com/ponderable_zeitgeist/ai-seo-geo-schema-auditor")

    def test_embedded_demo_fallback_when_installed_as_wheel(self):
        with patch.object(mod, "ROOT", Path("Z:/nonexistent_wheel_site_packages")):
            shop = mod._load_demo("tentree_shopify_sample.json")
            seo = mod._load_demo("apify_ai_seo_geo_sample.json")
            self.assertEqual(shop[0]["productTitle"], "Nimbus Insulated Rain Jacket")
            self.assertEqual(seo[0]["grade"], "A+")

    def test_direct_shopify_products_parser_and_alerts(self):
        fake_products = [
            {
                "id": 999111,
                "title": "Merino Trail Hoodie",
                "handle": "merino-trail-hoodie",
                "vendor": "AlpineLab",
                "product_type": "Outerwear",
                "tags": "merino, sale",
                "images": [{"src": "https://cdn.shopify.com/hoodie.jpg"}],
                "variants": [
                    {"id": 101, "title": "S", "sku": "MTH-S", "barcode": "12345", "price": "140.00", "compare_at_price": "200.00", "available": True},
                    {"id": 102, "title": "M", "sku": "MTH-M", "barcode": "12346", "price": "140.00", "compare_at_price": "200.00", "available": False},
                    {"id": 103, "title": "L", "sku": "MTH-L", "barcode": "12347", "price": "150.00", "compare_at_price": "200.00", "available": False},
                ],
            }
        ]
        rows = mod.parse_shopify_products_payload(fake_products, "https://alpinelab.example", "alpinelab.example", "USD", include_variants=False)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["price"], 140.0)
        self.assertEqual(rows[0]["compareAtPrice"], 200.0)
        self.assertEqual(rows[0]["discountPct"], 30.0)
        self.assertIn("DISCOUNT_30PCT_PLUS", rows[0]["alertFlags"])
        self.assertIn("LOW_STOCK", rows[0]["alertFlags"])
        self.assertEqual(rows[0]["availableVariants"], 1)
        self.assertEqual(rows[0]["totalVariants"], 3)

    def test_direct_robots_jsonld_and_geo_evaluator(self):
        robots = """
        User-agent: *
        Allow: /
        Sitemap: https://example.com/sitemap.xml

        User-agent: GPTBot
        Disallow: /

        User-agent: ClaudeBot
        Allow: /
        """
        access, blocked, has_sm = mod.parse_robots_ai_bots(robots)
        self.assertTrue(has_sm)
        self.assertEqual(access["GPTBot"], "blocked_explicit")
        self.assertEqual(access["ClaudeBot"], "allowed_explicit")
        self.assertEqual(access["PerplexityBot"], "allowed_wildcard")
        self.assertEqual(blocked, ["GPTBot"])

        sample_html = """<!doctype html>
        <html><head>
          <title>Acme AI Cloud — Instant Vector & Agent Platform</title>
          <meta name="description" content="Acme AI Cloud provides production vector search, MCP tooling, and low-latency RAG pipelines for developer teams.">
          <link rel="canonical" href="https://example.com/">
          <meta property="og:title" content="Acme AI Cloud">
          <script type="application/ld+json">
            {"@context":"https://schema.org","@graph":[{"@type":"Organization","name":"Acme"},{"@type":"FAQPage"}]}
          </script>
        </head><body>
          <h1>Instant Vector & Agent Platform</h1>
          <h2>How does Acme AI Cloud work?</h2>
        </body></html>"""
        rep = mod.evaluate_ai_seo_geo_signals(
            requested_url="https://example.com",
            final_url="https://example.com/",
            domain="example.com",
            status_code=200,
            redirect_count=0,
            response_time_ms=85,
            html_text=sample_html,
            has_robots_txt=True,
            robots_txt=robots,
            has_llms_txt=True,
            has_llms_full_txt=False,
            has_sitemap_xml=True,
            check_ai_bots=True,
        )
        self.assertEqual(rep["seoScore"], 100)
        self.assertGreaterEqual(rep["geoScore"], 90)
        self.assertIn("Organization", rep["schemaTypes"])
        self.assertIn("FAQPage", rep["schemaTypes"])

    def test_auto_switch_direct_vs_apify_token(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("APIFY_TOKEN", None)
            with patch.object(mod, "_direct_shopify_monitor", return_value=[{"storeDomain": "direct.shop", "price": 19.0, "inStock": True}]) as m_dir:
                res = mod.monitor_shopify_store("https://direct.shop", demo=False)
                m_dir.assert_called_once()
                self.assertEqual(res[0]["storeDomain"], "direct.shop")
        with patch.object(mod, "call_apify_actor", return_value=[{"storeDomain": "cloud.shop", "price": 29.0, "inStock": True}]) as m_cloud:
            res_c = mod.monitor_shopify_store("https://cloud.shop", demo=False, token="apify_api_dummy")
            m_cloud.assert_called_once()
            self.assertEqual(res_c[0]["storeDomain"], "cloud.shop")

    def test_shopify_and_compare_demo_cli(self):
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
        self.assertIn("| tentree.com | Nimbus Insulated Rain Jacket |", r_md.stdout)

        r_cmp = subprocess.run(
            [sys.executable, str(ROOT / "shopify_seo_mcp.py"), "compare", "--demo", "--format", "markdown"],
            capture_output=True, text=True, encoding="utf-8", check=True
        )
        self.assertIn("| tentree.com | 1 | 222.4 USD |", r_cmp.stdout)
        self.assertIn("https://console.apify.com/actors/ponderable_zeitgeist~ecommerce-shopify-price-stock-monitor/input", r_cmp.stdout)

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
        self.assertEqual(init_resp["result"]["serverInfo"]["version"], "0.3.2")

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
