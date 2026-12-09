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

```text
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
