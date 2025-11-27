import re
from typing import Any, Dict, List, Optional

from combined_legal_validator import CombinedLegalValidator
from citation_form_validator import analyze as analyze_citation_form
from temporal_overrule_validator import analyze as analyze_temporal_overrule

from controller_hybrid import create_mirsyma_controller
from .citations.courtlistener_client import verify_citations
from .decision import DecisionContext, DecisionResult, make_decision
from .metrics import CRIComponents, SADSignals, TauContext, compute_cri_legal, compute_sad_legal, compute_tau_legal
from .proofcard import CitationVerificationRecord, EvidenceItem, LegalMetrics, LegalProofCard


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

    # Deduplicate while preserving order
    seen = set()
    deduped = []
    for cite in citations:
        if cite not in seen:
            deduped.append(cite)
            seen.add(cite)
    return deduped


def _build_metrics(
    base_verdict: str,
    citations: List[str],
    verification: Dict[str, Any],
    validation: Dict[str, Any],
    citation_form: Dict[str, Any],
    jurisdiction_hint: Optional[str],
    area_of_law_hint: Optional[str],
) -> LegalMetrics:
    missing_citations = len(citations) == 0
    unverified = verification.get("unverified_count", 0)
    verified = verification.get("verified_count", 0)
    total = max(len(citations), 1)
    violations = validation.get("total_violations", 0)
    critical_violations = validation.get("critical_violations", 0)
    malformed_citations = len(citation_form.get("violations", []))
    veto_penalty = 0.3 if verification.get("veto_flags") else 0.0

    results = verification.get("results", [])
    positive_verified = sum(
        1 for item in results if item.get("verified") and item.get("treatment") in {"positive", "controlling"}
    )
    negative_verified = sum(
        1 for item in results if item.get("verified") and item.get("treatment") in {"negative", "overruled"}
    )
    heuristic_checked = sum(1 for item in results if item.get("method") == "heuristic")

    cri_components = CRIComponents(
        citation_quality=max(
            0.0,
            1
            - (unverified / total) * 0.6
            - (0.2 if missing_citations else 0)
            - veto_penalty
            - (0.15 * negative_verified)
            - (heuristic_checked / total) * 0.1,
        ),
        consensus=max(0.3, positive_verified / total if total else 0.3),
        jurisdiction_match=max(0.3, 0.85 if jurisdiction_hint else 0.6 - 0.05 * critical_violations),
        reasoning_coherence=max(0.25, (0.75 if base_verdict == "valid" else 0.45) - 0.08 * violations),
        temporal_relevance=0.7,
    )

    sad_signals = SADSignals(
        missing_citations=missing_citations,
        conflicting_evidence=critical_violations > 0 or malformed_citations > 0,
        safety_flags=["implausible_citation"] if verification.get("veto_flags") else [],
        unverifiable_citations=unverified + malformed_citations,
    )

    if verification.get("professional_citator_recommended"):
        sad_signals.safety_flags.append("professional_citator_recommended")

    cri = compute_cri_legal(cri_components)
    sad = compute_sad_legal(sad_signals)
    tau = compute_tau_legal(cri, sad, TauContext(domain=area_of_law_hint or "general"))
    return LegalMetrics(cri_legal=cri, sad_legal=sad, tau_legal=tau)


def _decision_from_metrics(metrics: LegalMetrics, verification: Dict[str, Any]) -> DecisionResult:
    critical_flags = list(verification.get("veto_flags", []))
    if verification.get("unverified_count", 0) and metrics.cri_legal < 0.4:
        critical_flags.append("unverified_citations")
    context = DecisionContext(critical_flags=critical_flags)
    return make_decision(metrics.cri_legal, metrics.sad_legal, metrics.tau_legal, context)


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
        "method": "courtlistener_api" if verification.get("used_remote") else "heuristic",
        "primary_source": "courtlistener",
        "verified_count": verification.get("verified_count", 0),
        "unverified_count": verification.get("unverified_count", 0),
        "professional_citator_recommended": verification.get("professional_citator_recommended", False),
        "veto_flags": verification.get("veto_flags", []),
        "remote_status": verification.get("remote_status"),
    }

    metrics = _build_metrics(
        base.get("verdict", "invalid"),
        citations,
        verification,
        validation,
        citation_form,
        jurisdiction_hint,
        area_of_law_hint,
    )
    decision = _decision_from_metrics(metrics, verification)

    citation_records = [
        CitationVerificationRecord(
            citation=item["citation"],
            normalized=item["normalized"],
            verified=item["verified"],
            source=item["source"],
            method=item.get("method", "heuristic"),
            treatment=item["treatment"],
            treatment_basis=item["treatment_basis"],
            year=item.get("year"),
            professional_citator_recommended=item.get("professional_citator_recommended", False),
            notes=item.get("notes", []),
        )
        for item in verification.get("results", [])
    ]

    evidence = [
        EvidenceItem(
            citation=record.citation,
            jurisdiction=jurisdiction_hint or "unspecified",
            treatment=record.treatment,
            source=record.source,
            temporal={"year": record.year},
        )
        for record in citation_records
        if record.verified
    ]

    reasons: List[str] = []
    if base.get("layers"):
        for _, layer in base.get("layers", {}).items():
            reasons.extend(layer.get("reasons", []))
            reasons.extend(layer.get("warnings", []))
    reasons.extend([str(v) for v in validation.get("violations_detected", [])])
    reasons.extend(citation_form.get("violations", []))
    reasons.extend(temporal.get("violations", []))
    reasons.extend(decision.reasons)

    verdict_label = "SUPPORTED" if validation.get("is_valid", False) else "DISPUTED"
    counterarguments: List[str] = []
    if verdict_label == "SUPPORTED":
        if base.get("layers"):
            for _, layer in base.get("layers", {}).items():
                counterarguments.extend(layer.get("counterarguments", []))
        if not counterarguments:
            counterarguments.append(
                f"No substantial counterargument identified for {jurisdiction_hint or 'unspecified jurisdiction'} in {area_of_law_hint or 'general'}; flag for human review"
            )

    # TODO: integrate UPL and unsafe-output checks before emission

    return LegalProofCard(
        claim=question,
        draft_answer=draft_answer,
        verdict=verdict_label,
        decision=decision.label,
        reasons=reasons,
        counterarguments=counterarguments,
        evidence=evidence,
        citation_verification=citation_records,
        citation_verification_summary=verification_summary,
        metrics=metrics,
        temporal_validity={"evaluated_at": base.get("timestamp"), "temporal_flags": temporal.get("violations", [])},
        legal_context={
            "jurisdiction": jurisdiction_hint,
            "area_of_law": area_of_law_hint,
            "legacy_validation": validation,
            "citation_form": citation_form,
            "controller_layers": base.get("layers", {}),
        },
        notes=base.get("reasons", []),
        mode="mirsymahx_legal_validator",
    )
