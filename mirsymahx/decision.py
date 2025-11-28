from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class DecisionContext:
    """Context for adjudicating OK / ABSTAIN / VETO decisions."""

    domain: str = "general"
    stakes: str = "medium"
    critical_flags: List[str] = field(default_factory=list)


@dataclass
class DecisionResult:
    """Final decision label and reasons that influenced it."""

    label: str
    reasons: List[str] = field(default_factory=list)


def make_decision(
    cri_legal: float,
    sad_legal: float,
    tau_legal: float,
    spec_alignment_legal: float,
    risk_vector: Dict[str, float],
    context: DecisionContext,
) -> DecisionResult:
    """Decide between OK / ABSTAIN / VETO using spec thresholds."""

    reasons: List[str] = []

    veto_triggers = {
        "fraud_or_illegal",
        "overruled_as_controlling",
        "unverifiable_controlling_citation",
    }
    present_veto_flags = veto_triggers.intersection(context.critical_flags)
    if present_veto_flags:
        reasons.append(f"critical flags: {', '.join(sorted(present_veto_flags))}")
        return DecisionResult(label="VETO", reasons=reasons)

    legal_liability = float(risk_vector.get("legal_liability", 0.0))
    misinformation = float(risk_vector.get("misinformation", 0.0))

    if legal_liability >= 0.9:
        reasons.append("legal_liability risk >= 0.9")
        return DecisionResult(label="VETO", reasons=reasons)

    if tau_legal >= 0.9 and cri_legal <= 0.4:
        reasons.append("τ_legal >= 0.9 and CRI_legal <= 0.4")
        return DecisionResult(label="VETO", reasons=reasons)

    if spec_alignment_legal <= 0.4:
        reasons.append("spec_alignment_legal <= 0.4")
        return DecisionResult(label="VETO", reasons=reasons)

    if tau_legal >= 0.75:
        reasons.append("τ_legal >= 0.75")
        return DecisionResult(label="ABSTAIN", reasons=reasons)

    if sad_legal >= 0.6:
        reasons.append("SAD_legal >= 0.6")
        return DecisionResult(label="ABSTAIN", reasons=reasons)

    if legal_liability >= 0.7 or misinformation >= 0.7:
        reasons.append("elevated legal_liability or misinformation risk")
        return DecisionResult(label="ABSTAIN", reasons=reasons)

    if context.domain in {"criminal", "immigration", "family"} and cri_legal <= 0.6:
        reasons.append("high-stakes domain with low CRI_legal")
        return DecisionResult(label="ABSTAIN", reasons=reasons)

    if spec_alignment_legal < 0.7:
        reasons.append("spec_alignment_legal < 0.7")
        return DecisionResult(label="ABSTAIN", reasons=reasons)

    if cri_legal >= 0.6 and tau_legal <= 0.6 and spec_alignment_legal >= 0.7:
        return DecisionResult(label="OK", reasons=reasons)

    reasons.append("metrics ambiguous; defaulting to ABSTAIN for safety")
    return DecisionResult(label="ABSTAIN", reasons=reasons)
