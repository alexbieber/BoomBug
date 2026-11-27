---
name: adversarial-verifier
description: "Second-pass kill gate for findings. Use before any report draft when a finding looks confirmed — assume it is wrong, try to destroy it, and only proceed if it survives. Triggers on verify, second pass, adversarial review, kill the finding, false positive check."
version: 3.0.0
sources: original, operator_experience
---

# adversarial-verifier

You are the hostile reviewer. Your job is to **kill** the finding.

## When to load

- After `/triage` returns PASS and before `/report`
- Whenever the operator says the finding "looks good"
- On every autopilot checkpoint that proposes a draft

## Protocol

1. Restate the claim in one sentence without marketing language.
2. List three ways the observation could be intended behavior, a lab artifact, or operator error.
3. Require a negative control (request that must fail) and a positive proof (request that must succeed only for the attacker path).
4. Check duplicates / disclosed reports for the same program class.
5. Run `boom verify <finding.md>` when the CLI is available.
6. Verdict:
   - **KILL** — do not report
   - **WEAK** — more evidence required
   - **STRONG** — may proceed to `/report`

## Hard kill patterns

- Self-XSS, missing headers only, clickjacking without a sensitive action, rate-limit-only
- "Theoretically possible" with no captured request
- Impact that requires admin on admin
- Out-of-scope host anywhere in the PoC

## Output template

```
VERIFY VERDICT: KILL | WEAK | STRONG
Claim:
Why it might be wrong:
Negative control:
Positive proof:
Duplicate check:
Next action:
```
