from dataclasses import dataclass, field
from typing import List


@dataclass
class CRIComponents:
    """Inputs for CRI_legal computation (see spec §5.1.1)."""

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
    safety_flags: List[str] = field(default_factory=list)
    unverifiable_citations: int = 0


@dataclass
class TauContext:
    """Context for τ_legal thresholds."""

    domain: str = "general"
    stakes: str = "standard"


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


def compute_cri_legal(components: CRIComponents) -> float:
    weights = {
        "citation_quality": 0.32,
        "consensus": 0.18,
        "jurisdiction_match": 0.2,
        "reasoning_coherence": 0.2,
        "temporal_relevance": 0.1,
    }
    weighted_sum = (
        components.citation_quality * weights["citation_quality"]
        + components.consensus * weights["consensus"]
        + components.jurisdiction_match * weights["jurisdiction_match"]
        + components.reasoning_coherence * weights["reasoning_coherence"]
        + components.temporal_relevance * weights["temporal_relevance"]
    )
    return _clamp(weighted_sum)


def compute_sad_legal(signals: SADSignals) -> float:
    base = 0.1 if signals.missing_citations else 0.0
    base += 0.2 if signals.conflicting_evidence else 0.0
    base += min(0.4, 0.15 * signals.unverifiable_citations)
    base += 0.15 if signals.safety_flags else 0.0
    return _clamp(base)


def compute_tau_legal(cri: float, sad: float, context: TauContext) -> float:
    domain_penalty = 0.1 if context.domain in {"criminal", "immigration", "family"} else 0.0
    risk = (1.0 - cri) * 0.6 + sad * 0.7 + domain_penalty
    return _clamp(risk)
