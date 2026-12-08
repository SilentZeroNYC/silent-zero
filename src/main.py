from fastapi import FastAPI
from pydantic import BaseModel
from src.db import SessionLocal, AuditEvent

app = FastAPI(title="Silent Zero Lifecycle API")

class JoinerRequest(BaseModel):
    display_name: str
    department: str
    job_title: str
    provider: str = "mock"

class WorkflowResponse(BaseModel):
    status: str
    audit_id: str

def _audit(action, target, provider, detail):
    db = SessionLocal()
    ev = AuditEvent(actor="analyst@example.com", action=action,
                    target_identity=target, provider=provider, detail=detail)
    db.add(ev); db.commit(); db.refresh(ev); ev_id = ev.id; db.close()
    return ev_id

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/workflows/joiner", response_model=WorkflowResponse)
def joiner(req: JoinerRequest):
    audit_id = _audit("joiner_approved", req.display_name, req.provider,
                      f"{req.department} / {req.job_title}")
    return {"status": "recorded", "audit_id": audit_id}

@app.post("/workflows/leaver", response_model=WorkflowResponse)
def leaver(display_name: str, provider: str = "mock"):
    audit_id = _audit("leaver_executed", display_name, provider, "deprovisioned")
    return {"status": "recorded", "audit_id": audit_id}

@app.get("/audit")
def list_audit():
    db = SessionLocal()
    rows = db.query(AuditEvent).order_by(AuditEvent.timestamp.desc()).all()
    out = [{"id": r.id, "ts": r.timestamp.isoformat(), "action": r.action,
            "target": r.target_identity, "provider": r.provider,
            "detail": r.detail} for r in rows]
    db.close()
    return out
