# MirsymaHX — Fund-Ready Build

This bundle is the **golden, fund-ready** distribution of MirsymaHX: a real-time legal hallucination detector and validator designed for enterprise deployment and OpenAI Fund review.

## Highlights
- **Strictly synchronous public API** via `MirsymaSync` (no coroutine leaks).
- **Zero-dependency retrieval** with local **BM25** and a small default corpus.
- **Offline-first** design (defaults to `MIRSYMA_MODE=offline`).
- **Deterministic embed reranker** path available (`MIRSYMA_RETRIEVER=embed`) if you pass `docs`.
- Simple **smoke runner** that writes artifacts and never crashes on list returns.

## Quickstart

```bash
# 1) Extract the zip and cd into the folder
export MIRSYMA_MODE=offline
export MIRSYMA_RETRIEVER=bm25

# 2) Run a smoke test (sync, offline)
python3 run_mirsyma_smoke.py
# -> artifacts/mirsyma_smoke_results_*.json (summary printed to console)

# 3) Programmatic use (sync facade)
python3 - <<'PY'
from mirsyma_sync import MirsymaSync
m = MirsymaSync()
res = m.validate("The Supreme Court has 15 justices.", {"domain":"law"})
print(res["is_valid"], res.get("total_violation_count"))
PY

# 4) Retrieval (BM25) — optional
python3 - <<'PY'
import os; os.environ["MIRSYMA_RETRIEVER"]="bm25"
from retrieval import topk, check_online
print(check_online())      # False in offline mode
print(topk("injunctions under rule 65", k=3))
PY
```

## Environment Variables
- `MIRSYMA_MODE` — `offline` (default) or `online`. Offline disables network-dependent checks.
- `MIRSYMA_RETRIEVER` — `bm25` (default) or `embed`. Embed requires passing `docs` into retrieval calls.
- `MIRSYMA_RETRIEVAL_CORPUS` — optional path to a JSONL corpus for BM25.

## Included Data
- `datasets/retrieval_corpus.jsonl` — small legal corpus to enable useful BM25 matches out of the box.

## Repo Layout (key files)
- `mirsyma_sync.py` — **sync facade** (`MirsymaSync`) over the core engine.
- `MirsymaHXAI_Final_jupyter.py` — core engine entry (used by the facade).
- `controller_online.py` — factory + shim controller used by CI and tools.
- `retrieval/` — unified `topk()` entry, BM25 (`retrieve.py`), hash-embed reranker (`embed.py`), `checkonline.py`.
- `run_mirsyma_smoke.py` — default smoke runner (uses sync facade).
- `tools/ci_domain_pos_controls.py` — CI gate for domain positive controls (writes `artifacts/domain_pos_controls.json`).

## CI / Reproducibility
- Ensure the project folder is on `PYTHONPATH` or `sys.path` contains it.
- `compileall` across the tree passes with no syntax errors (verified in this bundle).
- The smoke runner is sync-safe, offline-first, and prints a compact JSON summary.

## License
Internal build for OpenAI Fund submission. All rights reserved.
