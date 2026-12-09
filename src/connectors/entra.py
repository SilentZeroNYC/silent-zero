import os
from typing import Iterable
import msal
import requests
from src.models import Identity


class EntraProvider:
    name = "entra"
    GRAPH = "https://graph.microsoft.com/v1.0"

    def __init__(self):
        self.tenant_id = os.environ["ENTRA_TENANT_ID"]
        self.client_id = os.environ["ENTRA_CLIENT_ID"]
        self.client_secret = os.environ["ENTRA_CLIENT_SECRET"]
        self._token: str | None = None

    def _auth(self) -> str:
        if self._token:
            return self._token
        app = msal.ConfidentialClientApplication(
            self.client_id,
            authority=f"https://login.microsoftonline.com/{self.tenant_id}",
            client_credential=self.client_secret,
        )
        result = app.acquire_token_for_client(
            scopes=["https://graph.microsoft.com/.default"]
        )
        if "access_token" not in result:
            raise RuntimeError(
                f"Entra token acquisition failed: {result.get('error')} — "
                f"{result.get('error_description')}"
            )
        self._token = result["access_token"]
        return self._token

    def list_identities(self) -> Iterable[Identity]:
        url = f"{self.GRAPH}/users"
        params = {
            "$select": "id,displayName,mail,userPrincipalName,department,jobTitle,accountEnabled",
            "$top": "999",
        }
        while url:
            r = requests.get(
                url,
                headers={"Authorization": f"Bearer {self._auth()}"},
                params=params,
                timeout=30,
            )
            if r.status_code != 200:
                raise RuntimeError(f"Graph /users → {r.status_code}: {r.text[:300]}")
            body = r.json()
            for u in body.get("value", []):
                yield Identity(
                    id=u["id"],
                    display_name=u.get("displayName") or u["id"],
                    email=u.get("mail") or u.get("userPrincipalName") or "unknown@example.com",
                    department=u.get("department") or "unknown",
                    job_title=u.get("jobTitle") or "unknown",
                    status="active" if u.get("accountEnabled") else "suspended",
                    last_sign_in=None,
                    mfa_enabled=True,
                    privileged_groups=[],
                )
            url = body.get("@odata.nextLink")
            params = None
