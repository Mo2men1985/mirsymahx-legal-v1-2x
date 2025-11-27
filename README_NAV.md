# Investor Navigation

## P7.D–G Patch
- Adds **local tiny NLI**, **committee v2**, **API≡CLI parity artifact**, and **Docker/CI** packaging.
- Use via:
```bash
export MIRSYMA_NLI_PROVIDER=tiny
export MIRSYMA_COMMITTEE_V2=1
python scripts/calibrate_nli_tiny.py
python scripts/api_cli_parity.py --limit 100 && open artifacts/badges/api_cli_parity.svg
docker compose up -d
```

## P8 — Close-the-gap tranche
- **HF NLI provider (optional)**: `nli_providers/hf_nli.py` (uses transformers if installed). Select via `MIRSYMA_NLI_PROVIDER=hf`.
- **Committee v3 (4-path)**: default + alt + tiny + (optional) HF; agreement-weighted severity.
- **Span-level alignment**: `tools/span_alignment.py`; detectors enrich evidence with token/offset matches.
- **Connector wrappers**: fixture-first cache for EyeCite/CourtListener under `connectors/cache_wrappers.py`.
- **Investor charts**: severity distribution & parity already in deck; alignment coverage can be charted via existing scripts.
- All changes are additive and keep P7 behavior stable; HF path is optional and safe when deps absent.
