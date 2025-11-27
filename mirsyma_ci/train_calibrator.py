
import argparse, json, os, asyncio, random
from typing import List
from .isotonic import IsotonicCalibrator

def build_controller():
    tried = []
    try:
        from mirsyma_ci.controller_with_citator import create_mirsyma_controller
        return create_mirsyma_controller()
    except Exception as e:
        tried.append(("mirsyma_ci.controller_with_citator.create_mirsyma_controller", repr(e)))
    try:
        from controller_canonical import create_mirsyma_controller
        return create_mirsyma_controller()
    except Exception as e:
        tried.append(("controller_agentic.create_mirsyma_controller", repr(e)))
    try:
        from combined_legal_validator import CombinedLegalValidator
        return CombinedLegalValidator()
    except Exception as e:
        tried.append(("combined_legal_validator.CombinedLegalValidator", repr(e)))
    try:
        from MirsymaHXAI_Final_jupyter import MirsymaHXAI
        return MirsymaHXAI()
    except Exception as e:
        tried.append(("MirsymaHXAI_Final_jupyter.MirsymaHXAI", repr(e)))
    raise RuntimeError("Failed to build controller:\n" + "\n".join(f"- {x[0]} => {x[1]}" for x in tried))

async def _validate_async(controller, text: str) -> dict:
    if hasattr(controller, "validate"):
        try:
            return controller.validate(ai_response=text, context={"jurisdiction":"US"}, mode="comprehensive_context")
        except TypeError:
            try:
                return controller.validate(text)
            except Exception:
                pass
        except Exception:
            pass
    if hasattr(controller, "validate_fast"):
        try:
            return await controller.validate_fast(text)
        except Exception:
            pass
    if hasattr(controller, "validate_premium"):
        try:
            return await controller.validate_premium(text)
        except Exception:
            pass
    return {"verdict":"invalid","confidence":0.5,"reasons":["no_validators_executed"]}

def load_ds(paths: List[str]):
    rows = []
    for p in paths:
        if not os.path.exists(p):
            continue
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                line=line.strip()
                if not line: continue
                o = json.loads(line)
                text = o.get("statement") or o.get("text") or o.get("input")
                expected = o.get("expected") or o.get("label") or o.get("gold")
                if isinstance(expected, bool):
                    expected = "invalid" if expected else "valid"
                expected = (expected or "invalid").lower()
                rows.append({"text": text, "expected": expected})
    return rows

def split(rows, seed=1337):
    random.Random(seed).shuffle(rows)
    n = len(rows); k = int(0.6*n)
    return rows[:k], rows[k:]

async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--datasets", nargs="+", required=True)
    args = ap.parse_args()
    ctl = build_controller()
    rows = load_ds(args.datasets)
    train, test = split(rows)
    xs_tr=[]; ys_tr=[]; xs_te=[]; ys_te=[]
    for part, xs, ys in ((train,xs_tr,ys_tr),(test,xs_te,ys_te)):
        for r in part:
            res = await _validate_async(ctl, r["text"])
            conf = float(res.get("confidence", 0.5))
            pred = res.get("verdict","invalid").lower()
            ys.append(1 if pred == r["expected"] else 0)
            xs.append(conf)
    cal = IsotonicCalibrator(xs_tr, ys_tr)
    cal.save(args.out)
    # print quick stats
    def ece(xs, ys, n_bins=10):
        if not xs: return None
        bins=[[] for _ in range(n_bins)]
        for c,y in zip(xs,ys):
            c=max(0.0,min(1.0,c)); bins[min(n_bins-1,int(c*n_bins))].append((c,y))
        total=sum(len(b) for b in bins) or 1
        e=0.0
        for b in bins:
            if not b: continue
            cavg=sum(c for c,_ in b)/len(b); acc=sum(y for _,y in b)/len(b)
            e+=(len(b)/total)*abs(acc-cavg)
        return e
    print("Pre ECE (test):", ece(xs_te, ys_te))
    xs_te_cal=[cal.predict(x) for x in xs_te]
    print("Post ECE (test):", ece(xs_te_cal, ys_te))

if __name__ == "__main__":
    import asyncio; raise SystemExit(asyncio.run(main()))
