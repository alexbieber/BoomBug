---
title: For pro hunters
nav_order: 3
description: Fast path for experienced bug bounty hunters and pentesters.
---

# For pro hunters

boombug defaults to a **pro** profile: less ceremony, same proof discipline.

## Local lab (dogfood)

```bash
boom lab idor
boom go http://127.0.0.1:8765 --name idor-lab
```

## 60-second setup

```bash
cd boombug
bash scripts/install.sh
pipx install .
boom config --init --profile pro --set reporter=YOUR_HANDLE
boom doctor
boom cheat
```

## Start a program in one shot

```bash
boom go acme.com --name acme --program h1:acme
cd ~/Targets/acme
claude
```

```text
/pro
/hunt acme.com --pro
```

`boom go` scaffolds the folder, imports public program scope when possible, runs recon, re-ranks P1/KILL, and seeds the coverage ledger.

## How pros actually use it

| You already know… | Use this |
|---|---|
| The bug class | `/hunt t.com --pro --vuln-class idor` |
| You live in Burp | `boom recon t.com --burp` then Repeater + Claude via Burp MCP |
| You want autopilot | `/autopilot t.com --yolo` (still asks before submit) |
| You have a lead | `boom finding new idor "cart read"` → fill PoC → `boom prove` → `boom verify` → `/report` |
| You’re mid-engagement | `boom status` · `boom coverage` · `boom note "…"` |

## What we refuse to remove (on purpose)

Even in pro mode:

1. **Scope allowlist** (deny-by-default)
2. **`/prove` differential impact**
3. **`/verify` adversarial kill pass**
4. **No auto-submit**

Speed without those is just a loud scanner.

## Config knobs

`~/.config/boombug/config.json`

| Key | Pro default | Meaning |
|---|---|---|
| `profile` | `pro` | `junior` re-enables tutorials + paranoid autopilot |
| `skip_mode_question` | `true` | `/hunt --pro` does not ask RT vs WAPT |
| `autopilot` | `yolo` | fewer checkpoints |
| `prove_verify_required` | `true` | keep quality gates |
| `hunt_base` | `~/Targets` | engagement root |
| `reporter` | `""` | filled into report drafts |
| `prefer_burp` | `true` | `boom go` / recon try Burp proxy |

Env overrides: `BOOM_PROFILE`, `HUNT_BASE`, `BOOM_REPORTER`, `BOOM_BURP_PROXY`.

## Muscle-memory list

```text
boom doctor | cheat | config | go | init | status
boom recon | surface | rank | coverage | governor
boom finding new <class> "title"
boom prove <md> && boom verify <md>
boom report <md> --platform h1
/pro  /hunt --pro  /coverage  /prove  /verify  /report
```
