
import os, re, asyncio
from typing import Any, Dict
from .citator_lite import CitatorLite
from .isotonic import IsotonicCalibrator
from .jurisdiction import JurisdictionAnalyzer

GOODLAW_PHRASES = re.compile(r"(?i)\b(good law|still (?:good|binding)|remains controlling|controls|binding authority|governs)\b")
TAU_ABSTAIN = 0.82
CAL_PATH = os.path.join("data","calibration","isotonic_calibrator.json")

def _normalize_result(r: Any) -> Dict[str, Any]:
    if isinstance(r, dict):
        return r
    return {"verdict":"invalid","confidence":0.5,"reasons":["non_dict_result"]}

def _count(lst):
    try:
        return len(lst) if isinstance(lst, list) else 0
    except Exception:
        return 0

def _score_layers(res: Dict[str, Any]) -> Dict[str, Any]:
    layers = res.get("layers", {})
    temporal = layers.get("temporal", {})
    imposs = layers.get("impossibility", {})
    citation = layers.get("citation_form", {})
    jur = layers.get("jurisdiction", {})
    citator = layers.get("citator", {})
    hard = False
    flags = 0.0
    if _count(temporal.get("violations", [])) > 0: flags += 1.0; hard = True
    if _count(imposs.get("flags", [])) > 0: flags += 1.0; hard = True
    if bool(citator.get("conflict")): flags += 1.0; hard = True
    if _count(jur.get("flags", [])) > 0: flags += 1.0; hard = True
    if _count(citation.get("issues", [])) > 0: flags += 0.5
    verdict = res.get("verdict","invalid").lower()
    if verdict == "invalid":
        conf = 0.98 if hard else 0.85
    elif verdict == "valid":
        conf = 0.90 if flags == 0 else 0.60
    else:
        conf = 0.50
    res["confidence"] = float(conf)
    return {"flags": flags, "hard": hard}

class CitatorAugmentedController:
    def __init__(self, base_controller):
        self.base = base_controller
        self.citator = CitatorLite(os.getcwd())
        self.juris = JurisdictionAnalyzer(os.getcwd())
        self.calibrator = None
        if os.path.exists(CAL_PATH):
            try:
                self.calibrator = IsotonicCalibrator.load(CAL_PATH)
            except Exception:
                self.calibrator = None

    def _base_validate_sync(self, text: str) -> Dict[str, Any]:
        if hasattr(self.base, "validate"):
            try:
                return self.base.validate(ai_response=text, context={"jurisdiction":"US"}, mode="comprehensive_context")
            except TypeError:
                try:
                    return self.base.validate(text)
                except Exception:
                    pass
            except Exception:
                pass
        return {}

    async def _base_validate_async(self, text: str) -> Dict[str, Any]:
        if hasattr(self.base, "validate_premium"):
            try:
                return await self.base.validate_premium(text)
            except Exception:
                pass
        if hasattr(self.base, "validate_fast"):
            try:
                return await self.base.validate_fast(text)
            except Exception:
                pass
        return self._base_validate_sync(text)

    def _apply_citator(self, text: str, res: Dict[str, Any]) -> None:
        layers = res.setdefault("layers", {})
        cl = layers.setdefault("citator", {})
        reasons = res.setdefault("reasons", [])
        evidence = res.setdefault("evidence", {})
        tokens = self.citator.scan_text(text)
        cl["tokens"] = tokens
        cl["signals"] = []
        for tok in tokens:
            for e in self.citator.treatments_for(tok):
                cl["signals"].append(f'{e.get("source")}→{e.get("target")}:{e.get("signal")}:{e.get("year")}')
        neg = self.citator.negative_for(tokens[0]) if tokens else []
        if neg and GOODLAW_PHRASES.search(text):
            res["verdict"] = "invalid"
            reasons.append("Citator conflict: good-law claim vs negative treatment")
            cl["conflict"] = True
        else:
            cl["conflict"] = False
        evidence.setdefault("normalized_citations", [])
        evidence["normalized_citations"].extend(tokens)

    def _apply_jurisdiction(self, text: str, res: Dict[str, Any]) -> None:
        layers = res.setdefault("layers", {})
        jl = layers.setdefault("jurisdiction", {})
        outcome = self.juris.analyze(text)
        flags = outcome.get("flags", [])
        notes = outcome.get("notes", [])
        if flags:
            jl["flags"] = flags
            res.setdefault("reasons", []).extend(flags[:2])
            res["verdict"] = "invalid"
        if notes:
            jl["notes"] = notes
        if outcome.get("tokens"):
            res.setdefault("evidence", {}).setdefault("hierarchy_edges", []).extend(outcome["tokens"])

    def _apply_calibration_and_abstain(self, res: Dict[str, Any]) -> None:
        _score_layers(res)
        raw = float(res.get("confidence", 0.5))
        cal = self.calibrator.predict(raw) if self.calibrator else raw
        res["calibrated_confidence"] = float(cal)
        res["abstain_threshold"] = TAU_ABSTAIN
        if res.get("verdict","invalid").lower() == "valid" and cal < TAU_ABSTAIN:
            res["verdict"] = "abstain"
            res.setdefault("reasons", []).append(f"Abstained: calibrated_confidence {cal:.2f} < τ={TAU_ABSTAIN}")

    def _apply_all(self, text: str, result: Dict[str, Any]) -> Dict[str, Any]:
        res = _normalize_result(result)
        self._apply_citator(text, res)
        self._apply_jurisdiction(text, res)
        self._apply_calibration_and_abstain(res)
        return res

    def validate(self, ai_response: str, *a, **k) -> Dict[str, Any]:
        return self._apply_all(ai_response, self._base_validate_sync(ai_response))

    async def validate_fast(self, ai_response: str, *a, **k) -> Dict[str, Any]:
        return self._apply_all(ai_response, await self._base_validate_async(ai_response))

def create_mirsyma_controller():
    tried = []
    base = None
    try:
        from controller_canonical import create_mirsyma_controller as factory
        base = factory()
    except Exception as e:
        tried.append(("controller_agentic.create_mirsyma_controller", repr(e)))
    if base is None:
        try:
            from combined_legal_validator import CombinedLegalValidator
            base = CombinedLegalValidator()
        except Exception as e:
            tried.append(("combined_legal_validator.CombinedLegalValidator", repr(e)))
    if base is None:
        try:
            from MirsymaHXAI_Final_jupyter import MirsymaHXAI
            base = MirsymaHXAI()
        except Exception as e:
            tried.append(("MirsymaHXAI_Final_jupyter.MirsymaHXAI", repr(e)))
    if base is None:
        raise RuntimeError("Failed to load base controller:\n" + "\n".join(f"- {x[0]} => {x[1]}" for x in tried))
    return CitatorAugmentedController(base)
