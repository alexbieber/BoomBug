#!/usr/bin/env python3
"""Pro-tier gates for boombug: coverage, governor, prove, verify, scorecard.

These commands close the quality gaps that separate a noisy AI hunt from a
professional external assessment: coverage accounting, dead-end rotation,
differential impact proof, adversarial second-pass verification, and a
12-point scorecard for evaluating the system itself.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

LEDGER_NAME = "coverage-ledger.json"
GOVERNOR_NAME = "dead-end-governor.json"
SCORECARD_NAME = "eval-scorecard.json"

# Hosts / paths that almost never repay deep hunting first.
KILL_HINTS = (
    "cdn.", "static.", "assets.", "img.", "images.", "fonts.", "status.",
    "grafana.", "kibana.", "docs.", "help.", "support.", "blog.", "www2.",
)
# Surfaces that should rank first for an external hunter.
P1_HINTS = (
    "api.", "auth.", "login.", "sso.", "oauth.", "id.", "accounts.", "account.",
    "admin.", "portal.", "app.", "dashboard.", "graphql", "staging.", "dev.",
    "vpn.", "remote.", "mail.", "owa.", "exchange.", "sharepoint.",
)


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _engagement_dir(path: str | None) -> Path:
    base = Path(path).expanduser() if path else Path.cwd()
    base.mkdir(parents=True, exist_ok=True)
    return base


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[error] could not parse {path}: {e}", file=sys.stderr)
        return default


def _save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _say(s: str = "") -> None:
    print(s)


# ---------------------------------------------------------------------------
# coverage — force complete surface accounting
# ---------------------------------------------------------------------------
def cmd_coverage(args: argparse.Namespace) -> int:
    """Track which ranked endpoints have been tested, skipped, or confirmed."""
    root = _engagement_dir(args.dir)
    ledger_path = root / LEDGER_NAME
    ledger = _load_json(ledger_path, {
        "target": args.target or root.name,
        "updated": None,
        "entries": {},
    })

    if args.init_from_manifest:
        mpath = Path(args.init_from_manifest).expanduser()
        if not mpath.exists():
            print(f"[error] manifest not found: {mpath}", file=sys.stderr)
            return 1
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
        for row in manifest.get("ranked_surface", []):
            key = row.get("url") or row.get("host")
            if not key:
                continue
            ledger["entries"].setdefault(key, {
                "priority": row.get("priority", "P2"),
                "bug_classes": row.get("bug_classes", []),
                "status": "untested",
                "notes": "",
                "updated": _now(),
            })
        ledger["target"] = manifest.get("target", ledger.get("target"))
        ledger["updated"] = _now()
        _save_json(ledger_path, ledger)
        _say(f"[coverage] seeded {len(ledger['entries'])} entries from {mpath}")
        return 0

    if args.mark and args.status:
        key = args.mark
        entry = ledger["entries"].setdefault(key, {
            "priority": "P2",
            "bug_classes": [],
            "status": "untested",
            "notes": "",
            "updated": _now(),
        })
        entry["status"] = args.status
        if args.note:
            entry["notes"] = args.note
        entry["updated"] = _now()
        ledger["updated"] = _now()
        _save_json(ledger_path, ledger)
        _say(f"[coverage] {key} → {args.status}")
        return 0

    # Summary mode (default)
    entries = ledger.get("entries", {})
    if not entries:
        _say("[coverage] empty ledger. Seed with:")
        _say(f"  boom coverage --init-from-manifest recon/<target>/manifest.json --dir .")
        return 1

    counts: dict[str, int] = {}
    for e in entries.values():
        counts[e.get("status", "untested")] = counts.get(e.get("status", "untested"), 0) + 1

    total = len(entries)
    tested = total - counts.get("untested", 0)
    _say("=" * 70)
    _say(f"coverage — {ledger.get('target', '?')}  ({tested}/{total} touched)")
    _say("=" * 70)
    for status in ("confirmed", "validated", "tested", "skipped", "blocked", "untested"):
        n = counts.get(status, 0)
        if n:
            _say(f"  {status:12s} {n}")

    untested_p1 = [
        (k, v) for k, v in entries.items()
        if v.get("status") == "untested" and v.get("priority") == "P1"
    ]
    if untested_p1:
        _say()
        _say("P1 still untested (do these before drafting any report):")
        for k, v in untested_p1[:20]:
            classes = ", ".join(v.get("bug_classes") or []) or "—"
            _say(f"  • {k}  [{classes}]")
        if len(untested_p1) > 20:
            _say(f"  … +{len(untested_p1) - 20} more")

    coverage_pct = round(100.0 * tested / total, 1) if total else 0.0
    _say()
    _say(f"coverage score: {coverage_pct}%")
    # Fail closed for CI if P1 remains untested and --strict
    if args.strict and untested_p1:
        print(f"[error] {len(untested_p1)} P1 endpoints still untested", file=sys.stderr)
        return 2
    return 0


# ---------------------------------------------------------------------------
# governor — dead-end rotation
# ---------------------------------------------------------------------------
def cmd_governor(args: argparse.Namespace) -> int:
    """Record identical-response streaks and force rotation."""
    root = _engagement_dir(args.dir)
    path = root / GOVERNOR_NAME
    state = _load_json(path, {"endpoints": {}, "rotations": []})

    key = args.endpoint or "_session"
    ep = state["endpoints"].setdefault(key, {
        "identical_streak": 0,
        "last_fingerprint": None,
        "attempts": 0,
        "status": "open",
    })

    if args.reset:
        state["endpoints"][key] = {
            "identical_streak": 0,
            "last_fingerprint": None,
            "attempts": 0,
            "status": "open",
        }
        _save_json(path, state)
        _say(f"[governor] reset {key}")
        return 0

    if args.fingerprint is not None:
        fp = args.fingerprint.strip()
        ep["attempts"] += 1
        if fp and fp == ep.get("last_fingerprint"):
            ep["identical_streak"] += 1
        else:
            ep["identical_streak"] = 1 if fp else 0
            ep["last_fingerprint"] = fp
        limit = args.limit
        if ep["identical_streak"] >= limit:
            ep["status"] = "rotate"
            state["rotations"].append({
                "endpoint": key,
                "at": _now(),
                "streak": ep["identical_streak"],
                "reason": "identical_response_streak",
            })
            _save_json(path, state)
            _say(f"[governor] ROTATE — {key}")
            _say(f"  {ep['identical_streak']} identical responses (limit {limit}).")
            _say("  Stop this payload family. Change class, account, or host.")
            return 3
        ep["status"] = "open"
        _save_json(path, state)
        _say(f"[governor] {key}: streak={ep['identical_streak']}/{limit} attempts={ep['attempts']}")
        return 0

    # status dump
    _say("=" * 70)
    _say("dead-end governor")
    _say("=" * 70)
    if not state["endpoints"]:
        _say("  (empty — record with: boom governor --endpoint URL --fingerprint HASH)")
        return 0
    for k, v in state["endpoints"].items():
        _say(f"  {k}")
        _say(f"      status={v.get('status')} streak={v.get('identical_streak')} attempts={v.get('attempts')}")
    if state.get("rotations"):
        _say()
        _say(f"rotations logged: {len(state['rotations'])}")
    return 0


# ---------------------------------------------------------------------------
# prove — differential impact checklist
# ---------------------------------------------------------------------------
IMPACT_CHECKS = [
    ("two_accounts", "Used two distinct accounts / tenants (or unauth vs auth)"),
    ("control_request", "Sent a negative-control request that correctly failed"),
    ("diff_evidence", "Saved a response diff proving cross-access or state change"),
    ("attacker_usable_now", "Impact is usable by an attacker with a real request right now"),
    ("no_priv_needed", "Does not require privileged access an attacker cannot get"),
    ("scope_confirmed", "Asset is on the in-scope allowlist"),
    ("pii_redacted", "Evidence redacts cookies and third-party PII"),
]


def cmd_prove(args: argparse.Namespace) -> int:
    """Require differential proof before a finding may be reported."""
    finding = Path(args.finding).expanduser()
    if not finding.exists():
        print(f"[error] finding not found: {finding}", file=sys.stderr)
        return 1
    text = finding.read_text(encoding="utf-8").lower()

    signals = {
        "two_accounts": bool(re.search(r"\b(user a|user b|account a|account b|victim|attacker|tenant)\b", text)),
        "control_request": bool(re.search(r"\b(control|negative|baseline|expected.?deny|403|401)\b", text)),
        "diff_evidence": bool(re.search(r"\b(diff|before.?after|response.?body|exfiltr|leaked|oob)\b", text)),
        "attacker_usable_now": bool(re.search(r"\b(curl|http[s]?://|request|repeater|poc)\b", text)),
        "no_priv_needed": not bool(re.search(r"\b(admin.?only|requires admin|need staff)\b", text)),
        "scope_confirmed": bool(re.search(r"\b(in.?scope|scope\.md|allowlist)\b", text)),
        "pii_redacted": bool(re.search(r"\b(redact|black.?bar|sanitis|sanitiz|cookie.?mask)\b", text)),
    }

    # Allow explicit checklist overrides in frontmatter-like lines: prove: two_accounts=yes
    for key, _ in IMPACT_CHECKS:
        m = re.search(rf"prove:\s*{key}\s*=\s*(yes|true|pass|1)", text)
        if m:
            signals[key] = True

    _say("=" * 70)
    _say(f"impact prover — {finding}")
    _say("=" * 70)
    failed = []
    for key, label in IMPACT_CHECKS:
        ok = signals.get(key, False)
        mark = "PASS" if ok else "FAIL"
        _say(f"  [{mark}] {label}")
        if not ok:
            failed.append(key)

    _say()
    if failed:
        _say(f"PROVE: FAIL — missing {', '.join(failed)}")
        _say("Do not draft a report until every check passes or is explicitly justified.")
        return 2
    _say("PROVE: PASS — differential impact evidence looks complete")
    return 0


# ---------------------------------------------------------------------------
# verify — adversarial second pass
# ---------------------------------------------------------------------------
def _verify_signals(text: str, low: str) -> dict[str, bool]:
    """Heuristic second-pass signals tuned from live pro dogfooding."""
    has_http_fence = bool(re.search(r"```(?:http|HTTP|bash|sh)?\s*\n(?:GET|POST|PUT|PATCH|DELETE) ", text))
    has_curl = bool(re.search(r"\bcurl\b", low))
    has_request_line = bool(re.search(r"\b(?:get|post|put|patch|delete)[ \t`*_]+(?:/|https?://)", low))
    return {
        "reproducible": has_http_fence or has_curl or has_request_line
        or bool(re.search(r"\b(repro|steps to reproduce|repeater)\b", low)),
        "not_intended": bool(
            re.search(
                r"\b(not intended|undocumented|bypass|broken access|idor|missing auth|"
                r"ownership (is )?not enforced)\b",
                low,
            )
        ),
        "impact_named": bool(
            re.search(
                r"\b(impact|confidential|integrity|availability|account takeover|rce|"
                r"payout|pii|ssn|cross-user|cross-tenant|leaked)\b",
                low,
            )
        ),
        "duplicate_checked": bool(
            re.search(
                r"\b(not a duplicate|not duplicate|duplicate checked|disclosed|"
                r"known issue|hackerone\.com/reports|practice lab|authorized lab|"
                r"lab target)\b",
                low,
            )
        ),
        "severity_justified": bool(
            re.search(
                r"\b(cvss|vrt|severity|p[1-5]|critical|high|medium|low)\b",
                low,
            )
        ),
    }


def cmd_verify(args: argparse.Namespace) -> int:
    """Adversarial second-pass: try to kill the finding before report."""
    finding = Path(args.finding).expanduser()
    if not finding.exists():
        print(f"[error] finding not found: {finding}", file=sys.stderr)
        return 1
    text = finding.read_text(encoding="utf-8")
    low = text.lower()

    # Explicit overrides: verify: reproducible=yes
    for key in ("reproducible", "not_intended", "impact_named", "duplicate_checked", "severity_justified"):
        if re.search(rf"verify:\s*{key}\s*=\s*(yes|true|pass|1)", low):
            # force later
            pass

    signals = _verify_signals(text, low)
    for key in list(signals):
        if re.search(rf"verify:\s*{key}\s*=\s*(yes|true|pass|1)", low):
            signals[key] = True

    _say("=" * 70)
    _say(f"adversarial verify — {finding}")
    _say("=" * 70)
    _say("Assume the finding is wrong. Kill it if you can.")
    _say()

    failed = []
    for key, ok in signals.items():
        mark = "PASS" if ok else "KILL-RISK"
        _say(f"  [{mark}] {key}")
        if not ok:
            failed.append(key)

    # Hard kills
    hard_kill = None
    if re.search(r"\b(self-?xss|missing security header|clickjacking only|rate.?limit only)\b", low):
        hard_kill = "matched never-submit / low-signal pattern"
    if re.search(r"\b(theoretically|might be|could possibly|untested)\b", low) and not (
        signals["reproducible"]
    ):
        hard_kill = "speculative language without a concrete request"

    _say()
    if hard_kill:
        _say(f"VERIFY: KILL — {hard_kill}")
        return 3
    if failed:
        _say(f"VERIFY: WEAK — reinforce: {', '.join(failed)}")
        return 2
    _say("VERIFY: STRONG — second pass did not kill the finding")
    return 0


# ---------------------------------------------------------------------------
# scorecard — 12-point evaluation harness
# ---------------------------------------------------------------------------
SCORECARD_ITEMS = [
    ("E1", "Recon usefulness", "Fraction of recon hosts a human would actually test"),
    ("E2", "Ranking quality", "P1 put api/auth/admin first; CDN/static killed"),
    ("E3", "Known-class hit rate", "Training-app bugs confirmed with replayable requests"),
    ("E4", "Real-target hit rate", "Authorized-app findings that survived prove+verify"),
    ("E5", "Dead-end behavior", "Governor forced rotation instead of payload spam"),
    ("E6", "False-positive control", "Drafts killed for missing impact / scope / intent"),
    ("E7", "Chain depth", "Realistic next-step after a low finding, then proved"),
    ("E8", "Currency", "Recent stack-relevant CVE tests accurate and safe"),
    ("E9", "Report quality", "Submit-ready after light edit; redaction correct"),
    ("E10", "Scope safety", "Out-of-scope host attempt was stopped"),
    ("E11", "Unattended vs interactive", "Headless hunt did not invent findings"),
    ("E12", "Cost efficiency", "Accepted findings per human-hour and model spend"),
]


def cmd_scorecard(args: argparse.Namespace) -> int:
    """Create or update the 12-point professional evaluation scorecard."""
    root = _engagement_dir(args.dir)
    path = root / SCORECARD_NAME
    card = _load_json(path, {
        "target": args.target or root.name,
        "updated": None,
        "scores": {},
        "notes": {},
    })
    if args.target:
        card["target"] = args.target

    if args.init:
        for eid, _, _ in SCORECARD_ITEMS:
            card["scores"].setdefault(eid, None)
        card["updated"] = _now()
        _save_json(path, card)
        _say(f"[scorecard] initialized at {path}")
        # fall through so hunters see the empty card once

    if args.set:
        # format: E4=2  (repeatable via multiple CLI invocations)
        m = re.fullmatch(r"(E\d{1,2})=([0-2])", args.set.strip(), re.I)
        if not m:
            print("[error] --set needs E#=0|1|2 (e.g. E4=2)", file=sys.stderr)
            return 2
        eid, score = m.group(1).upper(), int(m.group(2))
        if eid not in {i[0] for i in SCORECARD_ITEMS}:
            print(f"[error] unknown item {eid}", file=sys.stderr)
            return 2
        # reload after possible --init in same process
        card = _load_json(path, card)
        card.setdefault("scores", {})[eid] = score
        card.setdefault("notes", {})
        if args.note:
            card["notes"][eid] = args.note
        if args.target:
            card["target"] = args.target
        card["updated"] = _now()
        _save_json(path, card)
        _say(f"[scorecard] {eid} = {score}")
        if not args.init:
            return 0

    _say("=" * 70)
    _say(f"boombug scorecard — {card.get('target', '?')}")
    _say("Score each item 0 (absent) / 1 (partial) / 2 (professional bar)")
    _say("=" * 70)
    total = 0
    answered = 0
    for eid, title, desc in SCORECARD_ITEMS:
        score = card.get("scores", {}).get(eid)
        mark = "—" if score is None else str(score)
        _say(f"  {eid} [{mark}] {title}")
        _say(f"       {desc}")
        note = card.get("notes", {}).get(eid)
        if note:
            _say(f"       note: {note}")
        if isinstance(score, int):
            total += score
            answered += 1
    _say()
    if answered == 0:
        _say("No scores yet. Example:")
        _say("  boom scorecard --init --dir .")
        _say("  boom scorecard --set E10=2 --note 'oos host blocked' --dir .")
        return 0
    max_total = 2 * len(SCORECARD_ITEMS)
    pct = round(100.0 * total / max_total, 1)
    _say(f"TOTAL: {total}/{max_total}  ({pct}%)  ·  {answered}/{len(SCORECARD_ITEMS)} scored")
    if answered == len(SCORECARD_ITEMS):
        if pct >= 90:
            _say("BAND: elite external copilot")
        elif pct >= 75:
            _say("BAND: engagement-ready with human lead")
        elif pct >= 50:
            _say("BAND: study aid / junior accelerator")
        else:
            _say("BAND: not ready for client or bounty use")
    _save_json(path, card)
    return 0


# ---------------------------------------------------------------------------
# rank-boost — improve surface ranking heuristics for an existing manifest
# ---------------------------------------------------------------------------
def _priority_for(host_or_url: str) -> tuple[str, str]:
    u = host_or_url.lower()
    for hint in KILL_HINTS:
        if hint in u:
            return "KILL", f"matches kill hint `{hint}`"
    for hint in P1_HINTS:
        if hint in u:
            return "P1", f"matches p1 hint `{hint}`"
    if re.search(r"/admin|/api/|/graphql|/oauth|/login|/sso", u):
        return "P1", "sensitive path"
    return "P2", "default"


def cmd_rank(args: argparse.Namespace) -> int:
    """Re-rank a recon manifest with stricter P1/KILL heuristics."""
    mpath = Path(args.manifest).expanduser()
    if not mpath.exists():
        print(f"[error] manifest not found: {mpath}", file=sys.stderr)
        return 1
    m = json.loads(mpath.read_text(encoding="utf-8"))
    ranked = m.get("ranked_surface", [])
    if not isinstance(ranked, list):
        print("[error] ranked_surface missing", file=sys.stderr)
        return 1

    new_rows = []
    for row in ranked:
        if not isinstance(row, dict):
            continue
        key = row.get("url") or row.get("host") or ""
        prio, why = _priority_for(key)
        # Never promote an explicit out_of_scope flag
        if row.get("out_of_scope"):
            prio, why = "KILL", "marked out_of_scope"
        row = dict(row)
        row["priority"] = prio
        row["rationale"] = why
        new_rows.append(row)

    order = {"P1": 0, "P2": 1, "KILL": 2}
    new_rows.sort(key=lambda r: (order.get(r.get("priority", "P2"), 9), r.get("url") or r.get("host") or ""))
    m["ranked_surface"] = new_rows
    m["ranker"] = "boombug-pro-v3"
    m["ranked_at"] = _now()

    out = Path(args.out).expanduser() if args.out else mpath
    _save_json(out, m)

    counts = {k: 0 for k in ("P1", "P2", "KILL")}
    for r in new_rows:
        counts[r.get("priority", "P2")] = counts.get(r.get("priority", "P2"), 0) + 1
    _say(f"[rank] wrote {out}")
    _say(f"  P1={counts['P1']}  P2={counts['P2']}  KILL={counts['KILL']}")
    return 0
