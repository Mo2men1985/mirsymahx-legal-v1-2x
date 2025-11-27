import json, os, sys, importlib.util
from pathlib import Path
from domain_tagger import tag_domain

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT/"artifacts"; ART.mkdir(parents=True, exist_ok=True)
DATA = ROOT/"data"; DATA.mkdir(parents=True, exist_ok=True)

ALPHA = float(os.getenv("MIRSYMA_ALPHA","0.01"))
DATASET = os.getenv("MIRSYMA_CONFORMAL_DATASET","eval_core_118.jsonl")

def load_ctrl():
    sys.path.insert(0, ROOT.as_posix())
    # Prefer canonical shim if available
    try:
        spec = importlib.util.spec_from_file_location("controller_online", (ROOT/"controller_online.py").as_posix())
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        C = getattr(mod, "MirsymaController")
    except Exception:
        # Fallback: canonical factory
        spec = importlib.util.spec_from_file_location("controller_canonical", (ROOT/"controller_canonical.py").as_posix())
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        C = getattr(mod, "create_mirsyma_controller")()
    return C

def norm_label(v):
    s = str(v).strip().lower()
    return 1 if s in ("1","true","yes","valid") else 0

def main():
    # Instantiate
    Ctrl = load_ctrl()
    ctl = Ctrl if hasattr(Ctrl, "validate") else Ctrl  # handle object vs class

    # Load dataset
    ds_path = ROOT/"datasets"/DATASET
    rows = [json.loads(l) for l in ds_path.read_text(encoding="utf-8").splitlines() if l.strip()]

    buckets = {}
    for ex in rows:
        text = ex.get("text") or ex.get("input") or ex.get("question")
        y = norm_label(ex.get("label_valid", ex.get("label")))
        d = tag_domain(text)
        out = ctl.validate(text, {"jurisdiction":"federal"} if isinstance(ctl.validate, type(lambda:0)) else "federal")
        if out.get("verdict") == "valid":
            c = float(out.get("confidence") or 0.0)
            is_fp = 1 if y == 0 else 0
            buckets.setdefault(d, []).append((c, is_fp))

    thresholds = {}
    for dom, confs in buckets.items():
        if not confs:
            thresholds[dom] = {"threshold": 1.0, "n_valids": 0, "alpha": ALPHA}
            continue
        confs.sort(reverse=True)
        fp = 0; tot = 0; thr = 0.0
        for c, is_fp in confs:
            tot += 1; fp += is_fp
            rate = fp/tot
            if rate <= ALPHA:
                thr = c
            else:
                break
        thr = max(0.0, min(1.0, thr - 1e-6))
        thresholds[dom] = {"threshold": thr, "n_valids": len(confs), "alpha": ALPHA}

    out = {"alpha": ALPHA, "dataset": DATASET, "domains": thresholds}
    (DATA/"conformal_thresholds.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    (ART/"conformal_thresholds.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
