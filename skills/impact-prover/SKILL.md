---
name: impact-prover
description: "Differential impact proof gate. Use when validating IDOR, auth bypass, ATO, business logic, or any access-control finding — require two-account or unauth-vs-auth proof, a failing control, and a saved response diff before reporting."
version: 3.0.0
sources: original, operator_experience
---

# impact-prover

A finding without differential proof is a hypothesis.

## Required evidence (all must pass)

| Check | Pass condition |
|---|---|
| two_accounts | Two distinct identities (or unauth vs auth) exercised |
| control_request | A request that correctly fails / denies |
| diff_evidence | Saved before/after or A/B response diff |
| attacker_usable_now | Real HTTP request an attacker can send today |
| no_priv_needed | No staff/admin-only precondition |
| scope_confirmed | Asset on allowlist |
| pii_redacted | Cookies and third-party PII masked |

## Method

1. Create or use Account A (owner) and Account B (attacker) at the same privilege.
2. As A, create or locate the object. Record id + response.
3. As B, replay the object id. Record response.
4. As B, request an id B owns (control). Must succeed only for B's object.
5. Diff bodies. Impact is the sensitive fields B should not see or the state B should not change.
6. Run `boom prove <finding.md>`.

## Never accept

- Single-account "I can see my own data"
- Status-code-only claims without body proof
- Screenshots without redaction notes
- Chains that invent a later step "to show impact"

## Output

Append a `## Impact proof` section to the finding with the seven checks marked PASS/FAIL.
