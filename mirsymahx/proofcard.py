from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Any, Dict, List


@dataclass
class CitationVerificationRecord:
    """Record describing how a citation was checked."""

    citation: str
    normalized: str
    verified: bool
    source: str
    method: str = "heuristic"
    treatment: str = "unknown"
    treatment_basis: str = "heuristic"
    year: int | None = None
    professional_citator_recommended: bool = False
    notes: List[str] = field(default_factory=list)


@dataclass
class EvidenceItem:
    """Evidence extracted or validated for the ProofCard."""

    citation: str
    jurisdiction: str = "unspecified"
    treatment: str = "unknown"
    source: str = "unspecified"
    temporal: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LegalMetrics:
    """Legal risk and quality metrics required by the spec."""

    cri_legal: float = 0.0
    sad_legal: float = 0.0
    tau_legal: float = 0.0


@dataclass
class LegalProofCard:
    """Canonical ProofCard for MirsymaHX legal validation."""

    claim: str
    draft_answer: str
    verdict: str
    decision: str
    reasons: List[str] = field(default_factory=list)
    counterarguments: List[str] = field(default_factory=list)
    evidence: List[EvidenceItem] = field(default_factory=list)
    citation_verification: List[CitationVerificationRecord] = field(default_factory=list)
    citation_verification_summary: Dict[str, Any] = field(default_factory=dict)
    metrics: LegalMetrics = field(default_factory=LegalMetrics)
    temporal_validity: Dict[str, Any] = field(default_factory=dict)
    legal_context: Dict[str, Any] = field(default_factory=dict)
    notes: List[str] = field(default_factory=list)
    mode: str = "legal_validation"
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
