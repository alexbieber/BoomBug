"""Tests for pro-hunter workflow helpers."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from boom import config as boom_config  # noqa: E402
from boom import workflow  # noqa: E402


def test_scaffold_creates_pro_engagement(tmp_path, monkeypatch):
    monkeypatch.setenv("BOOM_HUNT_BASE", str(tmp_path))
    # reload defaults pick up env via load()
    cfg = boom_config.load()
    assert cfg["hunt_base"] == str(tmp_path)
    root = workflow._scaffold("acme", "acme.com", "h1:acme", cfg)
    assert (root / "CLAUDE.md").exists()
    assert (root / "scope.md").exists()
    assert (root / "program-memory.json").exists()
    assert (root / "findings").is_dir()
    text = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert "/pro" in text
    assert "--pro" in text


def test_finding_scaffold(tmp_path):
    args = argparse.Namespace(
        dir=str(tmp_path),
        cls="idor",
        title="cart read",
        asset="https://api.t/orders/{id}",
        severity="High",
    )
    assert workflow.cmd_finding(args) == 0
    files = list((tmp_path / "findings").glob("finding-*.md"))
    assert len(files) == 1
    body = files[0].read_text(encoding="utf-8")
    assert "two_accounts" in body
    assert "prove:" in body
    assert "Steps to reproduce" in body
    assert "https://api.t/orders/{id}" in body
    assert "not a duplicate" in body


def test_seed_manifest_forces_lab_url(tmp_path):
    path = tmp_path / "manifest.json"
    workflow._seed_manifest(path, "127.0.0.1", ["http://127.0.0.1:8765/api/orders/201"])
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["seeded"] is True
    assert data["ranked_surface"][0]["url"].endswith("/api/orders/201")


def test_note_append(tmp_path):
    args = argparse.Namespace(dir=str(tmp_path), text="graphql introspection on")
    assert workflow.cmd_note(args) == 0
    assert "graphql introspection on" in (tmp_path / "notes.md").read_text(encoding="utf-8")


def test_cheat_and_doctor_smoke():
    assert workflow.cmd_cheat(argparse.Namespace()) == 0
    # doctor should not crash
    rc = workflow.cmd_doctor(argparse.Namespace())
    assert rc in (0, 1)


def test_config_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("BOOM_CONFIG_DIR", str(tmp_path))
    # reload path constants — patch module paths
    boom_config.CONFIG_DIR = tmp_path
    boom_config.CONFIG_PATH = tmp_path / "config.json"
    path = boom_config.save({"profile": "pro", "reporter": "tester"})
    assert path.exists()
    cfg = boom_config.load()
    assert cfg["profile"] == "pro"
    assert cfg["reporter"] == "tester"
    assert boom_config.is_pro(cfg)
