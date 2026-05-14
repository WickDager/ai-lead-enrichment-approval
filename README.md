# AI-Powered Lead Enrichment & Approval Pipeline

An n8n workflow that automatically enriches new leads, scores them with OpenAI, requests human approval via Slack interactive buttons, and syncs approved leads to Google Sheets + CRM.

AI enriches, scores, and drafts messages for leads, then a Slack approval step syncs them to Google Sheets & CRM. Built with n8n and Python.

## Architecture

```mermaid
flowchart TD
    W[Webhook: New Lead] --> E[HTTP: Enrichment API]
    E --> P1[Python: Merge & Clean]
    P1 --> O[OpenAI: Score + Draft Message]
    O --> P2[Python: Build Slack Block]
    P2 --> S1[Slack: Send Approval Request]
    S1 --> IA[Interactive Webhook: Approval Action]
    IA --> SW{Approved?}
    SW -- Yes --> G[Google Sheets Append]
    G --> CRM[CRM Webhook (Mock)]
    CRM --> S2[Slack: Notify Sales]
    SW -- No --> L[Log Rejection]
    L --> S3[Slack: Notify Requester]
    CRON[Cron: Daily] --> GS[Google Sheets Read] --> P3[Python: Daily Report] --> OUT[Email/Slack Summary]
```

## Features

- **Lead Enrichment** - Calls a third-party API (e.g., Clearbit / mock) to fetch company data
- **AI Scoring & Drafting** - Uses OpenAI to assign a lead score (low/medium/high) and write a personalized outreach message
- **Human Approval** - Sends an interactive Slack message with Approve/Reject buttons
- **Conditional Branching** - Approvals go to Google Sheets + CRM webhook; rejections are logged and notified
- **Error Handling** - Each API node has error triggers; Python scripts validate data
- **Daily Reporting** - A cron job reads the sheet and generates a summary report

## Prerequisites

- **n8n** instance (cloud or self-hosted) with Python nodes enabled
- **Slack App** with `chat:write`, `commands`, and interactive components enabled
- **OpenAI API Key**
- **Google Cloud Service Account** with Sheets API access
- (Optional) **Clearbit API Key** -- the workflow uses a mock by default

## Setup

1. **Clone the repo**

   ```bash
   git clone https://github.com/your-org/ai-lead-enrichment-approval.git
   cd ai-lead-enrichment-approval
   ```

2. **Install Python dependencies** (for local testing)

   ```bash
   pip install -r requirements.txt
   ```

3. **Copy environment variables**

   ```bash
   cp env.example .env
   # Fill in your actual keys
   ```

4. **Import the workflow into n8n**
   - Go to **Workflows -> Import from File**
   - Select `workflows/AI_Lead_Enrichment_Approval.json`
   - After import, update credentials (OpenAI, Slack OAuth2, Google Sheets OAuth2) with your values from `.env`

5. **Configure Slack Interactive Components**
   - In your Slack App settings, set the **Interactivity Request URL** to your n8n webhook URL (`https://your-n8n.com/webhook/...`)
   - The workflow already verifies the request using the signing secret

6. **Activate the workflow** - it will listen for new leads and run the daily cron

## Testing

Send a test lead to the workflow webhook:

```bash
curl -X POST https://your-n8n.com/webhook/lead \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Doe",
    "email": "jane@example.com",
    "company": "Acme Corp",
    "website": "acme.com",
    "message": "Interested in enterprise plan"
  }'
```

You should see an interactive Slack message; click **Approve** to write to Sheets and forward to CRM.

## Repository Contents

```
ai-lead-enrichment-approval/
├── .github/workflows/ci.yml        # CI/CD pipeline
├── scripts/
│   ├── merge_enrich_data.py        # Merge lead + enrichment data
│   ├── build_slack_approval.py     # Build Slack Block Kit message
│   └── daily_lead_report.py        # Generate daily summary report
├── tests/
│   ├── test_merge_enrich_data.py
│   ├── test_build_slack_approval.py
│   └── test_daily_lead_report.py
├── workflows/
│   └── AI_Lead_Enrichment_Approval.json  # n8n workflow
├── mock-stubs/                     # WireMock stubs for local dev
├── .gitignore
├── .pre-commit-config.yaml
├── docker-compose.yml              # Local n8n + mock API
├── env.example
├── requirements.txt
└── README.md
```

## Node Breakdown

| Node                    | Type             | Purpose                                   |
| ----------------------- | ---------------- | ----------------------------------------- |
| New Lead                | Webhook          | Receives lead JSON                        |
| Enrichment              | HTTP Request     | Calls external company lookup             |
| Merge & Clean           | Execute Python   | Calls `merge_enrich_data.py`              |
| Score + Draft           | OpenAI           | Completes prompt to score and draft email |
| Build Slack Msg         | Execute Python   | Calls `build_slack_approval.py`           |
| Send for Approval       | Slack            | Posts interactive message                 |
| Approval Webhook        | Webhook Response | Handles button click from Slack           |
| Switch                  | Switch           | Routes based on `approval_status`         |
| Append to Sheet         | Google Sheets    | Adds row with enriched data               |
| CRM Forward             | HTTP Request     | POST to mock CRM webhook                  |
| Notify Sales            | Slack            | Confirmation message                      |
| Log Rejection           | Function         | Writes to error log                       |
| Notify Requester        | Slack            | Informs original requester                |
| Daily Cron              | Cron             | Triggers every day at 9 AM                |
| Read Sheet              | Google Sheets    | Reads all leads                           |
| Build Report            | Execute Python   | Calls `daily_lead_report.py`              |
| Send Summary            | Slack / Email    | Delivers report                           |

## Error Handling

- Each HTTP node has an **Error Trigger** that sends a Slack alert to an admin channel
- Python scripts validate inputs and raise exceptions if data is missing
- The approval webhook verifies the Slack signature before processing

## Local Development with Docker

```bash
docker-compose up
```

This spins up:
- **n8n** at `http://localhost:5678` (admin/password)
- **WireMock** at `http://localhost:8080` for the enrichment API stub

---

For questions, open an issue or reach out to the team.
