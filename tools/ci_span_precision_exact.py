import os, sys, json, re, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT/"artifacts"; ART.mkdir(parents=True, exist_ok=True)

GOLD = ROOT/"datasets"/os.getenv("MIRSYMA_SPAN_GOLD","spans_core_118.jsonl")
MINP = float(os.getenv("MIRSYMA_SPAN_PREC_EXACT","0.98"))
REQUIRE = os.getenv("MIRSYMA_REQUIRE_GOLD","0") == "1"

def load_ctrl():
    sys.path.insert(0, ROOT.as_posix())
    spec = importlib.util.spec_from_file_location("controller_online", (ROOT/"controller_online.py").as_posix())
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "MirsymaController")

def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())

def main():
    if not GOLD.exists():
        msg = {"skipped":"no_gold_file","file":str(GOLD)}
        (ART/"span_precision_exact.json").write_text(json.dumps(msg, indent=2), encoding="utf-8")
        print(json.dumps(msg, indent=2))
        if REQUIRE:
            print("Gold spans required but missing.", file=sys.stderr)
            sys.exit(1)
        sys.exit(0)

    rows = [json.loads(l) for l in GOLD.read_text(encoding="utf-8").splitlines() if l.strip()]
    C = load_ctrl(); ctl = C(mode=os.getenv("MIRSYMA_MODE","offline"))
    correct = 0; total = 0
    for ex in rows:
        text = ex["text"]
        gold_spans = ex.get("spans") or []
        out = ctl.validate(text, jurisdiction="federal")
        if out.get("verdict") != "valid":
            continue  # precision defined over valids
        spans = (out.get("evidence") or {}).get("spans") or []
        if not spans:
            total += 1
            continue
        pred = norm(spans[0].get("text",""))
        ok = any(pred == norm(gs.get("text","")) for gs in gold_spans if gs.get("text"))
        correct += 1 if ok else 0
        total += 1

    prec = (correct/total) if total else 1.0
    res = {"total": total, "correct": correct, "precision_exact": prec}
    (ART/"span_precision_exact.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    if prec < MINP:
        print("Exact span-precision gate failed.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
