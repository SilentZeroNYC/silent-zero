"""Generates data/employees.json with 20 identities and deliberate violations."""
import json
from pathlib import Path
from datetime import datetime, timedelta, timezone

NOW = datetime.now(timezone.utc)

def days_ago(n):
    return (NOW - timedelta(days=n)).isoformat().replace("+00:00", "Z")

identities = []

departments = ["Finance", "Sales", "Engineering", "HR", "Marketing"]
titles = {
    "Finance":     ("Financial Analyst", ["Finance-Read", "Reporting-Export"], ["read:ledger", "export:reports"]),
    "Sales":       ("Account Executive", ["Sales-Edit"],                       ["edit:deals", "read:customers"]),
    "Engineering": ("Software Engineer", ["Eng-Edit"],                         ["edit:code", "read:pipelines"]),
    "HR":          ("HR Specialist",     ["HR-Read"],                          ["read:personnel"]),
    "Marketing":   ("Marketing Manager", ["Mkt-Edit"],                         ["edit:campaigns"]),
}

for i in range(10):
    dept = departments[i % 5]
    title, roles, perms = titles[dept]
    identities.append({
        "id": f"emp-{i+1:03d}",
        "display_name": f"Employee {i+1:02d}",
        "email": f"emp{i+1:02d}@example.com",
        "department": dept,
        "job_title": title,
        "roles": roles,
        "permissions": perms,
        "status": "active",
        "last_sign_in": days_ago(i + 1),
        "mfa_enabled": True,
        "privileged_groups": [],
    })

# VIOLATION 1 — Sales user with finance WRITE access
identities.append({
    "id": "emp-011", "display_name": "Bob Martinez",
    "email": "bob.martinez@example.com", "department": "Sales",
    "job_title": "Account Executive",
    "roles": ["Sales-Edit", "Finance-Read", "Finance-Edit"],
    "permissions": ["edit:deals", "read:ledger", "write:ledger"],
    "status": "active", "last_sign_in": days_ago(3),
    "mfa_enabled": True, "privileged_groups": [],
})

# VIOLATION 2 — dormant account (last_sign_in > 90 days)
identities.append({
    "id": "emp-012", "display_name": "Carol Nguyen",
    "email": "carol.nguyen@example.com", "department": "Marketing",
    "job_title": "Marketing Manager",
    "roles": ["Mkt-Edit"], "permissions": ["edit:campaigns"],
    "status": "active", "last_sign_in": days_ago(180),
    "mfa_enabled": True, "privileged_groups": [],
})

# VIOLATION 3 — privileged without MFA
identities.append({
    "id": "emp-013", "display_name": "Dave Kim",
    "email": "dave.kim@example.com", "department": "Engineering",
    "job_title": "Platform Engineer",
    "roles": ["Eng-Edit"], "permissions": ["edit:code", "edit:pipelines"],
    "status": "active", "last_sign_in": days_ago(2),
    "mfa_enabled": False, "privileged_groups": ["Domain Admins"],
})

# VIOLATION 4 — terminated but still holding roles
identities.append({
    "id": "emp-014", "display_name": "Eve Rossi",
    "email": "eve.rossi@example.com", "department": "Finance",
    "job_title": "Former Controller",
    "roles": ["Finance-Edit", "Finance-Read"],
    "permissions": ["write:ledger", "read:ledger"],
    "status": "terminated", "last_sign_in": days_ago(30),
    "mfa_enabled": True, "privileged_groups": ["Finance Approvers"],
})

for i in range(6):
    dept = departments[i % 5]
    title, roles, perms = titles[dept]
    identities.append({
        "id": f"emp-{15+i:03d}",
        "display_name": f"Employee {15+i:02d}",
        "email": f"emp{15+i:02d}@example.com",
        "department": dept, "job_title": title,
        "roles": roles, "permissions": perms,
        "status": "active", "last_sign_in": days_ago(5 + i),
        "mfa_enabled": True, "privileged_groups": [],
    })

Path("data").mkdir(exist_ok=True)
Path("data/employees.json").write_text(json.dumps(identities, indent=2))
print(f"Wrote {len(identities)} identities to data/employees.json")
