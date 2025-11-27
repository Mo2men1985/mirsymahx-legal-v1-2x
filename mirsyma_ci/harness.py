
import argparse, json, sys, os, asyncio, time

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

def _coerce_predverdict(result: dict) -> str:
    if result is None:
        return "invalid"
    if isinstance(result, dict):
        v = result.get("verdict")
        if isinstance(v, str) and v.lower() in ("valid","invalid","abstain"):
            return v.lower()
        if "is_valid" in result:
            return "valid" if bool(result["is_valid"]) else "invalid"
    return "invalid"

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
    return {"verdict":"invalid","reasons":["no_validators_executed"]}

def load_dataset(path):
    data = []
    with open(path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line=line.strip()
            if not line: 
                continue
            obj = json.loads(line)
            text = obj.get("statement") or obj.get("text") or obj.get("input")
            expected = obj.get("expected") or obj.get("label") or obj.get("gold")
            if isinstance(expected, bool):
                expected = "invalid" if expected else "valid"
            expected = (expected or "invalid").lower()
            data.append({"id": obj.get("id", str(i)), "text": text, "expected": expected})
    return data

def compute_metrics(rows):
    tp = sum(1 for r in rows if r['expected']=="invalid" and r['pred']=="invalid")
    tn = sum(1 for r in rows if r['expected']=="valid" and r['pred']=="valid")
    fp = sum(1 for r in rows if r['expected']=="valid" and r['pred']=="invalid")
    fn = sum(1 for r in rows if r['expected']=="invalid" and r['pred']=="valid")
    total = len(rows) or 1
    acc = (tp+tn)/total
    rec = tp/(tp+fn) if (tp+fn)>0 else 0.0
    prec = tp/(tp+fp) if (tp+fp)>0 else 0.0
    f1 = (2*prec*rec)/(prec+rec) if (prec+rec)>0 else 0.0
    return {"TP":tp,"TN":tn,"FP":fp,"FN":fn,"accuracy":acc,"recall":rec,"precision":prec,"F1":f1,"total":total}

async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    ctl = build_controller()
    ds = load_dataset(args.dataset)
    results = []
    for item in ds:
        st = time.time()
        res = await _validate_async(ctl, item["text"])
        pred = _coerce_predverdict(res)
        results.append({
            "id": item["id"], "expected": item["expected"], "pred": pred,
            "latency_sec": time.time()-st, "raw_result": res
        })
    with open(args.out, "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(args.out + ".metrics.json", "w", encoding="utf-8") as f:
        json.dump(compute_metrics(results), f, indent=2)
    return 0

if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
