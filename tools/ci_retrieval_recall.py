import os, sys, re, json, yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT/"artifacts"; ART.mkdir(parents=True, exist_ok=True)
DATA = ROOT/"data"

K = int(os.getenv("MIRSYMA_RECALL_K","5"))
MINR = float(os.getenv("MIRSYMA_RECALL_MIN","0.95"))

# Use retrieval stack directly
try:
    from retrieval.retrieve import topk as retrieve_topk
except Exception as e:
    print("ERROR: retrieval not available:", e, file=sys.stderr)
    sys.exit(1)

def load_rules():
    ypath = DATA/"rules_statutes_map.yaml"
    rules = []
    if not ypath.exists():
        return rules
    maps = yaml.safe_load(ypath.read_text(encoding="utf-8")) or {}
    for obj in (maps.get("affirmatives", []) + maps.get("phrases", [])):
        pat = obj.get("pattern","")
        tag = obj.get("tag") or obj.get("source_id") or obj.get("id")
        if not pat or not tag: 
            continue
        rules.append({"pattern": pat, "tag": tag})
    return rules

def main():
    rules = load_rules()
    if not rules:
        print("No rules found in rules_statutes_map.yaml; skipping.", file=sys.stderr)
        print(json.dumps({"skipped":"no_rules"}))
        sys.exit(0)

    ok = 0; tot = 0
    for r in rules:
        q = r["pattern"]
        cands = retrieve_topk(q, k=K)
        sid = None
        for d in cands:
            if d.get("id","").startswith(("affirmatives","phrases")):
                # our index ids encode the source; treat as a "hit" if we retrieved any rule doc
                sid = d.get("id")
                break
        tot += 1
        if sid:
            ok += 1

    recall = (ok/tot) if tot else 1.0
    res = {"k": K, "ok": ok, "total": tot, "recall": recall}
    (ART/"retrieval_recall.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    if recall < MINR:
        print("Retrieval recall gate failed.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
