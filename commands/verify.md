---
name: verify
description: "Adversarial second-pass kill gate. Usage: /verify path/to/finding.md"
---

# /verify

Load `adversarial-verifier`. Assume the finding is false.

```
boom verify <finding.md>
```

- KILL / exit 3 → archive as negative in program-memory; do not report
- WEAK / exit 2 → gather more evidence
- STRONG / exit 0 → `/report` is allowed
