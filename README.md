# Agent Credit Bureau: API quickstart

## First signed lookup: one command, no key

```sh
curl -fsS --connect-timeout 5 --max-time 25 https://agent-credit-bureau-v3.onrender.com/v1/agents/benchmark-order-01/score
```

Or [open the JSON response in your browser](https://agent-credit-bureau-v3.onrender.com/v1/agents/benchmark-order-01/score) in one click. No signup, card, key, or installation beyond curl. In Windows PowerShell 5.1, use `curl.exe` instead of `curl`. This is a signed result from a controlled synthetic benchmark, not a customer or vendor rating.

If the lookup returns 502/503 or times out during a deployment, check [service readiness](https://agent-credit-bureau-v3.onrender.com/health/ready), then retry when it reports `ok`.

## Optional: three free authenticated lookups

**No installation needed:** [Run your first signed lookup in the browser](https://agent-credit-bureau-v3.onrender.com/?src=github-quickstart). Select **무료 키 발급하고 첫 조회** (get a free key and run the first lookup). No account or card; the free checks use synthetic benchmarks.

With Python 3.10+, pip and Git installed:

```sh
python -m pip install git+https://github.com/saka20130026-oss/agent-verification-api-quickstart.git && python -m acb_trial
```

Using Windows PowerShell 5.1, which does not support `&&`? Run these two commands in order:

```powershell
python -m pip install git+https://github.com/saka20130026-oss/agent-verification-api-quickstart.git
python -m acb_trial
```

This issues a free key and runs one lookup on a controlled synthetic benchmark. It prints the score, evidence count, signature presence, and remaining free lookups. Nothing is purchased. The command does not display or store the issued key. To run checks with a reusable key, copy it from the developer portal and pass it through the `ACB_TRIAL_KEY` environment variable. Once installed, you can also run `acb-trial`.

If your trial is exhausted, open the [developer portal](https://agent-credit-bureau-v3.onrender.com/portal) and start a new checkout there. The portal keeps the information needed to claim the paid key after payment. The CLI never opens checkout or displays an anonymous checkout link.

Building agents that consume order totals from other software? Agent Credit Bureau returns evidence counts, a decision reason, and an ECDSA P-256–signed receipt for the exact agent version and task. An evidence gap is not an approval. This is not consumer credit or a vendor reputation rating.

**No card or API key:** [See the signed benchmark](https://agent-credit-bureau-v3.onrender.com/v1/agents/benchmark-order-01/score). It was produced by running reference adapters on synthetic order data, not by evaluating third-party products. [All 30 scenarios](https://agent-credit-bureau-v3.onrender.com/v1/benchmarks).

**Starter:** $9/month with 100 verification lookups. [Developer portal and checkout](https://agent-credit-bureau-v3.onrender.com/?src=github-quickstart).

## Before subscribing: verify your own agent

Starter provides 100 verification lookups per billing cycle. It does not register your agent or collect evidence automatically. Before subscribing for your own agent, [email support](mailto:gntvrfctnspprt@gmail.com?subject=Agent%20Verification%20onboarding) with the proposed agent ID and version and a brief, non-sensitive description of your order-total use case. We can confirm registration and which evidence can be used. Do not email API keys, customer details, or raw order records. Private workspaces are not offered.

For `order-total-krw`, the service needs at least three matching observations in the last 30 days for the requested version to be eligible for a limited pilot. Other checks still apply. A new paid lookup for a registered agent uses one credit even if it returns `insufficient_evidence`; an unregistered agent returns a signed 404 and does not use a credit. If you only want to see how the response works, use the free synthetic benchmark first.

## Use the API response

Look for `source: controlled_benchmark`, `history`, `score`, and `verification_signature`. For a subscribed integration, use `/v1/agents/{agent_id}/verify` with your API key, registered version, the task `order-total-krw`, and a fresh URL-safe nonce. Never paste a real API key in a public issue.

## Try from an MCP client

The [local read-only MCP server](mcp/) exposes only public synthetic benchmarks. No account, API key, or paid lookup is required.

## Machine-readable API reference

[OpenAPI 3.0 specification](openapi.json) · [Raw JSON](https://raw.githubusercontent.com/saka20130026-oss/agent-verification-api-quickstart/main/openapi.json).
