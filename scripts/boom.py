#!/usr/bin/env python3
"""Thin shim — run the boom CLI from a clone without installing.

Kept for backward compatibility with `scripts/boom.py <cmd>` and the existing
symlink instructions. The implementation now lives in `boom/cli.py`, which is also
the pip console-script entry point (`boom`). See docs/boom-cli.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from boom.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
