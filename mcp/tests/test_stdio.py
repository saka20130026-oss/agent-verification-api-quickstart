import sys
import unittest
from datetime import timedelta
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class StdioTest(unittest.IsolatedAsyncioTestCase):
    async def test_read_only_tools_over_stdio(self):
        params = StdioServerParameters(
            command=sys.executable,
            args=[str(Path(__file__).with_name("fixture_server.py"))],
        )
        async with stdio_client(params) as (receive, send):
            async with ClientSession(receive, send, read_timeout_seconds=timedelta(seconds=10)) as c:
                init = await c.initialize()
                self.assertEqual(init.serverInfo.name, "Agent Credit Bureau Benchmarks")
                tools = {tool.name: tool for tool in (await c.list_tools()).tools}
                self.assertEqual(set(tools), {
                    "list_controlled_benchmarks", "get_controlled_benchmark_score",
                })
                for tool in tools.values():
                    self.assertTrue(tool.annotations.readOnlyHint)
                    self.assertFalse(tool.annotations.destructiveHint)

                result = await c.call_tool("list_controlled_benchmarks", {})
                self.assertFalse(result.isError)
                self.assertEqual(result.structuredContent["agent_ids"], ["benchmark-order-01"])

                result = await c.call_tool("get_controlled_benchmark_score", {
                    "benchmark_id": "benchmark-order-01",
                })
                self.assertFalse(result.isError)
                self.assertEqual(result.structuredContent["score"], 91)
                self.assertEqual(result.structuredContent["verification_signature"], "fixture-only")

                for invalid in ["real-vendor", "benchmark-order-00", "benchmark-order-31",
                                "benchmark-order-01/../verify", "https://example.invalid/",
                                "benchmark-order-01\n"]:
                    with self.subTest(invalid=invalid):
                        failed = await c.call_tool("get_controlled_benchmark_score", {
                            "benchmark_id": invalid,
                        })
                        self.assertTrue(failed.isError)
                        self.assertIn("benchmark_id must be", failed.content[0].text)
