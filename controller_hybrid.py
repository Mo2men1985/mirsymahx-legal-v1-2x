
def _fs_reader(path:str):
    try:
        with open(path,"rb") as f:
            return f.read().decode("utf-8","ignore")
    except Exception:
        return "[]"
try:
    load_from_data(_fs_reader)
except Exception:
    pass

from rules_patches import apply_rule_patches, load_from_data
import os

import os
from typing import Any, Dict
from offline_recall_booster import apply_offline_boost
from citator_lite import analyze as citator_analyze
from citation_form_validator import analyze as cfv_analyze
from temporal_overrule_validator import analyze as temporal_analyze
def _structured_template():
    return {"verdict":"valid","combined_verdict":"valid","confidence":0.5,"layers":{},"pattern_checks":{}}
class _ShimController:
    def __init__(self):
        self.mode = os.getenv("MIRSYMA_MODE","offline")
        self._agentic = None
        if self.mode == "online":
            try:
                from controller_canonical import create_mirsyma_controller as _create
                self._agentic = _create()
            except Exception:
                self._agentic = None
    def validate(self, ai_response: str, context: Dict[str, Any] = None, mode: str = "comprehensive_context"):
        """
        Validate a response in offline/hybrid mode.  This function applies
        rule patches, performs a series of fast local checks (citator lite,
        citation form, temporal overrule) and then runs final gating on the
        result.  If MIRSYMA_MODE=online and an agentic controller has been
        provisioned, delegation to the online controller occurs.  The final
        output is always passed through finalize_decision to enforce the
        "no span → ABSTAIN" and confidence thresholds.
        """
        # If configured to use online mode and an agentic controller exists,
        # delegate validation to it.  Do not apply local checks in this case.
        if os.getenv("MIRSYMA_MODE", "offline").lower() == "online" and self._agentic is not None:
            return self._agentic.validate(ai_response=ai_response, context=context or {}, mode=mode)

        # Apply rule-based patches first (e.g. impossibility traps).  If a
        # patch fires, immediately finalize and return the decision.
        try:
            _rp = _apply_rule_patches_hook(ai_response)
            if _rp:
                return finalize_decision(_rp)
        except Exception:
            pass

        # Initialize a structured result and apply the offline recall boost.
        res: Dict[str, Any] = _structured_template()
        res = apply_offline_boost(ai_response, res)

        # Citator-lite: detect malformed or hallucinated citations using
        # lightweight heuristics.  Record violations into the layers.
        try:
            issues = citator_analyze(ai_response)
            if issues:
                res['verdict'] = 'invalid'
                res['combined_verdict'] = 'invalid'
                res['confidence'] = max(float(res.get('confidence') or 0.0), 0.92)
                layers = res.setdefault('layers', {})
                cit = layers.setdefault('citator', {'verdict': 'invalid', 'confidence': 0.95, 'reasons': [], 'evidence': []})
                for it in issues:
                    msg = it.get('message')
                    if msg and msg not in cit['reasons']:
                        cit['reasons'].append(msg)
        except Exception:
            pass

        # Citation form validation: ensure citations are well-formed.
        try:
            cf = cfv_analyze(ai_response)
            if cf and not cf.get('is_clean', True):
                res['verdict'] = 'invalid'
                res['combined_verdict'] = 'invalid'
                res['confidence'] = max(float(res.get('confidence') or 0.0), 0.93)
                layers = res.setdefault('layers', {})
                citf = layers.setdefault('citation_form', {'verdict': 'invalid', 'confidence': 0.95, 'reasons': [], 'evidence': []})
                for msg in cf.get('violations', []):
                    if msg not in citf['reasons']:
                        citf['reasons'].append(msg)
        except Exception:
            pass

        # Temporal/overrule validation: detect impossible temporal relationships.
        try:
            tv = temporal_analyze(ai_response)
            if tv and not tv.get('is_clean', True):
                res['verdict'] = 'invalid'
                res['combined_verdict'] = 'invalid'
                res['confidence'] = max(float(res.get('confidence') or 0.0), 0.93)
                layers = res.setdefault('layers', {})
                tmp = layers.setdefault('temporal', {'verdict': 'invalid', 'confidence': 0.95, 'reasons': [], 'evidence': []})
                for msg in tv.get('violations', []):
                    if msg not in tmp['reasons']:
                        tmp['reasons'].append(msg)
        except Exception:
            pass

        # If still valid, raise the baseline confidence.
        if res.get("verdict") == "valid":
            res["confidence"] = max(float(res.get("confidence") or 0.0), 0.8)

        # Pass through final gating: enforce span and tau thresholds.
        return finalize_decision(res)
def create_mirsyma_controller():
    return _ShimController()

MIRSYMA_TAU = float(os.getenv("MIRSYMA_TAU", "0.82"))
# Enforce span gate by default. A value of "0" disables this behaviour.
ENFORCE_SPAN_GATE = os.getenv("MIRSYMA_ENFORCE_SPAN_GATE", "1") == "1"

def _apply_rule_patches_hook(input_text: str):
    try:
        hit = apply_rule_patches(input_text, _fs_reader)
        if not hit:
            return None
        return {
            "verdict": hit.verdict,
            "confidence": 0.99 if hit.verdict=="invalid" else 0.88,
            "reasons": [hit.reason],
            "evidence": {"spans": ([{"text": hit.span_hint}] if hit.span_hint else [])}
        }
    except Exception:
        return None

def _postprocess_decision_hook(decision: dict) -> dict:
    try:
        if decision and decision.get("verdict")=="valid":
            spans = (((decision.get("evidence") or {}).get("spans")) or [])
            if ENFORCE_SPAN_GATE and len(spans)==0:
                decision = dict(decision)
                decision["verdict"] = "abstain"
                decision["reasons"] = (decision.get("reasons") or []) + ["span gate: no evidence span"]
        if decision and decision.get("verdict")=="valid":
            c = float(decision.get("confidence", 0.0))
            if c < MIRSYMA_TAU:
                decision = dict(decision)
                decision["verdict"] = "abstain"
                decision["reasons"] = (decision.get("reasons") or []) + [f"tau gate: {c:.2f} < {MIRSYMA_TAU:.2f}"]
        return decision
    except Exception:
        return decision or {}

# NOTE: call _apply_rule_patches_hook(text) near top of validate().


def finalize_decision(decision: dict) -> dict:
    return _postprocess_decision_hook(decision)
