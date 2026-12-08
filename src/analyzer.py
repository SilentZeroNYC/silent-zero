import json
from datetime import datetime, timezone
from pathlib import Path
from src.models import Identity
from src import policies

def load_identities(path: Path):
    return [Identity(**item) for item in json.loads(path.read_text())]

def analyze(identities):
    findings = []
    for ident in identities:
        for name, rule in policies.RULES.items():
            if rule(ident):
                findings.append({
                    "identity_id": ident.id,
                    "name": ident.display_name,
                    "risk": name,
                })
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_identities": len(identities),
        "total_findings": len(findings),
        "findings": findings,
    }

if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    identities = load_identities(root / "data" / "employees.json")
    report = analyze(identities)
    out = root / "output" / "risk_report.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2))
    print(f"{report['total_findings']} findings across {report['total_identities']} identities -> {out}")
