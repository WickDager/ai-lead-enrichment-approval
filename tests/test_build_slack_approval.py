import subprocess
import json
import sys
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"


def test_build_slack_approval_standard():
    input_data = json.dumps([{
        "merged_lead": {
            "name": "Jane Doe",
            "email": "jane@acme.com",
            "company": "Acme Corp",
            "industry": "SaaS",
            "employees": 500
        },
        "score": "high",
        "draft_message": "Hi Jane, would you like to try our product?"
    }])
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "build_slack_approval.py")],
        input=input_data, capture_output=True, text=True
    )
    assert result.returncode == 0
    output = json.loads(result.stdout)
    assert "blocks" in output[0]
    blocks = json.loads(output[0]["blocks"])
    assert len(blocks) == 4
    assert blocks[0]["type"] == "header"
    assert blocks[3]["type"] == "actions"
    assert len(blocks[3]["elements"]) == 2


def test_build_slack_approval_empty_input():
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "build_slack_approval.py")],
        input=json.dumps([]), capture_output=True, text=True
    )
    assert result.returncode != 0


def test_build_slack_approval_fallback_to_item():
    input_data = json.dumps([{
        "name": "John",
        "email": "john@test.com",
        "company": "TestCo"
    }])
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "build_slack_approval.py")],
        input=input_data, capture_output=True, text=True
    )
    assert result.returncode == 0
    output = json.loads(result.stdout)
    blocks = json.loads(output[0]["blocks"])
    assert any("John" in str(b) for b in blocks)
