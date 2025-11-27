import os, json, importlib.util, math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DSETS = ROOT/"datasets"
ART   = ROOT/"artifacts"; ART.mkdir(parents=True, exist_ok=True)

DS1 = os.getenv("MIRSYMA_MET_DS1", "eval_core_118.jsonl")
DS2 = os.getenv("MIRSYMA_MET_DS2", "eval_hard_100.jsonl")

def load_ctrl():
    import importlib.util, sys
    sys.path.insert(0, ROOT.as_posix())
    spec = importlib.util.spec_from_file_location("controller_online", (ROOT/"controller_online.py").as_posix())
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "MirsymaController")

def tag_domain(text):
    spec = importlib.util.spec_from_file_location("domain_tagger", (ROOT/"tools"/"domain_tagger.py").as_posix())
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "tag_domain")(text)

def norm_label(v):
    s = str(v).strip().lower()
    return 1 if s in ("1","true","yes","valid") else 0

def load_thresholds():
    for p in [ROOT/"data"/"conformal_thresholds.json", ROOT/"data"/"conformal_threshold.json", ROOT/"artifacts"/"conformal_threshold.json"]:
        if p.exists():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                pass
    return {}

def load_rows(name):
    p = DSETS/name
    if not p.exists(): return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]

def main():
    rows = load_rows(DS1) + load_rows(DS2)
    C = load_ctrl(); ctl = C(mode=os.getenv("MIRSYMA_MODE","offline"))
    thr = load_thresholds()
    by_dom = defaultdict(lambda: {"tp":0,"tn":0,"fp":0,"fn":0,"valid":0,"abstain":0,"invalid":0,"n":0})
    for ex in rows:
        text = ex.get("text") or ex.get("input") or ex.get("question")
        lab  = norm_label(ex.get("label_valid", ex.get("label")))
        dom  = tag_domain(text)
        out  = ctl.validate(text, jurisdiction="federal")
        v = out.get("verdict","abstain")
        c = float(out.get("confidence") or 0.0)
        by_dom[dom]["n"] += 1
        by_dom[dom][v] += 1
        # classification vs label: treat abstain as neither tp nor fp; compute fp/fn where decisions made
        if v == "valid":
            if lab == 1: by_dom[dom]["tp"] += 1
            else: by_dom[dom]["fp"] += 1
        elif v == "invalid":
            if lab == 0: by_dom[dom]["tn"] += 1
            else: by_dom[dom]["fn"] += 1

    # summarize
    res = {"domains": {}, "datasets":[DS1, DS2]}
    for dom, d in by_dom.items():
        n = max(1, d["n"])
        coverage = d["valid"]/n
        abstain_rate = d["abstain"]/n
        invalid_rate = d["invalid"]/n
        acc_on_decided = (d["tp"]+d["tn"])/max(1,(d["tp"]+d["tn"]+d["fp"]+d["fn"]))
        res["domains"][dom] = {
            "n": d["n"],
            "coverage": coverage,
            "abstain_rate": abstain_rate,
            "invalid_rate": invalid_rate,
            "decisions": d["tp"]+d["tn"]+d["fp"]+d["fn"],
            "accuracy_on_decisions": acc_on_decided,
            "tp": d["tp"], "tn": d["tn"], "fp": d["fp"], "fn": d["fn"],
        }

    ART.joinpath("metrics_domain.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    main()
