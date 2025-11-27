import os, time, json, yaml, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART  = ROOT/"artifacts"; ART.mkdir(parents=True, exist_ok=True)
DATA = ROOT/"data"

K = int(os.getenv("MIRSYMA_PROF_K","5"))
SAMPLES = int(os.getenv("MIRSYMA_PROF_SAMPLES","64"))
MAXQ = int(os.getenv("MIRSYMA_PROF_MAXQ","256"))
P95_BUDGET = int(os.getenv("MIRSYMA_RETRIEVER_P95_MS","800"))

# load rules/phrases as queries with expected IDs
def load_queries():
    ypath = DATA/"rules_statutes_map.yaml"
    if not ypath.exists():
        return []
    obj = yaml.safe_load(ypath.read_text(encoding="utf-8")) or {}
    queries = []
    for bucket in ("affirmatives","phrases"):
        for item in obj.get(bucket, []):
            pat = item.get("pattern")
            tag = item.get("tag") or item.get("source_id") or item.get("id")
            if not pat or not tag: 
                continue
            # treat  regex as a literal-ish query by stripping anchors and punctuation
            q = pat.replace("^","").replace("$","").replace(".*"," ").replace("\\b"," ").strip()
            queries.append({"q": q, "expect": tag})
    return queries[:MAXQ]

def recall_at_k(cands, expect_id):
    return 1 if any(d.get("id")==expect_id for d in cands) else 0

def time_call(fn, *a, **kw):
    t0 = time.perf_counter()
    r = fn(*a, **kw)
    t1 = time.perf_counter()
    return (t1-t0), r

def run():
    from importlib import import_module
    queries = load_queries()
    if not queries:
        ART.joinpath("retrieval_profiler.json").write_text(json.dumps({"skipped":"no_queries"}), encoding="utf-8")
        print(json.dumps({"skipped":"no_queries"}))
        return

    # Force BM25
    os.environ["MIRSYMA_RETRIEVER"] = "bm25"
    bm25 = import_module("retrieval.__init__")
    bm25_lat = []; bm25_hits = 0; seen = 0

    for q in queries[:SAMPLES]:
        dt, c = time_call(bm25.topk, q["q"], K)
        bm25_lat.append(dt*1000.0)
        bm25_hits += recall_at_k(c, q["expect"])
        seen += 1

    bm25_recall = bm25_hits/max(seen,1)
    bm25_p50 = statistics.median(bm25_lat) if bm25_lat else 0
    bm25_p95 = sorted(bm25_lat)[int(0.95*len(bm25_lat))-1] if bm25_lat else 0

    # Force EMBED rerank path
    os.environ["MIRSYMA_RETRIEVER"] = "embed"
    embed = import_module("retrieval.__init__")
    e_lat = []; e_hits = 0; seen2 = 0

    for q in queries[:SAMPLES]:
        dt, c = time_call(embed.topk, q["q"], K)
        e_lat.append(dt*1000.0)
        e_hits += recall_at_k(c, q["expect"])
        seen2 += 1

    e_recall = e_hits/max(seen2,1)
    e_p50 = statistics.median(e_lat) if e_lat else 0
    e_p95 = sorted(e_lat)[int(0.95*len(e_lat))-1] if e_lat else 0

    res = {
        "k": K, "samples": seen,
        "bm25": {"p50_ms": bm25_p50, "p95_ms": bm25_p95, "recall": bm25_recall},
        "embed": {"p50_ms": e_p50, "p95_ms": e_p95, "recall": e_recall},
        "p95_budget_ms": P95_BUDGET,
        "gate": {
            "latency_ok": e_p95 <= P95_BUDGET,
            "recall_ok": e_recall >= bm25_recall  # no drop allowed
        }
    }
    ART.joinpath("retrieval_profiler.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))

    if not res["gate"]["latency_ok"] or not res["gate"]["recall_ok"]:
        import sys
        print("Retriever profiler gate failed (latency or recall).", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    run()
