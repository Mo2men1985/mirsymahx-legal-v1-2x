# MirsymaHX — Fund-Ready Bundle (Aug 2025)

**Canonical controller:** hybrid (default) with abstain τ; circuit breaker; offline-first.
**Engines:** integrated EnhancedMirsymaHXAI; CFR short-circuit (opt-in); Final-Jupyter legacy adapter (opt-in).
**New:** canonical impossibility short-circuit (data/impossibility_rules.json).

## Quickstart
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt  # if present
# Optional runtime toggles
export MIRSYMA_USE_IMPOSS=1      # default ON
export MIRSYMA_USE_CFR=1         # enable CFR sub-check
export MIRSYMA_USE_FINAL_JUP=0   # legacy aux checker OFF by default
export MIRSYMA_TAU=0.82          # abstain threshold
python -c "from controller_online import MirsymaController; 
ctl=MirsymaController(mode='offline'); print(ctl.validate('FRAP governs criminal trials in district court.'))"
```

## Notebooks
- `notebooks/RUN_QA_EVALUATION.ipynb` — 100-example runner with saved `*_accuracy_metrics_unified.json`
- `notebooks/RUN_LEGALBENCH_HF.ipynb` — mini LegalBench runner/report
- `notebooks/RUN_CFR_GENERALIZATION.ipynb` — CFR train/test generalization pipeline

## Artifacts (examples)
- `artifacts/ablation/cfr100_three_way_after_rulepack_reloaded.json`
- `artifacts/ablation/cfr100_predictions.csv`

## Datasets
- `datasets/legalbench/cfr100.jsonl` (from your message; normalized)

## Security/Governance
- Audit log (JSONL), minimal RBAC skeleton.
