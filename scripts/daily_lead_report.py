"""
n8n Python node script:
Reads Google Sheets data (rows of leads) and creates a summary report.
Expects input: array of row objects from Google Sheets read node.
Outputs a report object (markdown or JSON) for email/Slack.
"""
import json
import sys
from collections import Counter
from datetime import datetime
import os
import requests


def log_error(msg):
    error_webhook = os.environ.get("ERROR_WEBHOOK_URL")
    if error_webhook:
        try:
            requests.post(error_webhook, json={"text": msg})
        except requests.RequestException:
            pass


def main():
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError as e:
        log_error(f"daily_lead_report: Invalid JSON input - {e}")
        print(json.dumps([{"report": "Error: Invalid input data."}]))
        return

    if not data:
        print(json.dumps([{"report": "No leads yet."}]))
        return

    leads = data
    total = len(leads)
    score_counter = Counter()
    status_counter = Counter()
    companies = set()

    for row in leads:
        score = str(row.get("Score", "unknown")).lower()
        status = str(row.get("Status", "unknown")).lower()
        company = row.get("Company")
        score_counter[score] += 1
        status_counter[status] += 1
        if company:
            companies.add(company)

    report = (
        f"_Daily Lead Summary - {datetime.now().strftime('%Y-%m-%d')}_\n\n"
        f"* Total new leads: {total}\n"
        f"* By Score:\n"
        f"  - High: {score_counter.get('high', 0)}\n"
        f"  - Medium: {score_counter.get('medium', 0)}\n"
        f"  - Low: {score_counter.get('low', 0)}\n"
        f"* Status:\n"
        f"  - Approved: {status_counter.get('approved', 0)}\n"
        f"  - Rejected: {status_counter.get('rejected', 0)}\n"
        f"* Unique companies: {len(companies)}\n"
        f"* Top companies: {', '.join(list(companies)[:5])}"
    )

    print(json.dumps([{"report": report}]))


if __name__ == "__main__":
    main()
