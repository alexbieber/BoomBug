<p align="center">
  <img src="assets/brand/boombug-lockup.svg" alt="boombug" width="560"/>
</p>

<p align="center">
  <img src="assets/banner-v2.svg" alt="boombug banner" width="920"/>
</p>

<p align="center">
  <strong>hunt · prove · ship</strong>
</p>

<p align="center">
  Professional external bug-hunting &amp; perimeter assessment for Claude Code and agent harnesses
</p>

<p align="center">
  <a href="https://github.com/alexbieber/BoomBug"><img src="https://img.shields.io/badge/repo-alexbieber%2FBoomBug-ff2d4f?style=for-the-badge&labelColor=08080d" alt="repo"/></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-4cc9f0?style=for-the-badge&labelColor=08080d" alt="license"/></a>
  <a href="docs/pro-hunters.md"><img src="https://img.shields.io/badge/profile-pro%20hunters-f6b44b?style=for-the-badge&labelColor=08080d" alt="pro"/></a>
  <img src="https://img.shields.io/badge/skills-91-f7f7fb?style=for-the-badge&labelColor=08080d" alt="skills"/>
  <img src="https://img.shields.io/badge/CLI-boom-ff2d4f?style=for-the-badge&labelColor=08080d" alt="cli"/>
</p>

<p align="center">
  <img src="assets/brand/boombug-mark.svg" alt="boombug mark" width="88"/>
</p>

---

## What is BoomBug?

**BoomBug** turns an AI coding agent into a disciplined external hunting copilot —

**scope → recon → rank → hunt → prove → verify → report**

Not a noisy scanner. Not a chatbot with a “security” prompt.  
A skill bundle + deterministic `boom` CLI with the same gates elite hunters already enforce by habit.

| Layer | What you get |
|---|---|
| **Think** | Methodology, red-team mindset, program memory |
| **Hunt** | 58+ `hunt-*` classes + enterprise perimeter skills |
| **Prove** | Coverage ledger · dead-end governor · impact prover · adversarial verifier |
| **Ship** | Triage gate · evidence hygiene · H1 / Bugcrowd / client templates |
| **Measure** | 12-point `boom scorecard` (E1–E12) |

> Built for **authorized** testing only — bounty scope, signed RoE, owned assets, or labs.

---

## Architecture

<p align="center">
  <img src="assets/architecture-overview.svg" alt="BoomBug 6-phase architecture" width="920"/>
</p>

<p align="center">
  <img src="assets/capability-map.svg" alt="BoomBug capability map" width="920"/>
</p>

<p align="center">
  <img src="assets/engagement-flow.svg" alt="BoomBug engagement flow" width="920"/>
</p>

---

## Runs everywhere

<p align="center">
  <img src="assets/harness-routing.svg" alt="Multi-harness routing" width="920"/>
</p>

One skill format → **Claude Code · OpenCode · Codex CLI · Hermes · Google AntiGravity**.

---

## Pro hunters — 60 seconds

```bash
git clone https://github.com/alexbieber/BoomBug.git
cd BoomBug
bash scripts/install.sh
pipx install .

boom config --init --profile pro --set reporter=YOUR_HANDLE
boom doctor
boom go acme.com --name acme --program h1:acme
cd ~/Targets/acme && claude
```

```text
/pro
/hunt acme.com --pro
```

Local lab dogfood:

```bash
boom lab idor
boom go http://127.0.0.1:8765 --name idor-lab
```

Full muscle memory → [`docs/pro-hunters.md`](docs/pro-hunters.md) · `boom cheat`

---

## Install

### Plugin (Claude Code)

```text
/plugin marketplace add alexbieber/BoomBug
/plugin install boombug@alexbieber
```

### Clone

```bash
# macOS / Linux
git clone https://github.com/alexbieber/BoomBug.git
cd BoomBug
bash scripts/install.sh

# Windows
pwsh ./scripts/install.ps1

# optional global CLI
pipx install .
```

### Multi-harness

```bash
bash scripts/install.sh --all --burp-mcp
```

---

## The pro loop

```text
/scope → /recon → /surface → /coverage init → boom rank
        → hunt P1 only
        → boom governor on stalls (ROTATE)
        → /validate → /prove → /verify → /coverage strict
        → /report     (never auto-submit)
        → /scorecard
```

| Command | Job |
|---|---|
| `boom go` | One-shot: init + scope + recon + rank + coverage |
| `boom doctor` | Tooling / skills / Burp readiness |
| `boom lab idor` | Local practice target |
| `boom coverage` | P1 ledger — `--strict` blocks unfinished surface |
| `boom prove` | Differential impact gate |
| `boom verify` | Adversarial second-pass kill gate |
| `boom scorecard` | E1–E12 professional evaluation |
| `/pro` | Terse session — skip ceremony, keep proof gates |

---

## Scope

### In scope

- Bug bounty & VDP (web, API, GraphQL, OAuth, JWT, SSRF, IDOR, logic, …)
- External web application assessments
- Internet-facing enterprise perimeter (IdP, VPN, vCenter, cloud IAM after credential discovery)
- Recon, evidence hygiene, platform / client reporting

### Out of scope (by design)

- Internal Active Directory / lateral movement / C2 / evasion
- Unauthorized testing
- Claiming “full red team replacement”

Authorization is assumed out-of-band. Scope is **deny-by-default**. Reports are **never** auto-submitted.

---

## Documentation

| Doc | Contents |
|---|---|
| [`INSTALL.md`](INSTALL.md) | Install, Burp MCP, multi-harness |
| [`USAGE.md`](USAGE.md) | Full engagement walkthrough |
| [`docs/pro-hunters.md`](docs/pro-hunters.md) | Fast path for experienced hunters |
| [`docs/architecture.md`](docs/architecture.md) | Phase map |
| [`docs/boom-cli.md`](docs/boom-cli.md) | CLI reference |
| [`docs/skills.md`](docs/skills.md) | Skill catalog |
| [`docs/eval-scorecard.md`](docs/eval-scorecard.md) | How we measure “10/10” |
| [`SECURITY.md`](SECURITY.md) | Authorized-use posture |
| [`assets/brand/`](assets/brand/) | Logo kit |

---

## Brand

<p align="center">
  <img src="assets/brand/boombug-mark.svg" alt="mark" width="120"/>
  &nbsp;&nbsp;&nbsp;
  <img src="assets/brand/boombug-lockup.svg" alt="lockup" width="420"/>
</p>

Palette: ink `#08080d` · boom red `#ff2d4f` · signal cyan `#4cc9f0` · bone `#f7f7fb`

---

## License & credit

- **Code** — [MIT](LICENSE)
- **Content** (skills, docs, rubrics) — [CC BY 4.0](LICENSE-CONTENT)

Maintained as **BoomBug** under [`alexbieber/BoomBug`](https://github.com/alexbieber/BoomBug).  
Upstream lineage: [Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter) — see [`NOTICE`](NOTICE).

---

<p align="center">
  <sub>Give the agent the right skills <b>and</b> the proof gates — then it clears a ledger instead of drafting noise.</sub>
</p>

<p align="center">
  <img src="assets/brand/boombug-mark.svg" alt="boombug" width="56"/>
</p>
