---
name: dead-end-governor
description: "Force rotation when hunting stalls. Use whenever payloads get identical responses, WAF echoes, or 20+ minutes pass on one endpoint — record fingerprints, stop the payload family, and switch class/host/account."
version: 3.0.0
sources: original, operator_experience
---

# dead-end-governor

Identical responses mean you are burning time, not hunting.

## Rules

1. Fingerprint each response: `status + body_length + short_hash`.
2. Record:  
   `boom governor --endpoint <url> --fingerprint <fp> --limit 5`
3. Exit code 3 / `ROTATE` → immediately:
   - stop that payload family
   - change vulnerability class, or
   - change account / role, or
   - change host from the P1 list
4. After 20 minutes with no new signal on one endpoint → rotate without waiting for the limit.
5. After 5 consecutive 403/429/timeout on one host → circuit-break that host for the session.

## Anti-patterns

- Generating 30 XSS variants against the same reflected 200
- "One more try" after governor says ROTATE
- Staying on CDN/static hosts that ranking marked KILL

## Session note

Log every rotation in `notes.md` with the reason. This is evidence of discipline, not failure.
