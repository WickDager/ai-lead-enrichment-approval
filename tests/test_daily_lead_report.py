import subprocess
import json
import sys
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"


def test_daily_lead_report_with_data():
    input_data = json.dumps([
        {"Name": "Jane", "Company": "Acme", "Score": "high", "Status": "approved"},
        {"Name": "John", "Company": "Beta", "Score": "medium", "Status": "approved"},
        {"Name": "Jill", "Company": "Acme", "Score": "low", "Status": "rejected"},
    ])
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "daily_lead_report.py")],
        input=input_data, capture_output=True, text=True
    )
    assert result.returncode == 0
    output = json.loads(result.stdout)
    report = output[0]["report"]
    assert "Total new leads: 3" in report
    assert "High: 1" in report
    assert "Medium: 1" in report
    assert "Low: 1" in report
    assert "Approved: 2" in report
    assert "Rejected: 1" in report


def test_daily_lead_report_empty():
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "daily_lead_report.py")],
        input=json.dumps([]), capture_output=True, text=True
    )
    assert result.returncode == 0
    output = json.loads(result.stdout)
    assert "No leads yet" in output[0]["report"]
