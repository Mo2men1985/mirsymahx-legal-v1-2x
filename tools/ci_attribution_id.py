import os, sys, re, json, yaml, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT/"artifacts"; ART.mkdir(parents=True, exist_ok=True)
DATA = ROOT/"data"

MINP = float(os.getenv("MIRSYMA_ATTRIB_ID_MIN","0.98"))
DATASET = os.getenv("MIRSYMA_ATTRIB_ID_DS","eval_core_118.jsonl")
K = int(os.getenv("MIRSYMA_ATTRIB_ID_MIN_MATCHES","1"))

def load_ctrl():
    sys.path.insert(0, ROOT.as_posix())
    spec = importlib.util.spec_from_file_location("controller_online", (ROOT/"controller_online.py").as_posix())
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "MirsymaController")

def compile_rules():
    ypath = DATA/"rules_statutes_map.yaml"
    rules = []
    if ypath.exists():
        maps = yaml.safe_load(ypath.read_text(encoding="utf-8")) or {}
        for obj in (maps.get("affirmatives", []) + maps.get("phrases", [])):
            pat = obj.get("pattern","")
            tag = obj.get("tag") or obj.get("source_id") or obj.get("id")
            if not pat or not tag: 
                continue
            try:
                rx = re.compile(pat, re.I)
            except Exception:
                continue
            rules.append((rx, tag))
    return rules

def expected_ids_for(text: str, rules):
    tids = set()
    for rx, tag in rules:
        if rx.search(text):
            tids.add(tag)
    return tids

def main():
    ds = ROOT/"datasets"/DATASET
    rows = [json.loads(l) for l in ds.read_text(encoding="utf-8").splitlines() if l.strip()]
    rules = compile_rules()
    C = load_ctrl(); ctl = C(mode=os.getenv("MIRSYMA_MODE","offline"))

    total = 0; correct = 0; skipped = 0
    for ex in rows:
        text = ex.get("text") or ex.get("input") or ex.get("question")
        expect = expected_ids_for(text, rules)
        if not expect:
            skipped += 1
            continue
        out = ctl.validate(text, jurisdiction="federal")
        if out.get("verdict") != "valid":
            continue  # precision only over valids
        spans = (out.get("evidence") or {}).get("spans") or []
        sid = (spans[0] or {}).get("source_id") if spans else None
        total += 1
        if sid in expect:
            correct += 1

    prec = (correct/total) if total else 1.0
    res = {"total": total, "correct": correct, "precision_id": prec, "skipped": skipped}
    (ART/"attribution_id.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    if prec < MINP:
        print("Attribution ID precision gate failed.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
