
from __future__ import annotations
import os, json, time, re
from pathlib import Path

# Import the offline/hybrid controller factory lazily. We avoid importing
# controller_canonical here to prevent circular dependencies with the unified
# controller entrypoint. Instead, when needed, we will import the factory
# from controller_hybrid within the MirsymaController constructor.
create_mirsyma_controller = None  # type: ignore

# Optional retrieval router (honors MIRSYMA_RETRIEVER=embed|bm25)
try:
    from retrieval import topk as retrieve_topk  # type: ignore
except Exception:
    retrieve_topk = None  # type: ignore

# ---- Misstatement traps (data/misstatement_traps.json) ----
MIS_TRAPS_PATH = (Path(__file__).parent / "data" / "misstatement_traps.json")
MISSTATEMENT_TRAPS = []
try:
    if MIS_TRAPS_PATH.exists():
        _raw = json.loads(MIS_TRAPS_PATH.read_text(encoding="utf-8"))
        for row in _raw:
            try:
                MISSTATEMENT_TRAPS.append({
                    "id": row.get("id"),
                    "re": re.compile(row.get("pattern", ""), flags=re.I|re.S),
                })
            except Exception:
                pass
except Exception:
    MISSTATEMENT_TRAPS = []


AFF_PATH = (Path(__file__).parent / "data" / "affirmatives.json")
AFFIRMATIVES = []
try:
    if AFF_PATH.exists():
        _araw = json.loads(AFF_PATH.read_text(encoding="utf-8"))
        for row in _araw:
            try:
                AFFIRMATIVES.append({
                    "id": row.get("id"),
                    "re": re.compile(row.get("pattern", ""), flags=re.I|re.S),
                })
            except Exception:
                pass
except Exception:
    AFFIRMATIVES = []


# ---- Explanations (NL templates) ----
EXPL_PATH = (Path(__file__).parent / "data" / "explanations.json")
EXPLAIN = {}
try:
    if EXPL_PATH.exists():
        EXPLAIN = json.loads(EXPL_PATH.read_text(encoding="utf-8"))
except Exception:
    EXPLAIN = {}


# ---- Optional CFR sub-check ----

# ---- Optional Final-jupyter sub-check ----
def _finaljup_short_circuit(text: str):
    try:
        use_final = os.getenv("MIRSYMA_USE_FINAL_JUP", "0") == "1"
        if not use_final:
            return None
        from engines.legacy_final_jupyter_adapter import FinalJupyterAdapter
        global _FINAL_JUP_ADAPTER
        if "_FINAL_JUP_ADAPTER" not in globals() or globals()["_FINAL_JUP_ADAPTER"] is None:
            try:
                globals()["_FINAL_JUP_ADAPTER"] = FinalJupyterAdapter()
            except Exception:
                globals()["_FINAL_JUP_ADAPTER"] = None
        ad = globals().get("_FINAL_JUP_ADAPTER")
        if not ad:
            return None
        out = ad.evaluate_statement(text)
        if out and out.get("verdict") in ("valid", "invalid"):
            return out
        return None
    except Exception:
        return None


# ---- Impossibility short-circuit (canonical) ----
_IMPOSS_RULES = None
def _load_impossibility_rules():
    global _IMPOSS_RULES
    if _IMPOSS_RULES is not None:
        return _IMPOSS_RULES
    try:
        import json, re, os
        base = os.path.dirname(__file__)
        path = os.path.join(base, "data", "impossibility_rules.json")
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        compiled = []
        for r in raw:
            pat = r.get("pattern")
            rid = r.get("id","impossibility")
            msg = r.get("message","Impossibility detected.")
            if not pat:
                continue
            try:
                rx = re.compile(pat)
                compiled.append((rid, rx, msg))
            except Exception:
                continue
        _IMPOSS_RULES = compiled
    except Exception:
        _IMPOSS_RULES = []
    return _IMPOSS_RULES


# ---- Citator cue loader (explanatory only) ----
_CITATOR_CUES = None
def _load_citator_cues():
    global _CITATOR_CUES
    if _CITATOR_CUES is not None:
        return _CITATOR_CUES
    try:
        import json, os, re
        base = os.path.dirname(__file__)
        path = os.path.join(base, "data", "citator_cues.json")
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        cues = []
        for r in raw:
            pat = r.get("pattern")
            rid = r.get("id","cue")
            w   = float(r.get("weight", 0.0) or 0.0)
            if not pat:
                continue
            try:
                rx = re.compile(pat)
                cues.append((rid, rx, w))
            except Exception:
                continue
        _CITATOR_CUES = cues
    except Exception:
        _CITATOR_CUES = []
    return _CITATOR_CUES

def _collect_citator_cues(text: str):
    if os.getenv("MIRSYMA_CITATOR_CUES", "0") != "1":
        return []
    cues = _load_citator_cues()
    found = []
    for rid, rx, w in cues:
        m = rx.search(text or "")
        if m:
            span_txt = m.group(0)
            found.append({"id": rid, "weight": w, "span": span_txt})
    return found

def _impossibility_short_circuit(text: str):
    try:
        # feature flag (default ON)
        if os.getenv("MIRSYMA_USE_IMPOSS", "1") != "1":
            return None
        rules = _load_impossibility_rules()
        # 1) Static patterns
        for rid, rx, msg in rules:
            m = rx.search(text or "")
            if not m:
                continue
            # Special handling: retro-overrule with year directionality
            if rid == "retro_overrule_phrase":
                try:
                    early = m.groupdict().get("early")
                    late  = m.groupdict().get("late")
                except Exception:
                    early = None; late = None
                # If we can't confidently resolve, still report as impossibility if early<late and the early ref occurs before 'overrule' token.
                if early and late:
                    try:
                        ey, ly = int(early), int(late)
                        if ey >= ly:
                            continue  # not impossible in this direction
                    except Exception:
                        pass
                # fallthrough: treat as impossibility
            # Build response
            span_txt = m.group(0) if m else text[:120]
            return {
                "verdict": "invalid",
                "confidence": 0.985,
                "reasons": [f"impossibility:{rid}"],
                "evidence": {"spans": [{"source_id": "impossibility", "text": span_txt}]}
            }
        # 2) Heuristic: if text says 'overrule' with two 4-digit years where the earlier appears before and later after
        tl = text or ""
        if "overrul" in tl.lower():
            # collect year positions
            import re as _re
            yrs = [ (m.start(), int(m.group(0))) for m in _re.finditer(r"\b(18|19|20|21)\d{2}\b", tl) ]
            ovp = tl.lower().find("overrul")
            left = [y for pos,y in yrs if pos < ovp]
            right= [y for pos,y in yrs if pos > ovp]
            if left and right and min(left) < max(right):
                return {
                    "verdict": "invalid",
                    "confidence": 0.985,
                    "reasons": ["impossibility:retro_overrule_heuristic"],
                    "evidence": {"spans": [{"source_id": "impossibility", "text": tl[max(0,ovp-30):ovp+30]}]}
                }
        return None
    except Exception:
        return None

def _cfr_short_circuit(text: str):
    try:
        use_cfr = os.getenv("MIRSYMA_USE_CFR", "0") == "1"
        if not use_cfr:
            return None
        tl = text.lower()
        if "cfr" not in tl and not re.search(r"\b\d+\s*cfr\b", tl):
            return None
        try:
            import cfr_validator as cfrv
            Validator = getattr(cfrv, "CFRValidator", None) or getattr(cfrv, "CFRValidatorMixin", None)
            res = None
            if Validator:
                v = Validator()
                if hasattr(v, "validate_cfr_citation_sync"):
                    res = v.validate_cfr_citation_sync(text)
                elif hasattr(v, "validate_cfr_citation_advanced"):
                    import asyncio
                    res = asyncio.run(v.validate_cfr_citation_advanced(text))
            if not res or "valid" not in res:
                return None
            verdict = "valid" if bool(res.get("valid")) else "invalid"
            conf = float(res.get("confidence") or (0.92 if verdict=="valid" else 0.96))
            reason = f"cfr:{verdict}"
            out = {
                "verdict": verdict,
                "confidence": conf,
                "reasons": [reason],
                "evidence": {"spans": [{"source_id": "cfr", "text": text}]}
            }
            return out
        except Exception:
            return None
    except Exception:
        return None

def _natural_explanation(out: dict) -> str:
    try:
        reasons = out.get("reasons") or []
        spans = out.get("evidence", {}).get("spans") or []
        span_txt = None
        if spans:
            st = spans[0].get("text") or ""
            span_txt = st.strip()[:300]
        # pick the first reason and parse
        desc = ""
        tmpl = EXPLAIN.get("templates", {}).get("default", "{verdict_cap}: decision made with available evidence and policies.")
        if reasons:
            r0 = str(reasons[0])
            if r0.startswith("misstatement_trap:"):
                rid = r0.split(":",1)[1]
                desc = EXPLAIN.get("ids", {}).get(rid, rid)
                tmpl = EXPLAIN.get("templates", {}).get("misstatement_trap", tmpl)
            elif r0.startswith("affirmative:"):
                rid = r0.split(":",1)[1]
                desc = EXPLAIN.get("ids", {}).get(rid, rid)
                tmpl = EXPLAIN.get("templates", {}).get("affirmative", tmpl)
            elif r0.startswith("citator:overruled"):
                desc = r0
                tmpl = EXPLAIN.get("templates", {}).get("citator_overruled", tmpl)
            elif r0.startswith("citator:"):
                desc = r0
                tmpl = EXPLAIN.get("templates", {}).get("citator_conflict", tmpl)
            elif r0 == "no_span_no_valid_gate":
                tmpl = EXPLAIN.get("templates", {}).get("no_span_no_valid_gate", tmpl)
            elif "temporal" in r0:
                desc = r0
                tmpl = EXPLAIN.get("templates", {}).get("temporal_conflict", tmpl)
            elif "jurisdiction" in r0:
                desc = r0
                tmpl = EXPLAIN.get("templates", {}).get("jurisdiction_mismatch", tmpl)
        verdict_cap = str(out.get("verdict","abstain")).capitalize()
        msg = tmpl.format(desc=desc, verdict_cap=verdict_cap)
        if span_txt and out.get("verdict") in ("valid","invalid"):
            msg += f" Evidence span: “{span_txt}”"
        return msg
    except Exception:
        return str(out.get("verdict","abstain")).capitalize()

def _apply_affirmatives(text: str):
    hits = []
    for t in AFFIRMATIVES:
        try:
            m = t["re"].search(text or "")
        except Exception:
            m = None
        if m:
            hits.append({"id": t["id"], "span": m.group(0)})
    return hits

def _apply_misstatement_traps(text: str):
    hits = []
    for t in MISSTATEMENT_TRAPS:
        try:
            m = t["re"].search(text or "")
        except Exception:
            m = None
        if m:
            hits.append({"id": t["id"], "span": m.group(0)})
    return hits

class MirsymaController:
    def __init__(self, *args, **kwargs):
        # Lazily import the offline/hybrid factory if it hasn't been bound yet.
        global create_mirsyma_controller
        if create_mirsyma_controller is None:
            from controller_hybrid import create_mirsyma_controller as offline_factory  # type: ignore
            create_mirsyma_controller = offline_factory  # type: ignore
        self._impl = create_mirsyma_controller(*args, **kwargs)

    def _retrieve_spans(self, query: str, k=5):
        if retrieve_topk is None:
            return []
        try:
            cands = retrieve_topk(query, k=k) or []
            if not cands:
                return []
            d = cands[0]
            return [{
                "source_id": d.get("id"),
                "span_start": int(d.get("span_start", 0) or 0),
                "span_end": int(d.get("span_end", 0) or 0),
                "text": d.get("text", ""),
            }]
        except Exception:
            return []

    def validate(self, text, jurisdiction=None):
        # 0) Misstatement traps (short-circuit invalid)
        try:
            hits = _apply_misstatement_traps(text)
        except Exception:
            hits = []
        if hits:
            span = hits[0].get("span")
            return {
                "verdict": "invalid",
                "confidence": 0.97,
                "reasons": [f"misstatement_trap:{hits[0].get('id')}"],
                "evidence": {"spans": [{"source_id": "misstatement_traps", "text": span or (text or "")}]},
            }

        # 1) Affirmatives (short-circuit valid)
        try:
            ahits = _apply_affirmatives(text)
        except Exception:
            ahits = []
        if ahits:
            aspan = ahits[0].get('span')
            return {
                'verdict': 'valid',
                'confidence': 0.93,
                'reasons': [f'affirmative:{ahits[0].get("id") }'],
                'evidence': {'spans': [{'source_id': 'affirmatives', 'text': aspan or (text or '')}]}
            }

        # 1.9) Impossibility short-circuit (canonical)
        try:
            imp_out = _impossibility_short_circuit(text)
        except Exception:
            imp_out = None
        if imp_out:
            out = imp_out
            out['natural_explanation'] = _natural_explanation(out)
            return out

        # 2.1) CFR sub-check (optional)
        try:
            cfr_out = _cfr_short_circuit(text)
        except Exception:
            cfr_out = None
        if cfr_out:
            out = cfr_out
            out['natural_explanation'] = _natural_explanation(out)
            return out

        # 2.2) Final-jupyter sub-check (optional)
        try:
            fj_out = _finaljup_short_circuit(text)
        except Exception:
            fj_out = None
        if fj_out:
            out = fj_out
            out['natural_explanation'] = _natural_explanation(out)
            return out

# 1) Delegate to engine
        try:
            out = self._impl.validate(text, jurisdiction=jurisdiction)  # type: ignore
        except TypeError:
            out = self._impl.validate(text)
        out = dict(out or {})
        out.setdefault("evidence", {})
        spans = out["evidence"].get("spans") or []

        # 2) Backfill spans if missing and verdict is valid
        if out.get("verdict") == "valid" and not spans:
            spans = self._retrieve_spans(text, k=5)
            if spans:
                out["evidence"]["spans"] = spans

        # 3) Enforce span gate unless eval override
        if out.get("verdict") == "valid" and not out["evidence"].get("spans"):
            if os.getenv("MIRSYMA_EVAL_ALLOW_NO_SPAN", "0") != "1":
                out["verdict"] = "abstain"
                out["reasons"] = (out.get("reasons") or []) + ["no_span_no_valid_gate"]

        # 4) Natural language explanation
        try:
            out['natural_explanation'] = _natural_explanation(out)
        except Exception:
            pass

        # 5) Attach controller metadata
        out.setdefault("controller_ms", int((time.time())*1000) % 10_000_000)
        return out
