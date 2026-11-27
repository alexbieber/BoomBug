
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from boom.cli import parse_finding_metadata

def test_bold_meta_asset_and_severity():
    text = """# Title

**Class:** `idor`
**Severity:** High
**Asset:** `http://127.0.0.1:8765/api/orders/{id}`

## Summary
x

## Suggested remediation
Enforce ACL.
"""
    md = parse_finding_metadata(text)
    assert md["severity"] == "High"
    assert "8765" in md["asset"]
    assert "Enforce ACL" in md["remediation"]
