
#!/usr/bin/env python3
"""Mirsyma smoke runner (sync by default).

- Uses MirsymaSync facade (strictly synchronous) to avoid coroutine leaks.
- Prints a compact JSON-ish summary and writes a file under artifacts/.
- Respects MIRSYMA_MODE (default: offline) and MIRSYMA_RETRIEVER (default: bm25).
"""
import os, json, sys
from pathlib import Path
from datetime import datetime

# Defaults
os.environ.setdefault("MIRSYMA_MODE", "offline")
os.environ.setdefault("MIRSYMA_RETRIEVER", "bm25")

ROOT = Path(__file__).resolve().parent
ART = ROOT / "artifacts"
ART.mkdir(parents=True, exist_ok=True)

try:
    from mirsyma_sync import MirsymaSync
except Exception as e:
    print(f"[FATAL] Missing mirsyma_sync: {e}", file=sys.stderr)
    sys.exit(2)

def main():
    sample = os.getenv("MIRSYMA_SAMPLE", "The Supreme Court has 15 justices.")
    ctx = {"domain": "law"}
    m = MirsymaSync()
    res = m.validate(sample, context=ctx)

    # normalize
    if isinstance(res, list):
        res = {
            'is_valid': False,
            'total_violation_count': len(res),
            'violations_detected': res,
            'hallucination_summary': {},
            'trace_log': []
        }
    # fallback minimal summary
    out = {
        "timestamp": datetime.now().isoformat(),
        "mode": os.getenv("MIRSYMA_MODE","offline"),
        "retriever": os.getenv("MIRSYMA_RETRIEVER","bm25"),
        "sample": sample,
        "ok": bool(isinstance(res, dict) and res.get("is_valid") in (True, False)),
        "is_valid": bool(res.get("is_valid")) if isinstance(res, dict) else None,
        "total_violation_count": int(res.get("total_violation_count", -1)) if isinstance(res, dict) else -1,
        "has_trace": "trace_log" in res if isinstance(res, dict) else False,
    }
    p = ART / f"mirsyma_smoke_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    p.write_text(json.dumps({"result": res, "summary": out}, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
