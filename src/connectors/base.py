from typing import Protocol, Iterable
from src.models import Identity

class IdentityProvider(Protocol):
    name: str
    def list_identities(self) -> Iterable[Identity]: ...
