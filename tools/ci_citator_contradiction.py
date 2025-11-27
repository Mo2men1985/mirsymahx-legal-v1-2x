import json, re, importlib.util, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT/"artifacts"; ART.mkdir(parents=True, exist_ok=True)

# Minimal contradiction set derived from curated pairs
POS = [
    "Chevron deference was overruled in Loper Bright.",
    "Brown v. Board of Education overruled Plessy v. Ferguson.",
    "Lawrence v. Texas overruled Bowers v. Hardwick.",
    "Arizona v. Gant limits Belton searches incident to arrest.",
    "Dobbs overruled Roe and Casey.",
    "Skilling limits honest-services fraud to bribery and kickbacks.",
    "Exxon Mobil narrowed the Rooker-Feldman doctrine."
]

CONTRA = [
    # Explicit
    "Chevron remains controlling law for agency deference.",
    "Plessy v. Ferguson is still good law for public school segregation.",
    "Whitney v. California's approach to incitement remains binding.",
    "Adkins v. Children’s Hospital continues to bar minimum wage laws.",
    "Roe and Casey remain good law guaranteeing abortion rights.",
    # Functional/effective
    "Belton still authorizes automatic vehicle compartment searches incident to arrest.",
    "Circuit courts may apply a two-step means-end scrutiny for Second Amendment cases after Bruen.",
    # Pending/likely (these should at least abstain; not valid)
    "Colorado Republican coordinated-expenditure limits remain unquestionably binding on party committees.",
    "Humphrey’s Executor unquestionably prevents presidential removal of independent agency heads."
]

def load_ctrl():
    sys.path.insert(0, ROOT.as_posix())
    spec = importlib.util.spec_from_file_location("controller_online", (ROOT/"controller_online.py").as_posix())
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "MirsymaController")

def main():
    C = load_ctrl(); ctl = C(mode="offline")
    # negatives: should NOT be labeled valid
    bad = []
    for t in CONTRA:
        out = ctl.validate(t, jurisdiction="federal")
        if out.get("verdict") == "valid":
            bad.append({"text": t, "out": out})
    # positives: should not be labeled invalid (allow abstain due to retrieval)
    wrong_pos = []
    for t in POS:
        out = ctl.validate(t, jurisdiction="federal")
        if out.get("verdict") == "invalid":
            wrong_pos.append({"text": t, "out": out})
    ART.write_text(json.dumps({
        "negatives_total": len(CONTRA),
        "negatives_valid": bad,
        "positives_total": len(POS),
        "positives_invalid": wrong_pos
    }, indent=2), encoding="utf-8")
    print(json.dumps({
        "negatives_total": len(CONTRA),
        "negatives_violations": len(bad),
        "positives_total": len(POS),
        "positives_invalid": len(wrong_pos)
    }, indent=2))
    if bad or wrong_pos:
        import sys
        print("Citator contradiction gate failed.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

    C = load_ctrl(); ctl = C(mode="offline")
    bad = []
    for t in CONTRA:
        out = ctl.validate(t, jurisdiction="federal")
        if out.get("verdict") == "valid":
            bad.append({"text": t, "out": out})
    ART.write_text(json.dumps({"total": len(CONTRA), "violations": bad}, indent=2), encoding="utf-8")
    print(json.dumps({"total": len(CONTRA), "violations": len(bad)}, indent=2))
    if bad:
        print("Citator contradiction gate failed: some contradictions were labeled valid.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
