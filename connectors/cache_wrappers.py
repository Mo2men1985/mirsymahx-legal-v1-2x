
# Resilient connector wrappers with fixture-first cache (offline safe).
import json, os
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CACHE = BASE / "datasets" / "connectors_fixtures"
CACHE.mkdir(parents=True, exist_ok=True)

def eyecite_lookup(citation: str):
    f = CACHE / f"eyecite_{hash(citation)%10000}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    # Offline safe: store minimal echo response
    data = {"citation": citation, "status": "unknown", "source": "fixture"}
    f.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data

def courtlistener_lookup(query: str):
    f = CACHE / f"cl_{hash(query)%10000}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    data = {"query": query, "hits": [], "source": "fixture"}
    f.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data
