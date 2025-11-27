import os, sys, re, json, yaml, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT/"artifacts"; ART.mkdir(parents=True, exist_ok=True)
DATA = ROOT/"data"

THRESH = float(os.getenv("MIRSYMA_SPAN_PREC_MIN","0.98"))
DATASET = os.getenv("MIRSYMA_SPAN_DATASET","eval_core_118.jsonl")

def load_ctrl():
    sys.path.insert(0, ROOT.as_posix())
    spec = importlib.util.spec_from_file_location("controller_online", (ROOT/"controller_online.py").as_posix())
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "MirsymaController")

def compile_affirmatives():
    ypath = DATA/"rules_statutes_map.yaml"
    aff = []
    if ypath.exists():
        maps = yaml.safe_load(ypath.read_text(encoding="utf-8")) or {}
        for obj in maps.get("affirmatives", []):
            pat = obj.get("pattern","")
            if not pat: continue
            try:
                aff.append(re.compile(pat, re.I))
            except Exception:
                pass
    return aff

def main():
    ds_path = ROOT/"datasets"/DATASET
    rows = [json.loads(l) for l in ds_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    C = load_ctrl(); ctl = C(mode=os.getenv("MIRSYMA_MODE","offline"))
    aff = compile_affirmatives()

    valids = 0; supported = 0
    for ex in rows:
        text = ex.get("text") or ex.get("input") or ex.get("question")
        out = ctl.validate(text, jurisdiction="federal")
        if out.get("verdict") == "valid":
            valids += 1
            spans = (out.get("evidence") or {}).get("spans") or []
            ok = False
            if spans:
                st = spans[0].get("text","")
                if any(r.search(text) or r.search(st) for r in aff):
                    ok = True
            if ok: supported += 1

    prec = (supported/valids) if valids else 1.0
    res = {"valids": valids, "supported": supported, "span_precision": prec}
    (ART/"span_precision.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    if prec < THRESH:
        print("Span-precision gate failed.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
