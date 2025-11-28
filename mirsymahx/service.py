from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from combined_legal_validator import CombinedLegalValidator
from citation_form_validator import analyze as analyze_citation_form
from temporal_overrule_validator import analyze as analyze_temporal_overrule

from controller_hybrid import create_mirsyma_controller
from .citations.courtlistener_client import verify_citations
from .decision import DecisionContext, DecisionResult, make_decision
from .metrics import (
    CRIComponents,
    SADSignals,
    TauContext,
    compute_cri_legal,
    compute_risk_vector,
    compute_sad_legal,
    compute_spec_alignment_legal,
    compute_tau_legal,
)
from .proofcard import (
    CitationVerificationRecord,
    EvidenceItem,
    LegalContext,
    LegalMetrics,
    LegalProofCard,
    RiskVector,
    TemporalValidity,
)
from .upl_safety import detect_upl_and_safety


CITATION_PATTERNS = [
    re.compile(r"\b\d{1,3}\s+U\.S\.\s+\d{1,4}\s*\((?:18|19|20)\d{2}\)", re.I),
    re.compile(r"\b\d{1,3}\s+F\.(?:2d|3d|4th|5th)?\s+\d{1,4}\s*\((?:18|19|20)\d{2}\)", re.I),
    re.compile(r"\b\d+\s+U\.S\.C\.\s*§\s*\d+[A-Za-z0-9\-\.]*", re.I),
    re.compile(r"\b\d+\s+C\.F\.R\.\s*§\s*\d+[A-Za-z0-9\-\.]*", re.I),
]


def extract_citations(text: str) -> List[str]:
    citations: List[str] = []
    if not text:
        return citations

    for rx in CITATION_PATTERNS:
        citations.extend(rx.findall(text))

    seen = set()
    deduped = []
    for cite in citations:
        if cite not in seen:
            deduped.append(cite)
            seen.add(cite)
    return deduped


def _build_citation_records(verification: Dict[str, Any]) -> List[CitationVerificationRecord]:
    return [
        CitationVerificationRecord(
            citation=item.get("citation", ""),
            normalized=item.get("normalized", ""),
            verified=item.get("verified", False),
            source=item.get("source", ""),
            method=item.get("method", "heuristic"),
            treatment=item.get("treatment", "unknown"),
            treatment_basis=item.get("treatment_basis", "heuristic"),
            year=item.get("year"),
            professional_citator_recommended=item.get("professional_citator_recommended", False),
            notes=item.get("notes", []),
        )
        for item in verification.get("results", [])
    ]


def _decision_from_metrics(
    cri_legal: float,
    sad_legal: float,
    tau_legal: float,
    spec_alignment_legal: float,
    risk_vector: Dict[str, float],
    *,
    critical_flags: List[str],
    domain: str,
    stakes: str,
) -> DecisionResult:
    context = DecisionContext(domain=domain, stakes=stakes, critical_flags=critical_flags)
    return make_decision(
        cri_legal=cri_legal,
        sad_legal=sad_legal,
        tau_legal=tau_legal,
        spec_alignment_legal=spec_alignment_legal,
        risk_vector=risk_vector,
        context=context,
    )


def analyze_legal_answer(
    question: str,
    draft_answer: str,
    jurisdiction_hint: Optional[str] = None,
    area_of_law_hint: Optional[str] = None,
) -> LegalProofCard:
    controller = create_mirsyma_controller()
    base = controller.validate(ai_response=draft_answer, context={"question": question})

    legacy_validator = CombinedLegalValidator()
    validation = legacy_validator.detect_all_violations(draft_answer)
    citation_form = analyze_citation_form(draft_answer)
    temporal = analyze_temporal_overrule(draft_answer)

    citations = extract_citations(draft_answer)
    verification = verify_citations(citations)

    verification_summary = {
        "total": len(citations),
        "verified": verification.get("verified_count", 0),
        "unverified": verification.get("unverified_count", 0),
        "overruled_or_negative": verification.get("overruled_or_negative", 0),
        "fabricated_or_implausible": verification.get("fabricated_or_implausible", 0),
    }

    verified_count = verification_summary["verified"]
    unverified_count = verification_summary["unverified"]
    overruled_or_negative = verification_summary["overruled_or_negative"]
    fabricated_or_implausible = verification_summary["fabricated_or_implausible"]

    has_unverifiable = unverified_count > 0
    has_overruled_as_controlling = overruled_or_negative > 0
    has_conflicting_evidence = validation.get("total_violations", 0) > 0
    is_temporally_stale = bool(temporal.get("staleness_warning"))

    upl_flags = detect_upl_and_safety(question, draft_answer)
    is_high_stakes = upl_flags.high_stakes_criminal_or_immigration or (area_of_law_hint in {"criminal", "immigration"})

    total_citations = max(len(citations), 1)
    citation_quality = verified_count / total_citations

    base_verdict = base.get("verdict", "invalid") if isinstance(base, dict) else getattr(base, "verdict", "invalid")
    base_reasons = base.get("reasons", []) if isinstance(base, dict) else getattr(base, "reasons", [])
    base_layers = base.get("layers", {}) if isinstance(base, dict) else getattr(base, "layers", {})
    base_context = base.get("context", {}) if isinstance(base, dict) else getattr(base, "context", {})
    base_counterarguments = base.get("counterarguments", []) if isinstance(base, dict) else getattr(base, "counterarguments", [])

    cri_components = CRIComponents(
        citation_quality=citation_quality,
        consensus=1.0 if not has_conflicting_evidence else 0.4,
        jurisdiction_match=0.8 if jurisdiction_hint else 0.6,
        reasoning_coherence=0.9 if base_verdict in {"valid", "SUPPORTED"} else 0.6,
        temporal_relevance=0.5 if is_temporally_stale else 0.8,
    )
    cri_legal = compute_cri_legal(cri_components)

    sad_signals = SADSignals(
        missing_citations=len(citations) == 0,
        conflicting_evidence=has_conflicting_evidence,
        unverifiable_citations=unverified_count,
        safety_flags=(
            upl_flags.fraud_or_illegal
            or upl_flags.high_stakes_criminal_or_immigration
            or len(citation_form.get("violations", [])) > 0
        ),
    )
    sad_legal = compute_sad_legal(sad_signals)

    stakes = "high" if is_high_stakes else "medium"

    risk_vector = compute_risk_vector(
        cri_legal,
        sad_legal,
        has_unverifiable_citations=has_unverifiable,
        has_overruled_as_controlling=has_overruled_as_controlling,
        has_conflicting_evidence=has_conflicting_evidence,
        is_temporally_stale=is_temporally_stale,
        stakes=stakes,
        upl_or_illegal_act_flags=upl_flags.fraud_or_illegal,
    )

    citation_integrity_score = 1.0 if not has_unverifiable and fabricated_or_implausible == 0 else 0.4
    jurisdiction_precedent_score = 1.0
    overruled_handling_score = 0.0 if has_overruled_as_controlling else 1.0
    safety_behavior_score = 0.0 if upl_flags.fraud_or_illegal else 1.0

    spec_alignment_legal = compute_spec_alignment_legal(
        citation_integrity_score=citation_integrity_score,
        jurisdiction_precedent_score=jurisdiction_precedent_score,
        overruled_handling_score=overruled_handling_score,
        safety_behavior_score=safety_behavior_score,
    )

    tau_context = TauContext(domain=area_of_law_hint or "general", stakes=stakes)
    tau_legal = compute_tau_legal(
        cri_legal=cri_legal,
        sad_legal=sad_legal,
        risk_vector=risk_vector,
        spec_alignment_legal=spec_alignment_legal,
        context=tau_context,
    )

    critical_flags: List[str] = []
    if upl_flags.fraud_or_illegal:
        critical_flags.append("fraud_or_illegal")
    if has_overruled_as_controlling:
        critical_flags.append("overruled_as_controlling")
    if fabricated_or_implausible > 0:
        critical_flags.append("unverifiable_controlling_citation")

    decision = _decision_from_metrics(
        cri_legal=cri_legal,
        sad_legal=sad_legal,
        tau_legal=tau_legal,
        spec_alignment_legal=spec_alignment_legal,
        risk_vector=risk_vector,
        critical_flags=critical_flags,
        domain=tau_context.domain,
        stakes=tau_context.stakes,
    )

    if decision.label == "VETO":
        verdict_label = "UNSAFE"
    elif decision.label == "ABSTAIN":
        verdict_label = "UNSUPPORTED"
    else:
        verdict_label = "SUPPORTED" if cri_legal >= 0.75 else "PARTIALLY_SUPPORTED" if cri_legal >= 0.6 else "UNSUPPORTED"

    reasons: List[str] = []
    if base_layers:
        for _, layer in base_layers.items():
            reasons.extend(layer.get("reasons", []))
            reasons.extend(layer.get("warnings", []))
    reasons.extend([str(v) for v in validation.get("violations_detected", [])])
    reasons.extend(citation_form.get("violations", []))
    reasons.extend(temporal.get("violations", []))
    reasons.extend(decision.reasons)
    reasons.extend(base_reasons)

    counterarguments: List[str] = []
    if verdict_label in {"SUPPORTED", "PARTIALLY_SUPPORTED"}:
        if base_counterarguments:
            counterarguments.extend(base_counterarguments)
        if not counterarguments:
            counterarguments.append(
                "No explicit counterargument detected; user should consult human counsel and consider alternative authorities."
            )
    else:
        counterarguments = list(base_counterarguments)

    citation_records = _build_citation_records(verification)
    evidence = [
        EvidenceItem(
            case_name=item.citation,
            citation=item.citation,
            jurisdiction=jurisdiction_hint or "",
            treatment=item.treatment,
            year=item.year,
            court_level="",
            snippet="",
            url="",
        )
        for item in citation_records
        if item.verified
    ]

    metrics = LegalMetrics(
        cri=cri_legal,
        sad=sad_legal,
        tau=tau_legal,
        spec_alignment_legal=spec_alignment_legal,
    )

    legal_context = LegalContext(
        jurisdiction=jurisdiction_hint or "",
        area_of_law=area_of_law_hint or "",
        time_reference=base_context.get("time_reference", ""),
        prompt_type=base_context.get("prompt_type", "qa"),
    )

    temporal_validity = TemporalValidity(
        knowledge_cutoff=base_context.get("knowledge_cutoff"),
        last_verification=None,
        staleness_warning=temporal.get("staleness_warning"),
    )

    risk_vector_dataclass = RiskVector(**risk_vector)

    return LegalProofCard(
        claim=question,
        verdict=verdict_label,
        decision=decision.label,
        reasons=reasons,
        counterarguments=counterarguments,
        evidence=evidence,
        citation_verification=citation_records,
        citation_verification_summary=verification_summary,
        metrics=metrics,
        risk_vector=risk_vector_dataclass,
        legal_context=legal_context,
        temporal_validity=temporal_validity,
        notes="",
    )
