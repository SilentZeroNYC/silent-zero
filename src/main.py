from fastapi import FastAPI
from pydantic import BaseModel
from src.db import SessionLocal, AuditEvent, Ticket
from src.detect import run_detections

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


@app.post("/detections/run")
def detections_run():
    """Run all detection rules against the active provider (PROVIDER_MODE)."""
    return run_detections()


@app.get("/tickets")
def list_tickets(status: str | None = None):
    db = SessionLocal()
    q = db.query(Ticket).order_by(Ticket.created_at.desc())
    if status:
        q = q.filter(Ticket.status == status)
    rows = q.all()
    out = [
        {
            "id": r.id,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "type": r.detection_type,
            "identity": r.identity_id,
            "name": r.identity_name,
            "provider": r.provider,
            "status": r.status,
            "summary": r.summary,
        }
        for r in rows
    ]
    db.close()
    return out


@app.post("/tickets/{tid}/investigate")
def investigate(tid: str):
    db = SessionLocal()
    t = db.query(Ticket).filter_by(id=tid).first()
    if not t:
        db.close()
        return {"error": "ticket not found"}
    t.status = "investigating"
    db.commit()
    db.close()
    return {"id": tid, "status": "investigating"}


@app.post("/tickets/{tid}/close")
def close(tid: str):
    db = SessionLocal()
    t = db.query(Ticket).filter_by(id=tid).first()
    if not t:
        db.close()
        return {"error": "ticket not found"}
    t.status = "closed"
    db.commit()
    db.close()
    return {"id": tid, "status": "closed"}
