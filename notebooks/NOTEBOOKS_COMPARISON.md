# Notebooks Comparison

**From MSLORIGINAL (first ZIP):**
- `OPENAIRUN.ipynb` — real runner with executed cells and produced artifacts.

**From patched package (second ZIP):**
- `Untitled.ipynb` — minimal 1–2 cells, not a real orchestration runner.

**What we provide now:**
- `RUN_100_TEXTS.ipynb` — robust 100-statements batch runner.
- `RUN_QA_EVALUATION.ipynb` — Q&A evaluation with OpenAI-backed generation (if available) or a local fallback.
- `RUN_LEGALBENCH_HF.ipynb` — LegalBench subset runner via Hugging Face `datasets` (requires internet and an HF token for gated datasets).

All three notebooks save artifacts in the project `artifacts/` folder.
