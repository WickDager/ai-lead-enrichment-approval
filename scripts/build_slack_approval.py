"""
n8n Python node script:
Takes merged lead data + OpenAI output and constructs a Slack Block Kit interactive message.
Expects input item with fields: merged_lead, score, draft_message, etc.
"""
import json
import sys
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
        log_error(f"build_slack_approval: Invalid JSON input - {e}")
        raise ValueError(f"Invalid JSON input: {e}")

    if not data:
        log_error("build_slack_approval: No input provided")
        raise ValueError("No input provided")

    item = data[0]

    lead = item.get("merged_lead") or item
    score = item.get("score", "N/A")
    draft_msg = item.get("draft_message", "No message generated")

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": "New Lead Requires Approval"},
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Name:* {lead.get('name', '')}"},
                {"type": "mrkdwn", "text": f"*Email:* {lead.get('email', '')}"},
                {"type": "mrkdwn", "text": f"*Company:* {lead.get('company', '')}"},
                {"type": "mrkdwn", "text": f"*Industry:* {lead.get('industry', 'N/A')}"},
                {"type": "mrkdwn", "text": f"*Employees:* {lead.get('employees', 'N/A')}"},
                {"type": "mrkdwn", "text": f"*Score:* {score}"},
            ],
        },
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"*Draft Message:*\n{draft_msg}"},
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Approve"},
                    "style": "primary",
                    "value": json.dumps({"action": "approve", "lead_id": lead.get("email")}),
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Reject"},
                    "style": "danger",
                    "value": json.dumps({"action": "reject", "lead_id": lead.get("email")}),
                },
            ],
        },
    ]

    output = {"blocks": json.dumps(blocks)}
    print(json.dumps([output]))


if __name__ == "__main__":
    main()
