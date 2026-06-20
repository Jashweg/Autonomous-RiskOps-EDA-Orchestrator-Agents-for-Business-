# Multi-Agent Credit Risk Analysis Workflow (Google ADK & Python)

This project implements a production-ready, secure, multi-agent AI system designed for automated credit risk assessment. It addresses the **"Agents for Business"** track for the Kaggle Capstone, demonstrating how autonomous AI agents can safely interact with enterprise databases using Google's **Agent Development Kit (ADK)** and the **Model Context Protocol (MCP)**.

## Business Value & Use Case
Manual credit risk evaluation is a slow and costly process that often suffers from human bias and delays. This system automates the retrieval and statistical analysis of borrower profiles, outputting a clear, redacted risk report and a predictive AI strategy. 

To make this enterprise-grade, it implements two critical safety layers:
1. **Strict Read-Only Database Queries** at the API protocol level, protecting proprietary databases from malicious injections or corrupting operations.
2. **PII (Personally Identifiable Information) Redaction** at the agent output layer, ensuring that sensitive customer names and ID numbers are completely scrubbed before generating reports, satisfying data privacy compliance (such as GDPR or CCPA).

---

## System Architecture

```mermaid
graph TD
    User([User Request]) --> AgentWorkflow[Agent Workflow Orchestrator]
    AgentWorkflow --> Agent1[Data Engineer Agent]
    Agent1 -->|Generate SQL query| MCPServer[MCP Server Database Bridge]
    MCPServer -->|Strict Read-Only Validation| SQLite[(SQLite DB: financial_records.db)]
    SQLite -->|Raw credit risk data| MCPServer
    MCPServer -->|Raw credit risk data| Agent1
    Agent1 -->|Raw structured records| AgentWorkflow
    AgentWorkflow --> Agent2[Risk Analyst Agent]
    Agent2 -->|Calculate variance, avg, defaults| Skill1[generate_eda_stats skill]
    Agent2 -->|Produce report| Skill2[redact_pii middleware skill]
    Skill2 -->|Redacted Report| User
```

---

## File Structure

```
.
├── Dockerfile               # Containerizes the workflow and SQLite backend
├── README.md                # Project documentation
├── requirements.txt         # Project dependencies (google-adk, mcp, numpy, pandas)
├── financial_records.db     # SQLite database containing dummy credit risk records
├── generate_db.py           # Seeding script to create financial_records.db
├── mcp_server.py            # Custom read-only SQLite MCP server
├── run_workflow.py          # Programmatic runner to run and test the workflow
├── credit_risk_workflow/
│   └── agent.py             # ADK configuration defining agents & workflow
└── skills/
    ├── __init__.py          # Skill module exports
    ├── generate_eda_stats.py# Risk Analyst tool calculating metrics (mean, variance, default rate)
    └── redact_pii.py        # PII scrubbing model-level callback middleware
```

---

## Security Guardrails

### Guardrail 1: Strict Read-Only Validation (MCP Level)
Implemented in `mcp_server.py`, the database query tool cleans comments, normalizes whitespaces, checks that queries start with `SELECT` or `WITH`, and strictly regex-rejects modifying commands containing:
* `DROP`, `UPDATE`, `INSERT`, `ALTER`, `DELETE`, `CREATE`, `REPLACE`, `TRUNCATE`, `MERGE`

### Guardrail 2: PII Redaction (Agent Level)
Implemented in `skills/redact_pii.py`, the `redact_pii_callback` is bound as an `after_model_callback` inside the Risk Analyst agent. It intercepts raw LLM outputs and applies regex matching to scrub out any references to `user_id` or customer names before the text is logged, streamed, or displayed to the user.

---

## Getting Started (Local Run)

### 1. Installation
Install the project dependencies:
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Create a `.env` file in the root directory (or inside `credit_risk_workflow/`) and configure your Google API Key:
```env
GOOGLE_API_KEY=AIzaSy...
```

### 3. Initialize the Database
Generate and seed the mock SQLite database:
```bash
python generate_db.py
```

### 4. Run the Workflow

#### Option A: Programmatic Test
Execute the test query harness, which demonstrates the database query, metric calculations, and PII redaction:
```bash
python run_workflow.py
```

#### Option B: Interactive CLI
Interact with the agent workflow via the ADK command line interface:
```bash
# Set path to include adk executable if needed
adk run credit_risk_workflow "Which clients have a high risk of defaulting?"
```

#### Option C: FastAPI Server with Web UI
Start the local ADK server with a visual web interface to interact with your agents:
```bash
adk api_server --host 0.0.0.0 --port 8080 --with_ui ./credit_risk_workflow
```
Once running, navigate to `http://localhost:8080/ui` in your browser.

---

## Deployment to Google Cloud Run

To package the entire multi-agent system and deploy it as a serverless container on Google Cloud Run:

### 1. Build and Push the Container
Submit the project files to Google Cloud Build (replace `PROJECT_ID` with your Google Cloud Project ID):
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/credit-risk-agent:latest .
```

### 2. Deploy to Cloud Run
Deploy the container to Cloud Run, injecting your Google API Key as an environment variable:
```bash
gcloud run deploy credit-risk-agent \
  --image gcr.io/PROJECT_ID/credit-risk-agent:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="GOOGLE_API_KEY=YOUR_GEMINI_API_KEY"
```

Once deployed, Google Cloud Run will provide a secure HTTPS endpoint where client systems can trigger the multi-agent workflow programmatically.
