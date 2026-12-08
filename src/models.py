from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class Identity(BaseModel):
    id: str
    display_name: str
    email: str
    department: str
    job_title: str
    roles: List[str] = []
    permissions: List[str] = []
    status: str = "active"          # active | suspended | terminated
    last_sign_in: Optional[datetime] = None
    mfa_enabled: bool = False
    privileged_groups: List[str] = []
