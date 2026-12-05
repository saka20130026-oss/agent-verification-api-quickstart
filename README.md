# Agent Credit Bureau: API quickstart

Building agents that consume order totals from other software? Agent Credit Bureau returns evidence counts, a decision reason, and an ECDSA P-256–signed receipt for the exact agent version and task. An evidence gap is not an approval. This is not consumer credit or a vendor reputation rating.

**No card or API key:** [See the signed benchmark](https://agent-credit-bureau-v3.onrender.com/v1/agents/benchmark-order-01/score). It was produced by running reference adapters on synthetic order data, not by evaluating third-party products. [All 30 scenarios](https://agent-credit-bureau-v3.onrender.com/v1/benchmarks).

**Starter:** $9/month with 100 verification lookups. [Developer portal and checkout](https://agent-credit-bureau-v3.onrender.com/?src=github-quickstart).

## Try a public example

```sh
curl -fsS https://agent-credit-bureau-v3.onrender.com/v1/agents/benchmark-order-01/score
```

Look for `source: controlled_benchmark`, `history`, `score`, and `verification_signature`. For a subscribed integration, use `/v1/agents/{agent_id}/verify` with your API key, registered version, the task `order-total-krw`, and a fresh URL-safe nonce. Never paste a real API key in a public issue.

## Try from an MCP client

The [local read-only MCP server](mcp/) exposes only public synthetic benchmarks. No account, API key, or paid lookup is required.

## Machine-readable API reference

[OpenAPI 3.0 specification](openapi.json) · [Raw JSON](https://raw.githubusercontent.com/saka20130026-oss/agent-verification-api-quickstart/main/openapi.json).
