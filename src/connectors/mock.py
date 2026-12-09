import json
from pathlib import Path
from src.models import Identity

class MockProvider:
    name = "mock"
    def __init__(self, path: Path = Path("data/employees.json")):
        self.path = path
    def list_identities(self):
        return [Identity(**x) for x in json.loads(self.path.read_text())]
