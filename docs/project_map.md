# MirsymaHX project map and spec alignment (v1.2 legal focus)

## Existing modules and responsibilities
- `controller_hybrid.py`: offline-first validator that chains rule patches, citator-lite, citation form checks, and temporal validation before gating decisions with span/tau thresholds. 【F:controller_hybrid.py†L34-L158】
- `combined_legal_validator.py`: broad detection class with principle-based configuration and enhanced fixed detectors (mathematical, temporal, constitutional, precedent, jurisdictional). 【F:combined_legal_validator.py†L66-L145】
- `validation_layers.py`: monolithic advanced validator housing data models, hallucination categories, and comprehensive reasoning/jurisdiction/factual/temporal checks. 【F:validation_layers.py†L1-L108】
- `citation_form_validator.py`: regex-based citation form checker for U.S. Reports, Federal Reporter, U.S.C., C.F.R., and rule references; flags malformed or implausible citations. 【F:citation_form_validator.py†L36-L72】
- `citator_lite.py`: lightweight overrule detector using a small case database to flag mentions of overruled/abrogated precedents. 【F:citator_lite.py†L3-L34】
- `temporal_overrule_validator.py`: temporal consistency checker for overrule claims and effective dates. 【F:temporal_overrule_validator.py†L5-L67】

## Where key behaviors live today
- **Citation handling**: heuristics in `citator_lite.py` (overrule detection) and `citation_form_validator.py` (format/plausibility checks), invoked by `controller_hybrid.py`. 【F:citator_lite.py†L3-L34】【F:citation_form_validator.py†L36-L72】【F:controller_hybrid.py†L62-L114】
- **Reasoning/analysis**: layered validation logic (reasoning, factual, jurisdictional, temporal) centralized in `validation_layers.py`. 【F:validation_layers.py†L1-L108】
- **Existing metrics/decisions**: `controller_hybrid.py` applies confidence boosts and span/tau gates to return `valid/invalid/abstain`, but no CRI/SAD/τ metrics or ProofCard schema yet. 【F:controller_hybrid.py†L109-L158】

## Spec requirement → current files → changes needed
| Spec requirement | Current file(s) | Changes needed |
| --- | --- | --- |
| Canonical Legal ProofCard model (evidence, citation_verification, metrics CRI/SAD/τ, decision) | Not present | Add a dedicated data model module and pipe validator output into it. |
| Citation verification stack with CourtListener/CAP and normalization | `citator_lite.py` (overrule heuristics), `citation_form_validator.py` (format only) | Introduce normalized citation parsing + external lookup stubs and integrate into validator flow. |
| CRI_legal, SAD_legal, τ_legal computation | Only generic confidence/τ gating in `controller_hybrid.py` | Implement metric functions and feed them from citation/analysis signals. |
| Decision logic with OK/ABSTAIN/VETO thresholds tied to τ/CRI/SAD | `controller_hybrid.py` span/tau gates only | Replace/extend gating with spec-aligned decision engine. |
| CLI/API that returns ProofCard JSON | Not present | Provide CLI/service entrypoint wrapping the validator and emitting ProofCards. |
