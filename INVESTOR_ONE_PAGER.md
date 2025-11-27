# MirsymaHX — Investor One-Pager

## Problem
Enterprise LLMs **hallucinate**, creating legal/compliance risk. Current guardrails are brittle and opaque, failing to detect nuanced legal misstatements, wrong citations, and temporal conflicts.

## Solution
**MirsymaHX** is a legal hallucination detector/validator that:
- runs **offline**, **synchronously**, and deterministically;
- validates **citation form**, **temporal consistency**, and **domain policies**;
- unifies **retrieval** and **heuristics** with a high-recall ruleset.

## Why Now
LLMs are being deployed into legal-facing workflows; firms need **provable gates** that are fast, explainable, and easy to integrate.

## Secret Sauce
- **Layered validators**: citation-form, temporal overrules, domain positive controls.
- **Offline-first retrieval** with BM25 fallback and deterministic embedding reranker.
- **Sync facade**: one-line drop-in that makes the API production-safe in any runtime.

## Traction / Evidence (bundle)
- `compileall`: **green** across the codebase.
- `run_mirsyma_smoke.py`: sync, offline smoke writing artifacts.
- `tools/ci_domain_pos_controls.py`: CI gate to ensure gates stay green; JSON artifact produced.

## Demo Flow (2 minutes)
1. Run `python3 run_mirsyma_smoke.py` (prints JSON summary, writes artifact).
2. Show retrieval: `from retrieval import topk; topk("injunctions under rule 65")`.
3. Use the API: `MirsymaSync().validate("The Supreme Court has 15 justices.", {"domain":"law"})`.

## Moat
- High-recall rule coverage and legal-specific validators.
- Offline, zero-dependency baseline — deployable in regulated environments.
- Deterministic behavior suitable for CI/CD.

## Roadmap
- Expand domain packs (tax, securities, healthcare).
- Calibration data + metrics pack for public benchmarks.
- Optional cloud inference for heavier semantic validators (kept behind the same sync facade).

## Ask
- **Funding** to scale domain coverage and enterprise integrations.
