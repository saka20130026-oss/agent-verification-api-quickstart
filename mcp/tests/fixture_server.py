"""Start the actual FastMCP server with a fake upstream urllib transport."""

import io
import json

from acb_benchmark_mcp import server as app


class FakeOpener:
    def open(self, request, *, timeout):
        assert timeout == app.TIMEOUT_SECONDS
        assert request.get_method() == "GET"
        if request.full_url == app.ORIGIN + "/v1/benchmarks":
            result = {"agent_ids": ["benchmark-order-01"], "synthetic_inputs": True}
        elif request.full_url == app.ORIGIN + "/v1/agents/benchmark-order-01/score":
            result = {
                "score": 91,
                "history": [],
                "verification_signature": "fixture-only",
            }
        else:
            raise AssertionError("Unexpected upstream request")
        return io.BytesIO(json.dumps({"source": "controlled_benchmark", "synthetic_inputs": True, **result}).encode())


app.build_opener = lambda *args: FakeOpener()
app.main()
