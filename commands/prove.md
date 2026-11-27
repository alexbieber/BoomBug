---
name: prove
description: "Run differential impact proof on a finding before report. Usage: /prove path/to/finding.md"
---

# /prove

Load `impact-prover`. Then run:

```
boom prove <finding.md>
```

Exit non-zero → do not call `/report`. Fix the seven checks first. Also load `adversarial-verifier` and run `/verify` on success.
