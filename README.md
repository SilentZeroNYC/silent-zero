# 🛡️ Silent Zero

**AI + Human Identity Defense Platform**

Silent Zero is an Identity and Access Management (IAM) security operations platform built for Microsoft Entra ID and Okta. It centralizes identity lifecycle management, threat detection, and incident response into a single analyst workflow.

## 🎯 Project Goals

This project demonstrates the core responsibilities of an IT Security & IAM Analyst:
- **Identity Lifecycle Management:** Automated Joiner/Mover/Leaver (JML) workflows.
- **Security Operations:** Detection of identity threats (MFA gaps, dormant accounts, excessive access).
- **Incident Response:** Generation and management of IAM security tickets.
- **Audit & Compliance:** Immutable, timezone-aware audit logging of all analyst actions.

## 🏗️ Architecture

<pre>
[ Entra ID ]  [ Okta ]  [ Mock JSON ]
      │           │            │
      └───────────┼────────────┘
                  ▼
        [ Provider Connectors ]  (Python, MSAL, REST APIs)
                  ▼
          [ FastAPI Engine ]     (PostgreSQL, SQLAlchemy)
      ┌───────────┼────────────┐
      ▼           ▼            ▼
  [ Workflows ] [ Detections ] [ Audit Logs ]
      │           │
      └───────────┼────────────┘
                  ▼
         [ Streamlit Dashboard ] (Human-in-the-loop)
</pre>

## ✨ Features

### 1. Identity Operations (API)
- **Joiner Workflow:** `POST /workflows/joiner` — Simulates provisioning and logs the approval.
- **Leaver Workflow:** `POST /workflows/leaver` — Simulates deprovisioning and logs execution.
- **Audit Trail:** `GET /audit` — Returns a timezone-aware (`UTC`) record of all lifecycle actions.

### 2. Threat Detection & Response (API + UI)
- **Detection Engine:** Continuously scans identities against access policies.
    - *Excessive Access:* Users with cross-department write permissions.
    - *Dormant Accounts:* Active users with no sign-in for 90+ days.
    - *MFA Gaps:* Privileged users without MFA enabled.
    - *Terminated Access:* Terminated employees still holding roles.
- **Ticket Queue:** Idempotently generates tickets for violations. Analysts can transition tickets from `open` → `investigating` → `closed`.

## 🔒 Live vs. Mock Providers

**Honesty Note:** This platform is built to integrate with live **Microsoft Entra ID** and **Okta** tenants. 

- **Live Mode:** The Entra connector uses MSAL client-credentials flow with `User.Read.All` (Application permission). The Okta connector uses a read-only `SSWS` API token. Both pull live data directly from the tenant APIs.
- **Mock Mode:** For demonstration and local development without tenant access, the platform includes a `MockProvider` that loads 20 simulated identities with deliberately injected security violations. 
- *To run in mock mode, ensure `PROVIDER_MODE=mock` in your `.env` file.*

## 🚀 Quickstart

### Prerequisites
- Docker & Docker Compose
- Python 3.10+ 
- (Optional) Entra ID & Okta credentials

### Installation

1. **Clone the repo:**
    git clone https://github.com/SilentZeroNYC/silent-zero.git
    cd silent-zero

2. **Set up environment variables:**
    cp .env.example .env
    *(Edit `.env` to add live tenant credentials if desired. Leave as `PROVIDER_MODE=mock` to use simulated data).*

3. **Start the API & Database (Docker):**
    docker compose up --build -d

4. **Start the Analyst Dashboard:**
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt streamlit
    streamlit run ui/app.py

5. **Access the Dashboard:**
    - Open `http://localhost:8501` in your browser.
    - Click **"▶ Run detections"** in the sidebar to populate the ticket queue.

## 🛠️ Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy
- **Database:** PostgreSQL (Dockerized)
- **Frontend:** Streamlit
- **Identity APIs:** Microsoft Graph (MSAL), Okta REST API
- **Testing:** Pytest, GitHub Actions

## 🗺️ Roadmap (Future Enhancements)
- [ ] **Alembic Migrations:** Replace `create_all()` with versioned schema migrations.
- [ ] **AI Investigation:** Integrate local LLM (Ollama) to summarize ticket context for analysts.
- [ ] **SCIM 2.0:** Add automated user provisioning via SCIM.
- [ ] **Access Reviews:** Build periodic certification campaigns.

---
*Built as a portfolio project to demonstrate IAM automation, security operations, and API integration.*
