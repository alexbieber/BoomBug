"""Tests for boombug pro-tier gates."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from boom import pro  # noqa: E402


def test_rank_promotes_api_and_kills_cdn(tmp_path: Path):
    manifest = {
        "target": "example.com",
        "ranked_surface": [
            {"host": "cdn.example.com", "priority": "P1", "bug_classes": []},
            {"url": "https://api.example.com/v1/users", "priority": "P2", "bug_classes": ["idor"]},
            {"url": "https://static.example.com/app.js", "priority": "P1", "bug_classes": []},
        ],
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")

    class Args:
        pass

    args = Args()
    args.manifest = str(path)
    args.out = str(path)
    assert pro.cmd_rank(args) == 0
    data = json.loads(path.read_text(encoding="utf-8"))
    by_key = {(r.get("url") or r.get("host")): r["priority"] for r in data["ranked_surface"]}
    assert by_key["https://api.example.com/v1/users"] == "P1"
    assert by_key["cdn.example.com"] == "KILL"
    assert by_key["https://static.example.com/app.js"] == "KILL"


def test_prove_fails_without_differential_evidence(tmp_path: Path):
    finding = tmp_path / "f.md"
    finding.write_text("# Finding\nMaybe an IDOR somehow.\n", encoding="utf-8")
    args = argparse.Namespace(finding=str(finding))
    assert pro.cmd_prove(args) == 2


def test_prove_passes_with_markers(tmp_path: Path):
    finding = tmp_path / "f.md"
    finding.write_text(
        """# IDOR
User A owns order 9. User B requested it via curl https://api.example.com/orders/9
Control request for B's own order returned 200; victim order leaked email.
Diff of response body shows cross-tenant read.
Asset is in-scope per scope.md allowlist.
Evidence redacted cookies and PII.
prove: two_accounts=yes
prove: control_request=yes
prove: diff_evidence=yes
prove: attacker_usable_now=yes
prove: no_priv_needed=yes
prove: scope_confirmed=yes
prove: pii_redacted=yes
""",
        encoding="utf-8",
    )
    args = argparse.Namespace(finding=str(finding))
    assert pro.cmd_prove(args) == 0


def test_governor_rotates_on_streak(tmp_path: Path):
    class Args:
        dir = str(tmp_path)
        endpoint = "https://t/api"
        fingerprint = None
        limit = 3
        reset = False

    # first fingerprint
    Args.fingerprint = "200:10:aaa"
    assert pro.cmd_governor(Args) == 0
    # identical streak
    assert pro.cmd_governor(Args) == 0
    rc = pro.cmd_governor(Args)
    assert rc == 3


def test_coverage_strict_fails_on_untested_p1(tmp_path: Path):
    manifest = {
        "target": "t",
        "ranked_surface": [
            {"url": "https://api.t/x", "priority": "P1", "bug_classes": ["idor"]},
        ],
    }
    mpath = tmp_path / "manifest.json"
    mpath.write_text(json.dumps(manifest), encoding="utf-8")

    class InitArgs:
        dir = str(tmp_path)
        target = "t"
        init_from_manifest = str(mpath)
        mark = None
        status = None
        note = None
        strict = False

    assert pro.cmd_coverage(InitArgs) == 0

    class StrictArgs:
        dir = str(tmp_path)
        target = "t"
        init_from_manifest = None
        mark = None
        status = None
        note = None
        strict = True

    assert pro.cmd_coverage(StrictArgs) == 2
