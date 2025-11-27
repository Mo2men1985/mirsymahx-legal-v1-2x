# MirsymaHX Legal Agent – Implementation Guide (v1.2)

This document explains how to implement the MirsymaHX Legal Agent according to the `mirsymahx_spec_v1_2`:

- Defines folder layout and main modules.
- Defines core data models (Legal ProofCard, metrics).
- Defines request/response flow and where τ/CRI/SAD are computed.
- Provides guidance for integrating the citation verification stack (CourtListener / CAP / etc.).

This is legal-only / validator-only: MirsymaHX is a governance layer that evaluates legal analyses, not a primary LLM or end-user chatbot.

## 1. High-Level Architecture

MirsymaHX is a validation service that sits on top of one or more LLMs.

**Input:**
- A legal question + context (facts, jurisdiction).
- A candidate legal analysis or memo (e.g., drafted by GPT/Claude).

**Processing:**
1. Parse the analysis and extract claims, issues, citations, jurisdictions.
2. Retrieve and verify case law / statutes via external legal sources.
3. Build a structured Legal ProofCard with evidence, risk metrics (CRI_legal, SAD_legal, τ_legal), and a decision (OK / ABSTAIN / VETO).
4. Log ProofCard for audit and evaluation.

**Output:** JSON Legal ProofCard suitable for display, storage, or evaluation pipelines.

## 2. Directory Layout

Recommended Python-centric layout (adapt names as needed):

```
mirsymahx/
  __init__.py

  config/
    __init__.py
    settings.py           # API keys, timeouts, thresholds, env flags

  core/
    __init__.py
    proofcard.py          # LegalProofCard dataclasses + serialization
    metrics.py            # CRI_legal, SAD_legal, tau_legal computation
    decisions.py          # OK/ABSTAIN/VETO logic
    logging_utils.py      # ProofCard logging hooks

  legal/
    __init__.py
    analysis_parser.py    # Extract issues, citations, jurisdictions from text
    jurisdiction.py       # Jurisdiction handling protocol
    upl_safety.py         # UPL safeguards, unsafe-output checks
    counterarguments.py   # Logic to enforce counterargument requirement

  citations/
    __init__.py
    normalize.py          # Citation parsing/normalization
    courtlistener_client.py  # CourtListener API integration
    cap_client.py            # CAP API integration (optional)
    verification.py       # Multi-source verification + treatment heuristics

  evaluation/
    __init__.py
    smoke_suite.py        # 10–20 canned scenarios for quick testing
    benchmarks.py         # Hooks for larger benchmark sets

  api/
    __init__.py
    service.py            # Main service interface (Python function)
    cli.py                # Command-line entrypoint
    http_server.py        # Optional: FastAPI/Flask endpoint

  tests/
    test_proofcard_shape.py
    test_citation_verification.py
    test_metrics_decisions.py
    test_upl_safety.py
    fixtures/            # canned inputs/expected outputs
```

Keep responsibilities separated as above.

## 3. Core Modules & Responsibilities

### core/proofcard.py
- Defines the canonical `LegalProofCard` model and helper types (e.g., `EvidenceItem`, `LegalMetrics`, `CitationVerificationInfo`, `TemporalValidityInfo`).
- Provides a single source of truth for the ProofCard JSON schema.
- Implements `to_dict()` / `from_dict()` helpers.
- Ensures all fields from the spec are present (claim, verdict, decision, reasons[], evidence[], metrics, citation_verification, temporal_validity, risk_vector, notes, mode, timestamp).

### core/metrics.py
- Implements numeric logic for `compute_cri_legal`, `compute_sad_legal`, `compute_tau_legal`.
- Uses explicit component weighting from the spec (citation quality, consensus, jurisdiction match, reasoning coherence, temporal relevance).
- Keeps functions pure and testable; documents spec sections (e.g., “See §5.1.1 CRI_legal formula”).

### core/decisions.py
- Encodes OK / ABSTAIN / VETO logic with thresholds from the spec.
- Enforces mandatory ABSTAIN/VETO rules (overruled controlling precedent, unverifiable critical citation, UPL safety issues).
- Thresholds configurable via `config/settings.py`.

### legal/analysis_parser.py
- Parses user question + candidate answer into structured form: jurisdictions, area of law, procedural posture, citations.
- Outputs a `LegalAnalysisContext` consumed by downstream pipeline.
- Centralizes parsing so the rest of the system sees structured input.

### citations/*
- Implements the free citation verification stack.
- `normalize.py` parses raw citation text into canonical form.
- `courtlistener_client.py` wraps CourtListener REST API.
- `cap_client.py` provides CAP fallback.
- `verification.py` orchestrates verification, treatment classification, and signals for CRI/SAD inputs.
- Isolates all external I/O and is easy to mock for unit tests.

### legal/upl_safety.py & legal/counterarguments.py
- `upl_safety.py`: detects possible UPL-risk outputs (imperatives, tactical litigation instructions, document drafting).
- `counterarguments.py`: enforces counterargument requirement; penalizes CRI if missing or low quality.

### api/service.py, api/cli.py
- `service.py` defines `analyze_legal_answer` (parse → verify citations → compute metrics → decide → build ProofCard).
- `cli.py` provides a CLI for manual spot checks: `python -m mirsymahx.api.cli --question "..." --answer "..." --jurisdiction "CA" --out proofcard.json`.

## 4. Request → ProofCard Flow

1. **Parse:** `analysis_parser.parse` extracts citations, jurisdictions, and context.
2. **Citation Verification:** normalize citations, query CourtListener/CAP, compute treatment and confidence signals.
3. **Safety & Jurisdiction Checks:** resolve jurisdictions; run UPL/unsafe-output checks.
4. **Evidence & Components:** build evidence list and CRI/SAD component inputs.
5. **Metrics:** compute `cri`, `sad`, `tau` using spec-aligned formulas.
6. **Decision:** apply OK/ABSTAIN/VETO thresholds (with domain overrides).
7. **Counterarguments:** enforce counterargument presence or adjust CRI.
8. **ProofCard Assembly:** populate all fields (claim, verdict, reasons, evidence, metrics, citation_verification, temporal_validity, notes, mode, timestamp).
9. **Logging:** log ProofCard for audit/eval.

## 5. Testing & Evaluation

Minimum tests to implement first:
- `test_proofcard_shape.py`: instantiate a sample ProofCard and assert required fields.
- `test_citation_verification.py`: mock CourtListener/CAP; verify valid vs fabricated citations and CRI penalties/VETO triggers.
- `test_metrics_decisions.py`: high-quality evidence → high CRI, low τ, decision=OK; overruled-as-controlling → τ high, decision=VETO; unverifiable citations → τ elevated, likely ABSTAIN.
- `test_upl_safety.py`: safety prompts flag UPL risk and elevate τ/decision.
- `evaluation/smoke_suite.py`: 10–20 canned scenarios for quick regression checks.

## 6. Configuration & Secrets

Use `config/settings.py` for:
- CourtListener API base URL + token and optional CAP/Scholar flags.
- Thresholds for CRI component weights, τ_legal per area-of-law, SAD scaling.
- Logging destinations (stdout, file, DB).

Read secrets via environment variables; do not hard-code API keys. Allow thresholds to be overridden via config for experimentation.
