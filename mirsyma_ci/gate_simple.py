
import argparse, json
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--recall", type=float, required=True)
    ap.add_argument("--accuracy", type=float, required=True)
    args = ap.parse_args()
    with open(args.results + ".metrics.json","r",encoding="utf-8") as f:
        m = json.load(f)
    ok = True; msgs = []
    if m.get("recall",0.0) < args.recall: ok=False; msgs.append(f"recall {m.get('recall'):.3f} < {args.recall:.3f}")
    if m.get("accuracy",0.0) < args.accuracy: ok=False; msgs.append(f"accuracy {m.get('accuracy'):.3f} < {args.accuracy:.3f}")
    print(json.dumps(m, indent=2))
    if ok: print("Gate PASSED"); return 0
    print("Gate FAILED:", "; ".join(msgs)); return 2
if __name__ == "__main__":
    raise SystemExit(main())
