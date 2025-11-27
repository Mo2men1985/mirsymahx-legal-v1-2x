import json, os, sys, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/"data"
ART = ROOT/"artifacts"
DATA.mkdir(exist_ok=True, parents=True)
ART.mkdir(exist_ok=True, parents=True)

ALPHA = float(os.getenv("MIRSYMA_ALPHA","0.01"))  # target FP rate among 'valid' decisions
DATASET = os.getenv("MIRSYMA_CONFORMAL_DATASET","eval_core_118.jsonl")

def load_ctrl():
    sys.path.insert(0, ROOT.as_posix())
    spec = importlib.util.spec_from_file_location("controller_online", (ROOT/"controller_online.py").as_posix())
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "MirsymaController")

def norm_label(v):
    s = str(v).strip().lower()
    return 1 if s in ("1","true","yes","valid") else 0

def main():
    C = load_ctrl(); ctl = C(mode=os.getenv("MIRSYMA_MODE","offline"))
    ds_path = ROOT/"datasets"/DATASET
    rows = [json.loads(l) for l in ds_path.read_text(encoding="utf-8").splitlines() if l.strip()]

    confs = []
    for ex in rows:
        text = ex.get("text") or ex.get("input") or ex.get("question")
        y = norm_label(ex.get("label_valid", ex.get("label")))
        out = ctl.validate(text, jurisdiction="federal")
        if out.get("verdict") == "valid":
            c = float(out.get("confidence") or 0.0)
            is_fp = 1 if y == 0 else 0
            confs.append((c, is_fp))

    if not confs:
        thr = 1.0
    else:
        confs.sort(reverse=True)
        fp = 0; tot = 0; thr = 0.0
        for c, is_fp in confs:
            tot += 1; fp += is_fp
            rate = fp / tot
            if rate <= ALPHA:
                thr = c
            else:
                break
        thr = max(0.0, min(1.0, thr - 1e-6))

    out = {"alpha": ALPHA, "threshold": thr, "dataset": DATASET, "n_valids": len(confs)}
    (DATA/"conformal_threshold.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    (ART/"conformal_threshold.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
