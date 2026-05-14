import subprocess
import json
import sys
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"


def test_merge_enrich_data_standard():
    input_data = json.dumps([
        {"name": "Jane Doe", "company": "Acme Corp", "email": "jane@acme.com"},
        {"company": {"name": "Acme Inc", "category": {"industry": "SaaS"}, "metrics": {"employees": 500}}}
    ])
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "merge_enrich_data.py")],
        input=input_data, capture_output=True, text=True
    )
    assert result.returncode == 0
    output = json.loads(result.stdout)
    assert len(output) == 1
    assert output[0]["industry"] == "SaaS"
    assert output[0]["company"] == "Acme Corp"
    assert output[0]["enriched_company_name"] == "Acme Inc"


def test_merge_enrich_data_missing_enrichment():
    input_data = json.dumps([
        {"name": "John", "company": "TestCo"},
        {}
    ])
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "merge_enrich_data.py")],
        input=input_data, capture_output=True, text=True
    )
    assert result.returncode == 0
    output = json.loads(result.stdout)
    assert output[0]["industry"] == ""
    assert output[0]["employees"] == 0


def test_merge_enrich_data_insufficient_input():
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "merge_enrich_data.py")],
        input=json.dumps([{"name": "Jane"}]), capture_output=True, text=True
    )
    assert result.returncode != 0
