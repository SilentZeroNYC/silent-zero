from src import policies
from src.connectors import get_provider
from src.db import SessionLocal, Ticket


def run_detections() -> dict:
    db = SessionLocal()
    provider = get_provider()
    scanned = 0
    opened = 0
    try:
        for ident in provider.list_identities():
            scanned += 1
            for rule_name, rule in policies.RULES.items():
                if not rule(ident):
                    continue
                existing = (
                    db.query(Ticket)
                    .filter_by(
                        detection_type=rule_name,
                        identity_id=ident.id,
                        status="open",
                    )
                    .first()
                )
                if existing:
                    continue
                db.add(Ticket(
                    detection_type=rule_name,
                    identity_id=ident.id,
                    identity_name=ident.display_name,
                    provider=provider.name,
                    summary=f"{rule_name}: {ident.display_name} ({ident.department})",
                ))
                opened += 1
        db.commit()
    finally:
        db.close()
    return {"provider": provider.name, "scanned": scanned, "opened": opened}
