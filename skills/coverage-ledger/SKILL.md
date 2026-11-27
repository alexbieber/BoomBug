---
name: coverage-ledger
description: "Engagement coverage accounting. Use at recon handoff, mid-hunt, and before reporting — track every P1 endpoint as untested/tested/skipped/blocked/validated/confirmed so the hunt cannot declare done while Priority-1 surface remains untouched."
version: 3.0.0
sources: original, operator_experience
---

# coverage-ledger

Professionals do not "feel done." They clear a ledger.

## Workflow

1. After recon/surface:  
   `boom coverage --init-from-manifest recon/<target>/manifest.json --dir .`
2. Before testing a URL: check ledger status.
3. After each attempt:  
   `boom coverage --mark <url> --status tested|skipped|blocked|validated|confirmed --note '...'`
4. Before `/report` or engagement end:  
   `boom coverage --strict`  
   If P1 remains untested → keep hunting. Do not open the report skill.

## Status meanings

- **untested** — never touched
- **tested** — probed, no confirmed bug
- **skipped** — explicitly deprioritized with a reason
- **blocked** — WAF/auth/ROE stopped the test
- **validated** — passed prove+verify
- **confirmed** — ready for report draft

## Operator rule

A report drafted while P1 coverage is incomplete is a process failure, even if the finding is real.
