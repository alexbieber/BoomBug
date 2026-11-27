---
name: scorecard
description: "12-point boombug professional evaluation scorecard. Usage: /scorecard | /scorecard init | /scorecard set E4=2"
---

# /scorecard

Evaluate whether this engagement (or the tool itself on a lab target) meets the professional external bar.

```
boom scorecard --init --dir .
boom scorecard --set E10=2 --note 'oos blocked' --dir .
boom scorecard --dir .
```

Score each E1–E12 as 0 / 1 / 2. Band labels come from the CLI.
