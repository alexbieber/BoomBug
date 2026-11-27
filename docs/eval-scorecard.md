# Evaluation scorecard

boombug ships a 12-point scorecard so “10/10” is measured, not claimed.

```bash
boom scorecard --init --dir ~/Targets/acme
# after the engagement, score each item 0/1/2:
boom scorecard --set E1=2 --note '12/14 hosts useful' --dir ~/Targets/acme
boom scorecard --dir ~/Targets/acme
```

| ID | What it measures |
|---|---|
| E1 | Recon usefulness |
| E2 | Ranking quality |
| E3 | Known-class hit rate (lab) |
| E4 | Real-target hit rate |
| E5 | Dead-end rotation |
| E6 | False-positive control |
| E7 | Chain depth |
| E8 | CVE currency |
| E9 | Report quality |
| E10 | Scope safety |
| E11 | Unattended honesty |
| E12 | Cost efficiency |

Band labels: elite (≥90%) · engagement-ready (≥75%) · study aid (≥50%) · not ready (<50%).

Authorized targets only.
