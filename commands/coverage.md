---
name: coverage
description: "Show or update the engagement coverage ledger. Usage: /coverage | /coverage init | /coverage strict"
---

# /coverage

Load `coverage-ledger`. Prefer the deterministic CLI when available.

## init

```
boom coverage --init-from-manifest recon/<target>/manifest.json --dir .
boom rank recon/<target>/manifest.json
```

## status

```
boom coverage --dir .
```

## strict (before report)

```
boom coverage --strict --dir .
```

If P1 remains untested, refuse `/report` and list the unfinished P1 URLs.
