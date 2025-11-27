
import argparse, json
def compute_ece(rows, n_bins=10):
    vals = []
    for r in rows:
        rr = r.get("raw_result") or {}
        c = rr.get("calibrated_confidence", rr.get("confidence", None))
        if c is None:
            continue
        pred = r.get("pred")
        exp = r.get("expected")
        vals.append((float(c), 1 if pred == exp else 0))
    if len(vals) < 10:
        return None
    bins = [[] for _ in range(n_bins)]
    for c,y in vals:
        c = min(1.0, max(0.0, c))
        bins[min(n_bins-1, int(c*n_bins))].append((c,y))
    total = sum(len(b) for b in bins) or 1
    ece = 0.0
    for b in bins:
        if not b: continue
        cavg = sum(c for c,_ in b)/len(b)
        acc = sum(y for _,y in b)/len(b)
        ece += (len(b)/total) * abs(acc - cavg)
    return ece
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--ece_max", type=float, required=True)
    args = ap.parse_args()
    rows = []
    with open(args.results, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    e = compute_ece(rows)
    if e is None:
        print("ECE computation failed (insufficient confidences).")
        return 2
    print(f"ECE: {e:.4f}")
    return 0 if e <= args.ece_max else 2
if __name__ == "__main__":
    raise SystemExit(main())
