import os, json, sys, importlib.util
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DSETS = ROOT/"datasets"
ART   = ROOT/"artifacts"; ART.mkdir(parents=True, exist_ok=True)

DS1 = os.getenv("MIRSYMA_COV_DS1", "eval_core_118.jsonl")
DS2 = os.getenv("MIRSYMA_COV_DS2", "eval_hard_100.jsonl")

def load_ctrl():
    sys.path.insert(0, ROOT.as_posix())
    spec = importlib.util.spec_from_file_location("controller_online", (ROOT/"controller_online.py").as_posix())
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "MirsymaController")

def tag_domain(text):
    # reuse the shipped tagger
    spec = importlib.util.spec_from_file_location("domain_tagger", (ROOT/"tools"/"domain_tagger.py").as_posix())
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "tag_domain")(text)

def load_rows(name):
    p = DSETS/name
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]

def main():
    rows = load_rows(DS1) + load_rows(DS2)
    if not rows:
        print(json.dumps({"skipped":"no_datasets"}))
        return
    C = load_ctrl(); ctl = C(mode=os.getenv("MIRSYMA_MODE","offline"))
    dom_stats = defaultdict(lambda: {"valid":0,"abstain":0,"invalid":0,"n":0})
    for ex in rows:
        text = ex.get("text") or ex.get("input") or ex.get("question")
        dom = tag_domain(text)
        out = ctl.validate(text, jurisdiction="federal")
        v = out.get("verdict","abstain")
        if v not in ("valid","abstain","invalid"): v = "abstain"
        dom_stats[dom]["n"] += 1
        dom_stats[dom][v] += 1

    # compute coverage & abstain rates
    for k, d in dom_stats.items():
        n = max(1, d["n"])
        d["coverage"] = d["valid"]/n
        d["abstain_rate"] = d["abstain"]/n
        d["invalid_rate"] = d["invalid"]/n

    res = {"domain_stats": dom_stats, "datasets":[DS1, DS2]}
    res["domain_stats"] = {k: v for k,v in res["domain_stats"].items()}
    (ART/"domain_coverage.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    main()
