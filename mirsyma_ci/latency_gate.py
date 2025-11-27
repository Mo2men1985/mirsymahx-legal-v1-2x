
import argparse, json
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--p95_ms", type=float, default=600.0)
    args = ap.parse_args()
    lats = []
    with open(args.results, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                obj = json.loads(line)
                if "latency_sec" in obj:
                    lats.append(obj["latency_sec"]*1000.0)
    if not lats:
        print("No latency data found."); return 2
    lats.sort()
    idx = int(0.95*(len(lats)-1))
    p95 = lats[idx]
    print(f"P95 latency: {p95:.1f} ms")
    if p95 <= args.p95_ms:
        print("Latency gate PASSED"); return 0
    print("Latency gate FAILED"); return 2
if __name__ == "__main__":
    raise SystemExit(main())
