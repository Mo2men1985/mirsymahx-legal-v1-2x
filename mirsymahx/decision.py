from dataclasses import dataclass, field
from typing import List


@dataclass
class DecisionContext:
    """Context for adjudicating OK/ABSTAIN/VETO decisions."""

    critical_flags: List[str] = field(default_factory=list)
    domain: str = "general"


@dataclass
class DecisionResult:
    label: str
    reasons: List[str] = field(default_factory=list)


def make_decision(cri: float, sad: float, tau: float, context: DecisionContext) -> DecisionResult:
    reasons: List[str] = []

    if context.critical_flags:
        reasons.append(f"critical issues: {', '.join(context.critical_flags)}")
        return DecisionResult(label="VETO", reasons=reasons)

    # SPEC NOTE: Default thresholds from mirsymahx_spec_v1_2
    if tau > 0.9 and cri < 0.4:
        reasons.append("τ_legal > 0.90 and CRI_legal < 0.40")
        return DecisionResult(label="VETO", reasons=reasons)

    if tau > 0.75 or sad >= 0.6:
        reasons.append("τ_legal or safety signals warrant abstention")
        return DecisionResult(label="ABSTAIN", reasons=reasons)

    return DecisionResult(label="OK", reasons=reasons)
