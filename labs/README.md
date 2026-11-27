# Practice labs

Authorized **local-only** targets for dogfooding boombug.

## IDOR lab

```bash
boom lab idor
# other terminal:
boom lab idor --check
boom go http://127.0.0.1:8765 --name idor-lab
cd ~/Targets/idor-lab
boom classify 'http://127.0.0.1:8765/api/orders/201'
```

Accounts: `alice/alice`, `bob/bob`, `admin/admin`.

Intentional bug: `GET /api/orders/{id}` checks auth, not ownership — Alice can read Bob’s order `201` (includes PII field `ssn_last4`).
