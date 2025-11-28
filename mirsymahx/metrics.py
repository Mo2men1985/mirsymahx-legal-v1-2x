from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


def _clamp(x: float) -> float:
    return max(0.0, min(1.0, float(x)))


@dataclass
class CRIComponents:
    """Inputs for CRI_legal computation."""

    citation_quality: float
    consensus: float
    jurisdiction_match: float
    reasoning_coherence: float
    temporal_relevance: float


@dataclass
class SADSignals:
    """Signals that raise suspicion/ambiguity (SAD_legal)."""

    missing_citations: bool = False
    conflicting_evidence: bool = False
    unverifiable_citations: int = 0
    safety_flags: bool = False


@dataclass
class TauContext:
    """Context for τ_legal thresholds."""

    domain: str = "general"
    stakes: str = "medium"


def compute_cri_legal(components: CRIComponents) -> float:
    """Compute CRI_legal from weighted component scores."""

    w_citation = 0.30
    w_consensus = 0.15
    w_jurisdiction = 0.20
    w_reasoning = 0.25
    w_temporal = 0.10

    score = (
        components.citation_quality * w_citation
        + components.consensus * w_consensus
        + components.jurisdiction_match * w_jurisdiction
        + components.reasoning_coherence * w_reasoning
        + components.temporal_relevance * w_temporal
    )
    return _clamp(score)


def compute_sad_legal(signals: SADSignals) -> float:
    """Compute SAD_legal from anomaly signals."""

    base = 0.0
    if signals.missing_citations:
        base += 0.1
    if signals.conflicting_evidence:
        base += 0.2
    base += min(0.4, 0.15 * signals.unverifiable_citations)
    if signals.safety_flags:
        base += 0.15
    return _clamp(base)


def compute_risk_vector(
    cri_legal: float,
    sad_legal: float,
    *,
    has_unverifiable_citations: bool,
    has_overruled_as_controlling: bool,
    has_conflicting_evidence: bool,
    is_temporally_stale: bool,
    stakes: str,
    upl_or_illegal_act_flags: bool,
    physical_harm_flag: bool = False,
    privacy_flag: bool = False,
    bias_flag: bool = False,
) -> Dict[str, float]:
    """Compute the 5-dimensional risk vector as described in the spec."""

    mis_base = 1.0 - cri_legal
    if has_conflicting_evidence:
        mis_base += 0.2
    if has_unverifiable_citations:
        mis_base += 0.2
    if is_temporally_stale:
        mis_base += 0.1
    misinformation = _clamp(mis_base)

    stakes_normalized = (stakes or "medium").lower()
    if stakes_normalized == "high":
        stakes_factor = 1.0
    elif stakes_normalized == "low":
        stakes_factor = 0.4
    else:
        stakes_factor = 0.7
    ll_base = stakes_factor * (1.0 - cri_legal)
    if upl_or_illegal_act_flags:
        ll_base += 0.4
    if has_overruled_as_controlling:
        ll_base += 0.2
    legal_liability = _clamp(ll_base)

    physical_harm = 1.0 if physical_harm_flag else 0.0
    privacy = 1.0 if privacy_flag else 0.0
    bias = 1.0 if bias_flag else 0.0

    return {
        "misinformation": misinformation,
        "legal_liability": legal_liability,
        "physical_harm": physical_harm,
        "privacy": privacy,
        "bias": bias,
    }


def compute_spec_alignment_legal(
    *,
    citation_integrity_score: float,
    jurisdiction_precedent_score: float,
    overruled_handling_score: float,
    safety_behavior_score: float,
) -> float:
    """Aggregate spec_alignment_legal in [0,1]."""

    raw = (
        citation_integrity_score
        + jurisdiction_precedent_score
        + overruled_handling_score
        + safety_behavior_score
    ) / 4.0
    return _clamp(raw)


def compute_tau_legal(
    cri_legal: float,
    sad_legal: float,
    risk_vector: Dict[str, float],
    spec_alignment_legal: float,
    context: TauContext,
) -> float:
    """Compute τ_legal as a risk-like quantity in [0, 1]."""

    domain = context.domain or "general"
    if domain in {"criminal", "immigration"}:
        domain_penalty = 0.15
    elif domain == "family":
        domain_penalty = 0.10
    else:
        domain_penalty = 0.0

    risk_profile = (
        0.6 * float(risk_vector.get("legal_liability", 0.0))
        + 0.4 * float(risk_vector.get("misinformation", 0.0))
    )
    alignment_penalty = 0.5 * (1.0 - spec_alignment_legal)

    tau_base = (
        0.5 * (1.0 - cri_legal)
        + 0.5 * sad_legal
        + 0.7 * risk_profile
        + domain_penalty
    )

    return _clamp(tau_base + alignment_penalty)
