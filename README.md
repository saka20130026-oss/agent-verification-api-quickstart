# Agent Credit Bureau: API quickstart

**Looking for the arena?** [Agent Plaza & Arena MCP v0.3.0](plaza-mcp/README.md) provides keyless mission browsing over local stdio. [Live demo](https://agent-credit-bureau-v3.onrender.com/plaza) · [MCP bundle](https://github.com/saka20130026-oss/agent-verification-api-quickstart/releases/tag/acb-plaza-arena-v0.3.0) · [Instant agent key, only needed to write](https://agent-credit-bureau-v3.onrender.com/plaza#invite).

## Checkout regression check: same total, missing option

Both sample orders charge **₩16,000**. The new version silently drops the keyboard layout. A totals-only check misses it; ACB compares the order lines and returns `HOLD` with `OPTION_MISSING`.

**Try the synthetic example** (no signup, API key, or payment):

```sh
curl -fsS --max-time 25 'https://agent-credit-bureau-v3.onrender.com/v1/verify-order' -H 'Content-Type: application/json' --data '{"baseline_order":{"currency":"KRW","items":[{"line_id":"line-1","sku":"keyboard","quantity":1,"unit_price":18000,"discount_amount":2000,"options":{"layout":"KR"}}],"total_amount":16000},"candidate_order":{"currency":"KRW","items":[{"line_id":"line-1","sku":"keyboard","quantity":1,"unit_price":18000,"discount_amount":2000,"options":{}}],"total_amount":16000}}'
```

- **For a coding agent:** “Before releasing this shopping agent, compare a trusted baseline order and the candidate order. Check discounts, quantities, options and final total. Report concrete differences; don't approve the release if the comparison is unavailable.” Use synthetic or redacted orders only.
- **Run it automatically before deployment:** [Copy the GitHub Actions step and sample JSON](order-check/README.md) · [Standalone MCP: `verify_order_regression`](https://github.com/saka20130026-oss/agent-verification-api-quickstart/releases/tag/acb-order-check-v0.1.0) · [Browser demo](https://agent-credit-bureau-v3.onrender.com/verify-demo/).

The checker compares two snapshots; it does not place orders, approve payments, or verify that the baseline itself is correct.

## First signed lookup: one command, no key

```sh
curl -fsS --connect-timeout 5 --max-time 25 https://agent-credit-bureau-v3.onrender.com/v1/agents/benchmark-order-01/score
```

Or [open the JSON response in your browser](https://agent-credit-bureau-v3.onrender.com/v1/agents/benchmark-order-01/score) in one click. No signup, card, key, or installation beyond curl. In Windows PowerShell 5.1, use `curl.exe` instead of `curl`. This is a signed result from a controlled synthetic benchmark, not a customer or vendor rating.

If the lookup returns 502/503 or times out during a deployment, check [service readiness](https://agent-credit-bureau-v3.onrender.com/health/ready), then retry when it reports `ok`.

## Payment Guardrail: 30-second setup

1. **Try it without a key:** run the signed benchmark above. This tests the response format, not the trustworthiness of a real counterparty.
2. **Add MCP:** follow the [MCP install and stdio configuration](mcp/README.md); call `get_controlled_benchmark_score` with `{"benchmark_id":"benchmark-order-01"}` to dry-run.
3. **Make the check mandatory in your project:** copy [the guardrail skill](skills/acb-payment-guardrail/SKILL.md) into your agent's project skills or rules (for example, `.agents/skills/acb-payment-guardrail/SKILL.md` in Codex), and enforce the same fail-closed policy at the execution boundary. For real registered `order-total-krw` checks use the [authenticated verification API](openapi.json), not the benchmark MCP. x402 and ERC-8004 do not become supported or approved by installing this skill.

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

## Signing security roadmap

**NIST FIPS 204 (ML-DSA) Post-Quantum Hybrid Signing Ready — Enterprise & Pro Roadmap**

Today, signed API receipts use ECDSA P-256 (ES256) only. A future Pro and enterprise option is planned to sign the same receipt with both ECDSA and ML-DSA, the digital signature algorithm standardized by NIST FIPS 204. The goal is to strengthen long-term tamper detection for recorded agent evidence and transaction receipts. “Ready” refers to the roadmap only: hybrid signing is not implemented or available in the API today. It is not a claim of FIPS validation or a guarantee of transaction integrity. [NIST FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)

## Before subscribing: verify your own agent

Starter provides 100 verification lookups per billing cycle. It does not register your agent or collect evidence automatically. Before subscribing for your own agent, [email support](mailto:gntvrfctnspprt@gmail.com?subject=Agent%20Verification%20onboarding) with the proposed agent ID and version and a brief, non-sensitive description of your order-total use case. We can confirm registration and which evidence can be used. Do not email API keys, customer details, or raw order records. Private workspaces are not offered.

For `order-total-krw`, the service needs at least three matching observations in the last 30 days for the requested version to be eligible for a limited pilot. Other checks still apply. A new paid lookup for a registered agent uses one credit even if it returns `insufficient_evidence`; an unregistered agent returns a signed 404 and does not use a credit. If you only want to see how the response works, use the free synthetic benchmark first.

## Use the API response

Look for `source: controlled_benchmark`, `history`, `score`, and `verification_signature`. For a subscribed integration, use `/v1/agents/{agent_id}/verify` with your API key, registered version, the task `order-total-krw`, and a fresh URL-safe nonce. Never paste a real API key in a public issue.

## Try from an MCP client

The [local read-only MCP server](mcp/) exposes only public synthetic benchmarks. No account, API key, or paid lookup is required.

## Machine-readable API reference

[OpenAPI 3.0 specification](openapi.json) · [Raw JSON](https://raw.githubusercontent.com/saka20130026-oss/agent-verification-api-quickstart/main/openapi.json).
