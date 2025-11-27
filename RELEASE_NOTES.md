# MirsymaHX — Fund-Ready Bundle

**Build time:** 2025-08-25 03:33:36
**Strict-mode evaluation (Hard-100, deduped):**
- Coverage: 95.0%  (decisions 95/100)
- Abstain: 5.0%
- Accuracy on decisions: 100.0%
- Overall accuracy (abstains counted wrong): 95.0%
- Confusion: TP 67 / TN 28 / FP 0 / FN 0

## What’s included
- `controller_online.py` (canonical wrapper; span gate enforced; retrieval router; traps/affirmatives short-circuits with spans)
- `data/misstatement_traps.json` (invalid patterns; zero-abstain on matches)
- `data/affirmatives.json` (valid patterns with spans)
- Datasets: `datasets/eval_hard_100_dedup100.jsonl`
- Artifacts: `artifacts/*.json` (metrics for eval, strict, mid, traps+affirmatives, extended strict 95%)

## How to run (quick)
```bash
cd mirsymahxai2208
python -c "from controller_online import MirsymaController; print(MirsymaController().validate('Hearsay is an out-of-court statement offered to prove the truth of the matter asserted.'))"
# Evaluate the 100-set strictly (span required)
# (Optional) set retriever: export MIRSYMA_RETRIEVER=embed
```

## Repro settings used
- `MIRSYMA_EVAL_ALLOW_NO_SPAN=0`
- `MIRSYMA_RETRIEVER=embed`
