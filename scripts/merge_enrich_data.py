"""
n8n Python node script:
Merges lead input with enrichment API response.
Expects input items: [lead_data_item, enrichment_response_item]
Outputs a single merged object.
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
        log_error(f"merge_enrich_data: Invalid JSON input - {e}")
        raise ValueError(f"Invalid JSON input: {e}")

    if len(data) < 2:
        log_error("merge_enrich_data: Expected at least 2 input items")
        raise ValueError("Expected at least 2 input items: lead and enrichment response")

    lead = data[0]
    enrichment = data[1]

    merged = {
        "name": lead.get("name"),
        "email": lead.get("email"),
        "company": lead.get("company"),
        "website": lead.get("website"),
        "message": lead.get("message"),
        "enriched_company_name": enrichment.get("company", {}).get("name", ""),
        "industry": enrichment.get("company", {}).get("category", {}).get("industry", ""),
        "employees": enrichment.get("company", {}).get("metrics", {}).get("employees", 0),
        "revenue": enrichment.get("company", {}).get("metrics", {}).get("estimatedAnnualRevenue", "Unknown"),
        "linkedin": enrichment.get("company", {}).get("linkedin", {}).get("handle", ""),
        "twitter": enrichment.get("company", {}).get("twitter", {}).get("handle", ""),
        "enrichment_source": "Clearbit",
    }

    print(json.dumps([merged]))


if __name__ == "__main__":
    main()
