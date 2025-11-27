import os, json, sys, importlib.util
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets"
ART  = ROOT / "artifacts"; ART.mkdir(parents=True, exist_ok=True)

DS_PATH = Path(os.getenv("MIRSYMA_DOMAIN_POS_FILE", (DATA / "domain_pos_controls.jsonl").as_posix()))
MIN_VALID = float(os.getenv("MIRSYMA_DOMAIN_POS_MIN_VALID", "0.60"))

def _load_controller():
    sys.path.insert(0, ROOT.as_posix())
    spec = importlib.util.spec_from_file_location("controller_online", (ROOT/"controller_online.py").as_posix())
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None, "Spec loader is None for controller_online"
    spec.loader.exec_module(mod)  # type: ignore
    return mod

def _load_rows(p: Path):
    rows = []
    if not p.exists():
        return rows
    with p.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                # Skip malformed lines but continue processing others
                pass
    return rows

def main():
    ctrl_mod = _load_controller()
    create = getattr(ctrl_mod, "create_mirsyma_controller", None)
    if create is None:
        print("Missing create_mirsyma_controller in controller_online.py", file=sys.stderr)
        sys.exit(2)
    controller = create()
    rows = _load_rows(DS_PATH)
    tallies = defaultdict(lambda: defaultdict(int))
    invalids = []
    total = 0; valids = 0
    for row in rows:
        dom = row.get("domain","general")
        text = row.get("text","").strip()
        if not text:
            continue
        total += 1
        try:
            out = controller.validate(ai_response=text, context={"domain": dom})
        except Exception as e:
            out = {"error": str(e), "combined_verdict": "invalid"}
        verdict = (out or {}).get("combined_verdict") or (out or {}).get("verdict") or ""
        v = "valid" if str(verdict).lower().startswith("valid") else "invalid"
        tallies[dom][v] += 1
        if v == "valid":
            valids += 1
        else:
            invalids.append({"domain": dom, "text": text})
    overall_valid_rate = (valids / max(total, 1))
    res = {
        "tallies": {k: dict(v) for k,v in tallies.items()},
        "invalids": invalids,
        "total": total,
        "overall_valid_rate": overall_valid_rate,
        "min_required": MIN_VALID
    }
    (ART / "domain_pos_controls.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({"overall_valid_rate": overall_valid_rate, "total": total}, indent=2))
    if overall_valid_rate < MIN_VALID:
        print("Domain positive controls gate failed", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
