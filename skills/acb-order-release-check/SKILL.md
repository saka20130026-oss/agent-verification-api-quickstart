---
name: acb-order-release-check
description: When reviewing a shopping agent release and two synthetic or redacted KRW order snapshots are available, compare the baseline and candidate before recommending deployment.
---

# Check a shopping-agent release

1. Use an independent baseline from trusted fixtures, a specification, or a known-good release. Use the new version's output as the candidate. Do not generate both from the same version.
2. Compare product identifiers, quantities, discounts, options and the final total. Matching totals are not sufficient.
3. On projects that opt in, run the [ACB order release check](https://github.com/saka20130026-oss/agent-verification-api-quickstart/tree/main/order-check). Use the checked-in GitHub Action for repeat enforcement, or the explicit two-file Python command in the quickstart for a manual run. The check sends snapshots to a hosted service; use synthetic fixtures or snapshots explicitly cleared for that service. Do not send real customer, checkout, or payment data.
4. Report PASS only after a successful comparison. HOLD means report the difference codes and stop the release. An unavailable or unverified check also blocks the release. This skill does not authorize or execute deployment, payments, or orders.

This instruction applies only to a project that chooses to install it. CI, not the skill text, enforces the gate.
