
import argparse, json
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--max_rate", type=float, default=0.08)
    args = ap.parse_args()
    total = 0; abst = 0
    with open(args.results, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            o = json.loads(line)
            total += 1
            if o.get("pred") == "abstain":
                abst += 1
    rate = (abst/total) if total else 0.0
    print(f"Abstain rate: {rate:.3f}")
    if rate <= args.max_rate:
        print("Abstain gate PASSED"); return 0
    print("Abstain gate FAILED"); return 2
if __name__ == "__main__":
    raise SystemExit(main())
