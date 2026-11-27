"""Pro-hunter workflow commands: doctor, init, go, status, finding, note, config, cheat."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import socket
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from boom import config as boom_config


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def _say(s: str = "") -> None:
    print(s)


def _ok(label: str, detail: str = "") -> None:
    _say(f"  ✓ {label}" + (f" — {detail}" if detail else ""))


def _warn(label: str, detail: str = "") -> None:
    _say(f"  ! {label}" + (f" — {detail}" if detail else ""))


def _bad(label: str, detail: str = "") -> None:
    _say(f"  ✗ {label}" + (f" — {detail}" if detail else ""))


def _safe_name(name: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name or ""):
        raise ValueError(
            "name must start alphanumeric; only letters, digits, . _ - allowed"
        )
    return name


def _engagement_path(name: str, cfg: dict[str, Any] | None = None) -> Path:
    cfg = cfg or boom_config.load()
    return Path(cfg["hunt_base"]).expanduser() / name


def _write_if_missing(path: Path, content: str) -> bool:
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


# ---------------------------------------------------------------------------
# config
# ---------------------------------------------------------------------------
def cmd_config(args: argparse.Namespace) -> int:
    if args.show or (not args.set and not args.profile and not args.init):
        cfg = boom_config.load()
        _say(json.dumps(cfg, indent=2, sort_keys=True))
        _say(f"\n# file: {boom_config.CONFIG_PATH}")
        _say("# override with BOOM_PROFILE / HUNT_BASE / BOOM_REPORTER / BOOM_BURP_PROXY")
        return 0

    updates: dict[str, Any] = {}
    if args.init:
        updates = dict(boom_config.DEFAULTS)
    if args.profile:
        updates["profile"] = args.profile.strip().lower()
    if args.set:
        for item in args.set:
            if "=" not in item:
                print(f"[error] --set needs key=value, got {item!r}", file=sys.stderr)
                return 2
            k, v = item.split("=", 1)
            key = k.strip()
            val: Any = v.strip()
            if val.lower() in {"true", "yes", "1"}:
                val = True
            elif val.lower() in {"false", "no", "0"}:
                val = False
            updates[key] = val
    path = boom_config.save(updates)
    _say(f"[config] wrote {path}")
    _say(json.dumps(boom_config.load(), indent=2, sort_keys=True))
    return 0


# ---------------------------------------------------------------------------
# doctor
# ---------------------------------------------------------------------------
def cmd_doctor(args: argparse.Namespace) -> int:
    cfg = boom_config.load()
    _say("=" * 70)
    _say("boom doctor — pro hunter readiness")
    _say("=" * 70)
    _say(f"profile: {cfg.get('profile')}  ·  hunt_base: {cfg.get('hunt_base')}")
    _say()

    issues = 0

    # python
    _ok(f"python {sys.version.split()[0]}")

    # boom import
    try:
        from boom import __version__
        _ok(f"boom package {__version__}")
    except Exception as e:
        _bad("boom package", str(e))
        issues += 1

    # skills
    skills = Path(__file__).resolve().parent.parent / "skills"
    home_skills = Path.home() / ".claude" / "skills"
    if skills.is_dir():
        n = sum(1 for p in skills.iterdir() if p.is_dir())
        _ok(f"repo skills ({n})")
    else:
        _warn("repo skills", "not next to package (pip-only install?)")
    if home_skills.is_dir():
        n = sum(1 for p in home_skills.iterdir() if p.is_dir())
        _ok(f"~/.claude/skills ({n})")
    elif skills.is_dir():
        _warn("~/.claude/skills missing", "optional if using plugin or clone-only; run scripts/install.sh to copy")
    else:
        _bad("~/.claude/skills missing", "run: bash scripts/install.sh")
        issues += 1

    cmds = Path.home() / ".claude" / "commands"
    if cmds.is_dir():
        _ok(f"~/.claude/commands ({sum(1 for _ in cmds.glob('*.md'))})")
    else:
        _warn("~/.claude/commands missing", "slash commands not installed yet")

    # optional tools
    for tool, why in [
        ("claude", "Claude Code CLI"),
        ("subfinder", "richer recon"),
        ("httpx", "live host probe (engine)"),
        ("gau", "historical URLs"),
        ("katana", "active crawl"),
        ("nuclei", "optional template scans"),
        ("jq", "HAR / JSON hygiene"),
    ]:
        if shutil.which(tool):
            _ok(tool, why)
        else:
            _warn(f"{tool} not on PATH", why)

    # burp proxy reachability
    proxy = cfg.get("burp_proxy") or "http://127.0.0.1:8080"
    host, port = "127.0.0.1", 8080
    try:
        u = urlparse(proxy)
        host = u.hostname or host
        port = u.port or 8080
    except Exception:
        pass
    sock = socket.socket()
    sock.settimeout(0.4)
    try:
        sock.connect((host, port))
        _ok(f"Burp proxy {host}:{port}")
    except OSError:
        _warn(f"Burp proxy {host}:{port} closed", "start Burp or ignore for curl-only")
    finally:
        sock.close()

    # hunt base
    hb = Path(cfg["hunt_base"]).expanduser()
    if hb.exists():
        _ok(f"hunt_base exists ({hb})")
    else:
        _warn(f"hunt_base missing ({hb})", "will be created on boom init / boom go")

    _say()
    if issues:
        _say(f"doctor: {issues} blocking issue(s) — install skills before hunting")
        return 1
    _say("doctor: ready for pro workflow")
    _say("next:  boom go <domain> --program h1:<handle>   OR   boom cheat")
    return 0


# ---------------------------------------------------------------------------
# cheat
# ---------------------------------------------------------------------------
CHEAT = """
boombug — pro cheatsheet
================================

Day-0 (once)
  boom config --init --profile pro --set reporter=yourhandle
  boom doctor
  bash scripts/install.sh && pipx install .

Start a program (one command)
  boom go api.acme.com --name acme --program h1:acme
  cd ~/Targets/acme && claude
  /pro          # terse session — skip mode questions
  /hunt acme.com --pro

Local lab dogfood
  boom lab idor                      # http://127.0.0.1:8765
  boom go http://127.0.0.1:8765 --name idor-lab
  boom classify 'http://127.0.0.1:8765/api/orders/201'
  boom finding new idor "cross-user order" --asset 'http://127.0.0.1:8765/api/orders/{id}'

Muscle memory inside Claude
  /recon  /surface  /coverage  /hunt --vuln-class idor
  /validate  /prove  /verify  /report
  /autopilot target.com --yolo

Terminal speed
  boom status                         # engagement dashboard
  boom finding new idor "cart read"   # scaffold finding + prove checklist
  boom note "graphql introspection on"
  boom prove findings/... && boom verify findings/...
  boom coverage --strict
  boom rank recon/<t>/manifest.json

Burp
  boom recon t.com --burp             # traffic lands in Proxy history
  # then drive deep work in Repeater; ask Claude via Burp MCP

Rules pros keep
  • never auto-submit
  • /prove + /verify before /report
  • coverage --strict before calling an engagement done
  • one Claude session per target
""".strip()


def cmd_cheat(args: argparse.Namespace) -> int:
    _say(CHEAT)
    return 0


# ---------------------------------------------------------------------------
# init — engagement folder
# ---------------------------------------------------------------------------
def _scaffold(name: str, domain: str | None, program: str | None, cfg: dict[str, Any]) -> Path:
    name = _safe_name(name)
    root = _engagement_path(name, cfg)
    root.mkdir(parents=True, exist_ok=True)
    (root / "findings").mkdir(exist_ok=True)
    (root / "evidence").mkdir(exist_ok=True)
    (root / "recon").mkdir(exist_ok=True)
    (root / "submissions").mkdir(exist_ok=True)

    domain = domain or name
    program = program or ""

    claude = f"""# Engagement: {name}

**Target:** {domain}
**Started:** {_now()}
**Platform / program:** {program or "[set me]"}
**Profile:** pro (boombug)

## Operator contract

Authorized testing only. Scope is deny-by-default (`scope.md`).
Do not ask for SOW paste. Skip tutorial tone — operator is experienced.
Default mode: {cfg.get("default_engagement")} / {cfg.get("default_box")}.
Always run prove → verify before report. Never auto-submit.

## Fast path

```text
/pro
/hunt {domain} --pro
```

Or class-focused:

```text
/hunt {domain} --pro --vuln-class idor
```

## Files

- `scope.md` — allowlist / denylist
- `findings/` — one file per lead
- `evidence/` — gitignored artifacts
- `recon/` — boom recon output
- `notes.md` — hypotheses / rotations
- `program-memory.json` — duplicates / negatives
- `coverage-ledger.json` — P1 accounting
- `submissions.txt` — submitted IDs

## Terminal

```bash
boom status
boom coverage --strict
boom prove findings/<file>.md && boom verify findings/<file>.md
```
"""
    _write_if_missing(root / "CLAUDE.md", claude)

    scope = f"""# Scope — {name}

> Import with: `boom scope import h1:<handle> -o scope.md`
> Or edit rules below. Deny wins. Default deny.

## In scope

- `{domain}`
- `*.{domain}`   # remove if not allowed

## Out of scope

- third-party SaaS not owned by the program
- destructive testing / DoS

## Needs manual review

- (move ambiguous assets here until confirmed)

## Notes

- Program: {program or "TBD"}
- Focus: auth, IDOR, logic, OAuth, API
"""
    _write_if_missing(root / "scope.md", scope)
    _write_if_missing(root / "notes.md", f"# Notes — {name}\n\n")
    _write_if_missing(root / "submissions.txt", "# submission-id | title | date | status\n")
    _write_if_missing(
        root / ".gitignore",
        "evidence/\n*.har\n*.png\n*.jpg\nSESSION.md\n.env\n*.pem\n*.key\n",
    )
    _write_if_missing(
        root / "program-memory.json",
        json.dumps(
            {
                "program": name,
                "platform": (program.split(":", 1)[0] if program and ":" in program else ""),
                "triage_culture": [],
                "duplicate_clusters": [],
                "oos_traps": [],
                "negatives": [],
                "last_paid": [],
            },
            indent=2,
        )
        + "\n",
    )
    return root


def cmd_init(args: argparse.Namespace) -> int:
    cfg = boom_config.load()
    try:
        root = _scaffold(args.name, args.domain, args.program, cfg)
    except ValueError as e:
        print(f"[error] {e}", file=sys.stderr)
        return 2
    _say(f"[init] {root}")
    _say(f"  cd {root}")
    _say("  claude    # then /pro  and  /hunt <domain> --pro")
    return 0


# ---------------------------------------------------------------------------
# go — one-shot start
# ---------------------------------------------------------------------------
def _seed_manifest(path: Path, target: str, urls: list[str]) -> None:
    """Write a minimal recon manifest so lab/URL hunts get P1 coverage."""
    from boom import pro as boom_pro

    ranked = []
    for u in urls:
        prio, why = boom_pro._priority_for(u)
        ranked.append({
            "url": u,
            "host": urlparse(u).hostname or target,
            "priority": prio if prio != "KILL" else "P1",
            "bug_classes": [],
            "rationale": why if prio != "KILL" else "seed url (lab/direct)",
        })
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "target": target,
        "counts": {"live": len(urls), "resolved": 1, "subdomains": 1},
        "ranked_surface": ranked,
        "secrets": [],
        "identity_fabric": {},
        "seeded": True,
        "ranked_at": _now(),
    }
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def cmd_go(args: argparse.Namespace) -> int:
    from boom import pro as boom_pro
    from boom.cli import cmd_recon

    cfg = boom_config.load()
    raw = args.target.strip()
    seed_urls: list[str] = []
    if getattr(args, "url", None):
        seed_urls.append(args.url.strip())
    # allow `boom go http://127.0.0.1:8765`
    if "://" in raw:
        seed_urls.append(raw.rstrip("/"))
        domain = urlparse(raw).hostname or raw
    else:
        domain = raw.rstrip("/")
    # dedupe seeds
    seen = set()
    seed_urls = [u for u in seed_urls if not (u in seen or seen.add(u))]

    name = args.name or re.sub(r"[^A-Za-z0-9._-]+", "-", (domain or "target").split(".")[0]).strip("-") or "target"
    # localhost / IP labs get a clearer folder name
    if name in {"127", "localhost", "0"} and seed_urls:
        name = args.name or "lab-target"
    try:
        name = _safe_name(name)
    except ValueError as e:
        print(f"[error] {e}", file=sys.stderr)
        return 2

    # scope host: include port-less host; note seed URLs in scope notes
    root = _scaffold(name, domain, args.program, cfg)
    if seed_urls:
        scope = root / "scope.md"
        extra = "\n".join(f"- `{u}`" for u in seed_urls)
        text = scope.read_text(encoding="utf-8")
        if "## Seed URLs" not in text:
            scope.write_text(text + f"\n## Seed URLs\n\n{extra}\n", encoding="utf-8")
    _say(f"[go] engagement {root}")

    # scope import
    if args.program:
        try:
            from boom import scope_import as si

            platform, handle = si.parse_ref(args.program)
            data, where = si.load_platform(platform, refresh=False, log=lambda m: None)
            rec = si.find_program(platform, data, handle)
            program = si.program_from_record(platform, rec)
            program.source = "bounty-targets-data"
            out = root / "scope.md"
            if out.exists():
                text = si.merge(out.read_text(encoding="utf-8"), program)
            else:
                text = si.render(program, title=name)
            out.write_text(text, encoding="utf-8")
            s = program.summary()
            _say(f"[go] scope imported from {where} — in={s['in_rules']} out={s['out_rules']} review={s['review']}")
        except Exception as e:
            _warn("scope import skipped", str(e))
            _say(f"      fix later: boom scope import {args.program} -o {root / 'scope.md'}")

    manifest = root / "recon" / domain / "manifest.json"
    skip_recon = bool(seed_urls) and (
        domain in {"127.0.0.1", "localhost"} or domain.replace(".", "").isdigit() or args.skip_recon
    )

    if skip_recon:
        _say(f"[go] skipping subdomain recon for lab/direct URL — seeding {len(seed_urls)} URL(s)")
        _seed_manifest(manifest, domain, seed_urls)
    else:
        # recon into engagement folder — only force Burp when asked or proxy is up
        use_burp = bool(args.burp)
        if not args.no_burp and not use_burp and cfg.get("prefer_burp"):
            proxy = cfg.get("burp_proxy") or "http://127.0.0.1:8080"
            try:
                u = urlparse(proxy)
                s = socket.socket()
                s.settimeout(0.3)
                s.connect((u.hostname or "127.0.0.1", u.port or 8080))
                s.close()
                use_burp = True
            except OSError:
                use_burp = False
        ra = argparse.Namespace(
            target=domain,
            out=str(root / "recon"),
            burp=use_burp,
            proxy=getattr(args, "proxy", None),
        )
        _say(f"[go] recon {domain} …")
        rc = cmd_recon(ra)
        if rc != 0:
            _warn("recon finished with errors — continue anyway")

        if not manifest.exists():
            candidates = list((root / "recon").rglob("manifest.json"))
            if candidates:
                manifest = candidates[0]

        # merge seed URLs into recon manifest when both exist
        if seed_urls and manifest.exists():
            try:
                m = json.loads(manifest.read_text(encoding="utf-8"))
                existing = {r.get("url") for r in m.get("ranked_surface", []) if isinstance(r, dict)}
                for u in seed_urls:
                    if u in existing:
                        continue
                    prio, why = boom_pro._priority_for(u)
                    m.setdefault("ranked_surface", []).insert(0, {
                        "url": u,
                        "host": urlparse(u).hostname or domain,
                        "priority": "P1",
                        "bug_classes": [],
                        "rationale": f"seed url · {why}",
                    })
                manifest.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
            except Exception as e:
                _warn("seed merge failed", str(e))
        elif seed_urls and not manifest.exists():
            _seed_manifest(manifest, domain, seed_urls)

    if manifest.exists():
        # keep seed URLs as P1 even if kill-hints match (labs on localhost)
        if seed_urls:
            try:
                m = json.loads(manifest.read_text(encoding="utf-8"))
                for row in m.get("ranked_surface", []):
                    if isinstance(row, dict) and row.get("url") in seed_urls:
                        row["priority"] = "P1"
                        row["rationale"] = "seed url (forced P1)"
                manifest.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
            except Exception:
                pass
        boom_pro.cmd_rank(argparse.Namespace(manifest=str(manifest), out=str(manifest)))
        # ranker may demote localhost seeds — force P1 again after rank
        if seed_urls:
            try:
                m = json.loads(manifest.read_text(encoding="utf-8"))
                for row in m.get("ranked_surface", []):
                    if isinstance(row, dict) and row.get("url") in seed_urls:
                        row["priority"] = "P1"
                        row["rationale"] = "seed url (forced P1)"
                # recount print
                counts = {"P1": 0, "P2": 0, "KILL": 0}
                for r in m.get("ranked_surface", []):
                    counts[r.get("priority", "P2")] = counts.get(r.get("priority", "P2"), 0) + 1
                manifest.write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
                _say(f"[go] seed-forced rank  P1={counts['P1']}  P2={counts['P2']}  KILL={counts['KILL']}")
            except Exception:
                pass
        boom_pro.cmd_coverage(
            argparse.Namespace(
                dir=str(root),
                target=name,
                init_from_manifest=str(manifest),
                mark=None,
                status=None,
                note=None,
                strict=False,
            )
        )
    else:
        _warn("no manifest.json — run: boom recon " + domain)

    hunt_target = seed_urls[0] if seed_urls else domain
    # next moves
    _say()
    _say("=" * 70)
    _say("ready — pro next moves")
    _say("=" * 70)
    _say(f"  cd {root}")
    _say("  claude")
    _say("  /pro")
    _say(f"  /hunt {hunt_target} --pro")
    _say()
    _say("  # or stay in terminal:")
    _say("  boom status")
    _say("  boom coverage --strict")
    _say(f"  boom classify {hunt_target!r}")
    return 0


# ---------------------------------------------------------------------------
# status
# ---------------------------------------------------------------------------
def cmd_status(args: argparse.Namespace) -> int:
    cfg = boom_config.load()
    root = Path(args.dir).expanduser() if args.dir else Path.cwd()
    if args.name:
        root = _engagement_path(args.name, cfg)

    _say("=" * 70)
    _say(f"status — {root}")
    _say("=" * 70)

    for label, rel in [
        ("CLAUDE.md", "CLAUDE.md"),
        ("scope.md", "scope.md"),
        ("notes.md", "notes.md"),
        ("coverage", "coverage-ledger.json"),
        ("memory", "program-memory.json"),
        ("scorecard", "eval-scorecard.json"),
    ]:
        p = root / rel
        _ok(label, "yes") if p.exists() else _warn(label, "missing")

    findings = sorted((root / "findings").glob("*.md")) if (root / "findings").exists() else []
    _say(f"  findings: {len(findings)}")
    for f in findings[:8]:
        _say(f"    • {f.name}")
    if len(findings) > 8:
        _say(f"    … +{len(findings) - 8} more")

    # coverage summary
    ledger = root / "coverage-ledger.json"
    if ledger.exists():
        try:
            data = json.loads(ledger.read_text(encoding="utf-8"))
            entries = data.get("entries", {})
            counts: dict[str, int] = {}
            for e in entries.values():
                counts[e.get("status", "untested")] = counts.get(e.get("status", "untested"), 0) + 1
            p1_open = sum(
                1
                for e in entries.values()
                if e.get("priority") == "P1" and e.get("status") == "untested"
            )
            _say(
                f"  coverage: {sum(counts.values())} tracked · "
                f"untested={counts.get('untested', 0)} · P1 open={p1_open}"
            )
        except Exception:
            pass

    manifests = list(root.rglob("manifest.json"))
    if manifests:
        _say(f"  recon manifests: {len(manifests)}")
        for m in manifests[:3]:
            _say(f"    • {m.relative_to(root)}")

    _say()
    _say("next: /hunt --pro   or   boom coverage --strict")
    return 0


# ---------------------------------------------------------------------------
# finding scaffold
# ---------------------------------------------------------------------------
def cmd_finding(args: argparse.Namespace) -> int:
    root = Path(args.dir).expanduser() if args.dir else Path.cwd()
    findings = root / "findings"
    findings.mkdir(parents=True, exist_ok=True)
    existing = list(findings.glob("finding-*.md"))
    n = len(existing) + 1
    slug = re.sub(r"[^a-z0-9]+", "-", (args.title or args.cls or "lead").lower()).strip("-")[:40]
    path = findings / f"finding-{n:02d}-{args.cls}-{slug}.md"
    asset = getattr(args, "asset", None) or ""
    severity = getattr(args, "severity", None) or "High"
    body = f"""# {args.title or args.cls}

**Class:** `{args.cls}`
**Severity:** {severity}
**Asset:** {asset}
**Status:** draft
**Date:** {_now()}
**In-scope:** yes — listed in scope.md allowlist
**Duplicate check:** not a duplicate / practice lab (update for real programs)

## Summary

(one sentence claim — who can do what to whom)

## Steps to reproduce

```http
GET /path HTTP/1.1
Host: target
```

## Impact

Concrete impact (PII / money / auth bypass). Ownership is not enforced / not intended behavior.

## Impact proof

- [ ] two_accounts
- [ ] control_request
- [ ] diff_evidence
- [ ] attacker_usable_now
- [ ] no_priv_needed
- [ ] scope_confirmed
- [ ] pii_redacted

prove: two_accounts=
prove: control_request=
prove: diff_evidence=
prove: attacker_usable_now=
prove: no_priv_needed=
prove: scope_confirmed=
prove: pii_redacted=

verify: reproducible=
verify: not_intended=
verify: impact_named=
verify: duplicate_checked=
verify: severity_justified=

## Suggested remediation

Enforce object-level authorization on every read/write.

## Notes

"""
    path.write_text(body, encoding="utf-8")
    _say(f"[finding] {path}")
    _say("  fill PoC → boom prove <file> && boom verify <file> → boom report <file>")
    return 0


# ---------------------------------------------------------------------------
# lab — start local practice targets
# ---------------------------------------------------------------------------
def cmd_lab(args: argparse.Namespace) -> int:
    """Start a bundled practice lab (authorized local only)."""
    repo = Path(__file__).resolve().parent.parent
    labs = {
        "idor": repo / "labs" / "idor-lab.py",
    }
    which = (args.name or "idor").lower()
    script = labs.get(which)
    if not script or not script.exists():
        print(f"[error] unknown lab {which!r}. Available: {', '.join(labs)}", file=sys.stderr)
        return 2

    if args.check:
        # health probe only
        import urllib.request
        try:
            with urllib.request.urlopen("http://127.0.0.1:8765/health", timeout=1) as r:
                _say(f"[lab] idor healthy — {r.read().decode()}")
                return 0
        except Exception as e:
            _say(f"[lab] idor not running ({e})")
            _say("  start with: boom lab idor")
            return 1

    env = dict(**{k: v for k, v in __import__("os").environ.items()})
    env["PYTHONUNBUFFERED"] = "1"
    _say(f"[lab] starting {which} → {script}")
    _say("  accounts: alice/alice  bob/bob  admin/admin")
    _say("  then: boom go http://127.0.0.1:8765 --name idor-lab --skip-recon")
    try:
        os_mod = __import__("os")
        os_mod.execv(sys.executable, [sys.executable, str(script)])
    except Exception as e:
        print(f"[error] {e}", file=sys.stderr)
        return 1
    return 0


# ---------------------------------------------------------------------------
# note
# ---------------------------------------------------------------------------
def cmd_note(args: argparse.Namespace) -> int:
    root = Path(args.dir).expanduser() if args.dir else Path.cwd()
    notes = root / "notes.md"
    if not notes.exists():
        notes.write_text(f"# Notes\n\n", encoding="utf-8")
    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    with notes.open("a", encoding="utf-8") as f:
        f.write(f"- [{stamp}] {args.text}\n")
    _say(f"[note] appended to {notes}")
    return 0
