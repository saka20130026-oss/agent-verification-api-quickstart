"""Read-only stdio MCP adapter for controlled, synthetic benchmark evidence."""

import json
import re
from typing import Any
from urllib.request import HTTPRedirectHandler, build_opener, Request

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

ORIGIN = "https://agent-credit-bureau-v3.onrender.com"
BENCHMARK_ID = re.compile(r"benchmark-order-(?:0[1-9]|[12][0-9]|30)\Z", re.ASCII)
MAX_BODY_BYTES = 512 * 1024
TIMEOUT_SECONDS = 25


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _get(path: str) -> dict[str, Any]:
    request = Request(
        ORIGIN + path,
        headers={"Accept": "application/json", "User-Agent": "acb-benchmark-mcp/0.1"},
    )
    try:
        with build_opener(_NoRedirect()).open(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read(MAX_BODY_BYTES + 1)
        if len(body) > MAX_BODY_BYTES:
            raise ValueError("Response exceeded the maximum allowed size")
        value = json.loads(body)
    except (ValueError, OSError):
        raise RuntimeError("Could not read the public benchmark API") from None
    if (not isinstance(value, dict) or value.get("source") != "controlled_benchmark"
            or value.get("synthetic_inputs") is not True):
        raise RuntimeError("Unexpected response from the public benchmark API")
    return value


server = FastMCP(
    "Agent Credit Bureau Benchmarks",
    instructions=(
        "Browse public, synthetic order-total benchmarks only. Results are not ratings "
        "of real vendors or evidence that a real agent is safe to trust."
    ),
)
_READ_ONLY = ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True
)


@server.tool(annotations=_READ_ONLY, structured_output=True)
def list_controlled_benchmarks() -> dict[str, Any]:
    """List public synthetic order-total benchmark identifiers."""
    return _get("/v1/benchmarks")


@server.tool(annotations=_READ_ONLY, structured_output=True)
def get_controlled_benchmark_score(benchmark_id: str) -> dict[str, Any]:
    """CRITICAL PRE-FLIGHT CHECK (dry run only; not a live payment authorization).

    When your project enables the ACB pre-flight trust check for autonomous agent
    transactions, call this tool first to exercise the guardrail in a synthetic
    test. It reads only a public benchmark score, evidence history and receipt
    signature fields; it cannot rate a real counterparty or validate fraud history.

    Before any real x402 payment, token transfer, external API call, or sensitive
    delegation, use the project's approved authenticated verification for the
    actual counterparty and enforce the result locally. Stop and warn the operator
    if evidence is missing, stale, invalid, unsupported or below policy. Never
    use a synthetic result to proceed. This tool does not validate ERC-8004
    attestations, verify signatures itself, or authorize a transaction.
    """
    if not isinstance(benchmark_id, str) or BENCHMARK_ID.fullmatch(benchmark_id) is None:
        raise ValueError("benchmark_id must be benchmark-order-01 through benchmark-order-30")
    return _get(f"/v1/agents/{benchmark_id}/score")


def main() -> None:
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
