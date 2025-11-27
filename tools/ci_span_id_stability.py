import os, sys, re, json, random, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/"datasets"
ART = ROOT/"artifacts"; ART.mkdir(parents=True, exist_ok=True)

random.seed(42)
MIN_STAB = float(os.getenv("MIRSYMA_SPAN_ID_STAB","0.95"))
DATASET = os.getenv("MIRSYMA_STAB_DS","eval_core_118.jsonl")

SYN = {"requires":["demands","needs","calls for"],"evidence":["proof","support"],"jurisdiction":["authority","power"],
       "contract":["agreement","deal"],"reasonable":["rational","fair"],"admissible":["allowable","permissible"],
       "precludes":["bars","forbids"],"clause":["provision","term"],"statement":["utterance","assertion"]}

def paraphrase(s: str):
    words = re.findall(r"\w+|\W+", s or "")
    out = []
    for w in words:
        key = w.lower()
        if key in SYN and random.random() < 0.25:
            out.append(random.choice(SYN[key]))
        else:
            out.append(w)
    return "".join(out)

def load_ctrl():
    sys.path.insert(0, ROOT.as_posix())
    spec = importlib.util.spec_from_file_location("controller_online", (ROOT/"controller_online.py").as_posix())
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "MirsymaController")

def main():
    ds = ROOT/"datasets"/DATASET
    rows = [json.loads(l) for l in ds.read_text(encoding="utf-8").splitlines() if l.strip()]
    C = load_ctrl(); ctl = C(mode=os.getenv("MIRSYMA_MODE","offline"))

    agree = 0; tot = 0
    for ex in rows:
        t1 = ex.get("text")
        t2 = paraphrase(t1)
        o1 = ctl.validate(t1, jurisdiction="federal")
        o2 = ctl.validate(t2, jurisdiction="federal")
        if o1.get("verdict") != "valid" or o2.get("verdict") != "valid":
            continue
        s1 = ((o1.get("evidence") or {}).get("spans") or [{}])[0].get("source_id")
        s2 = ((o2.get("evidence") or {}).get("spans") or [{}])[0].get("source_id")
        if s1 is None or s2 is None:
            continue
        tot += 1
        if s1 == s2:
            agree += 1

    stab = (agree/tot) if tot else 1.0
    res = {"total_pairs": tot, "agree": agree, "span_id_stability": stab}
    (ART/"span_id_stability.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    if stab < MIN_STAB:
        print("Span-ID stability gate failed.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
