from src.models import Identity
from src.policies import (
    excessive_access, dormant_account,
    mfa_violation, terminated_but_privileged,
)

def make(**kw):
    base = dict(
        id="t-1", display_name="T", email="t@example.com",
        department="Sales", job_title="AE",
        roles=[], permissions=[], status="active",
        last_sign_in=None, mfa_enabled=True, privileged_groups=[],
    )
    base.update(kw)
    return Identity(**base)

def test_sales_with_finance_write_flags():
    assert excessive_access(make(permissions=["write:ledger"])) is True

def test_sales_with_finance_read_is_ok():
    assert excessive_access(make(permissions=["read:ledger"])) is False

def test_dormant():
    assert dormant_account(make(last_sign_in="2025-01-01T00:00:00Z")) is True

def test_privileged_without_mfa():
    assert mfa_violation(make(privileged_groups=["Domain Admins"], mfa_enabled=False)) is True

def test_terminated_with_roles():
    assert terminated_but_privileged(make(status="terminated", roles=["X"])) is True
