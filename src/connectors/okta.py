import os
from typing import Iterable
import requests
from src.models import Identity


class OktaProvider:
    name = "okta"

    def __init__(self):
        self.org = os.environ["OKTA_ORG_URL"].rstrip("/")
        self.headers = {
            "Authorization": f"SSWS {os.environ['OKTA_API_TOKEN']}",
            "Accept": "application/json",
        }

    def list_identities(self) -> Iterable[Identity]:
        url = f"{self.org}/api/v1/users"
        params = {"limit": 200}
        while url:
            r = requests.get(url, headers=self.headers, params=params, timeout=30)
            if r.status_code != 200:
                raise RuntimeError(f"Okta /users → {r.status_code}: {r.text[:300]}")
            for u in r.json():
                p = u.get("profile", {})
                display = (
                    f"{p.get('firstName', '')} {p.get('lastName', '')}".strip()
                    or p.get("login")
                    or u["id"]
                )
                yield Identity(
                    id=u["id"],
                    display_name=display,
                    email=p.get("email") or p.get("login") or "unknown@example.com",
                    department=p.get("department") or "unknown",
                    job_title=p.get("title") or "unknown",
                    status=self._map_status(u.get("status", "UNKNOWN")),
                    last_sign_in=None,       # requires System Log API
                    mfa_enabled=True,        # would require factors endpoint
                    privileged_groups=[],    # would require group membership calls
                )
            url = r.links.get("next", {}).get("url")
            params = None

    @staticmethod
    def _map_status(s: str) -> str:
        s = s.upper()
        if s in ("ACTIVE", "PROVISIONED", "STAGED", "RECOVERY"):
            return "active"
        if s in ("SUSPENDED", "LOCKED", "PASSWORD_EXPIRED"):
            return "suspended"
        if s in ("DEPROVISIONED",):
            return "terminated"
        return "unknown"
