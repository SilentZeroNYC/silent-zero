from datetime import datetime, timedelta, timezone
from src.models import Identity

DORMANT_DAYS = 90
FINANCE_WRITE_PERMS = {"write:ledger", "edit:ledger"}

def excessive_access(identity: Identity) -> bool:
    if identity.department == "Sales" and FINANCE_WRITE_PERMS & set(identity.permissions):
        return True
    return False

def dormant_account(identity: Identity) -> bool:
    if identity.status != "active" or identity.last_sign_in is None:
        return False
    last = identity.last_sign_in
    if last.tzinfo is None:
        last = last.replace(tzinfo=timezone.utc)
    return last < datetime.now(timezone.utc) - timedelta(days=DORMANT_DAYS)

def mfa_violation(identity: Identity) -> bool:
    return bool(identity.privileged_groups) and not identity.mfa_enabled

def terminated_but_privileged(identity: Identity) -> bool:
    return identity.status == "terminated" and (
        bool(identity.roles) or bool(identity.privileged_groups)
    )

RULES = {
    "excessive_access":       excessive_access,
    "dormant_account":        dormant_account,
    "mfa_missing":            mfa_violation,
    "terminated_with_access": terminated_but_privileged,
}
