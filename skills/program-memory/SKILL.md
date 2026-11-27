---
name: program-memory
description: "Per-program memory for bounty and recurring targets. Use when starting or resuming a program — load prior duplicates, triage culture, accepted severities, out-of-scope traps, and past negatives so the hunt does not repeat dead work."
version: 3.0.0
sources: original, operator_experience
---

# program-memory

Teams win on memory. Solo hunters lose the same afternoon twice.

## Store (gitignored engagement folder)

`program-memory.json` in the engagement dir:

```json
{
  "program": "acme",
  "platform": "hackerone",
  "triage_culture": ["wants clear impact", "downgrades theoretical SSRF"],
  "accepted_severities": ["P1-P3 with proven impact"],
  "duplicate_clusters": ["password reset host-header", "graphql introspection"],
  "oos_traps": ["marketing.*.acme.com", "support chat widget"],
  "negatives": [{"endpoint": "/v1/health", "class": "idor", "why": "public by design"}],
  "last_paid": []
}
```

## On `/pickup` or session start

1. Read `program-memory.json` if present.
2. Summarize in 5 bullets: culture, OOS traps, duplicate clusters, negatives, open P1.
3. Do not retest listed negatives unless `/diff` shows surface change.

## On session end (`/remember`)

Append:
- new negatives (with why)
- new duplicate intel
- severity outcomes from triage replies
- never store secrets, session cookies, or SOW text

## Rule

If memory says a class is a known duplicate cluster, require a novel bypass or chain before spending more than 15 minutes on it.
