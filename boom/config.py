"""boombug operator config — profiles for junior vs pro workflows."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

CONFIG_DIR = Path(os.environ.get("BOOM_CONFIG_DIR", Path.home() / ".config" / "boombug"))
CONFIG_PATH = CONFIG_DIR / "config.json"

DEFAULTS: dict[str, Any] = {
    "profile": "pro",
    "hunt_base": str(Path.home() / "Targets"),
    "terse": True,
    "skip_mode_question": True,
    "default_engagement": "wapt",
    "default_box": "greybox",
    "autopilot": "yolo",
    "prove_verify_required": True,
    "coverage_strict_before_report": True,
    "burp_proxy": "http://127.0.0.1:8080",
    "prefer_burp": True,
    "reporter": "",
}


def load() -> dict[str, Any]:
    cfg = dict(DEFAULTS)
    env_profile = os.environ.get("BOOM_PROFILE")
    if env_profile:
        cfg["profile"] = env_profile.strip().lower()
    if CONFIG_PATH.exists():
        try:
            disk = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(disk, dict):
                cfg.update({k: v for k, v in disk.items() if v is not None})
        except Exception:
            pass
    # env overrides
    if os.environ.get("BOOM_HUNT_BASE"):
        cfg["hunt_base"] = os.environ["BOOM_HUNT_BASE"]
    if os.environ.get("HUNT_BASE"):
        cfg["hunt_base"] = os.environ["HUNT_BASE"]
    if os.environ.get("BOOM_REPORTER"):
        cfg["reporter"] = os.environ["BOOM_REPORTER"]
    if os.environ.get("BOOM_BURP_PROXY"):
        cfg["burp_proxy"] = os.environ["BOOM_BURP_PROXY"]
        cfg["prefer_burp"] = True
    # junior profile flips ceremony back on
    if cfg.get("profile") == "junior":
        cfg["terse"] = False
        cfg["skip_mode_question"] = False
        cfg["autopilot"] = "paranoid"
    return cfg


def save(updates: dict[str, Any]) -> Path:
    cfg = load()
    cfg.update(updates)
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return CONFIG_PATH


def is_pro(cfg: dict[str, Any] | None = None) -> bool:
    c = cfg or load()
    return str(c.get("profile", "pro")).lower() in {"pro", "expert", "senior"}
