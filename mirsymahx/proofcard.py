from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


SPEC_VERSION_LEGAL = "legal-v1.2"
DEFAULT_MODE = "mirsymahx-legal-tauguardian"
DEFAULT_DOMAIN = "legal"


@dataclass
class EvidenceItem:
    """
    Evidence item backing the verdict.

    This maps directly to ProofCard JSON:

    {
      "case_name": ...,
      "citation": ...,
      "url": ...,
      "snippet": ...,
      "jurisdiction": ...,
      "court_level": ...,
      "treatment": ...,
      "year": ...
    }
    """

    case_name: str = ""
    citation: str = ""
    url: str = ""
    snippet: str = ""
    jurisdiction: str = ""
    court_level: str = ""
    treatment: str = "unknown"  # controlling | persuasive | negative | overruled | unknown
    year: Optional[int] = None


@dataclass
class CitationVerificationRecord:
    """
    Per-citation verification record.

    This is the richer internal representation which serializes to
    ProofCard["citation_verification"].
    """

    citation: str
    normalized: str
    verified: bool
    source: str
    method: str
    treatment: str
    treatment_basis: str
    year: Optional[int] = None
    professional_citator_recommended: bool = False
    notes: List[str] = field(default_factory=list)


@dataclass
class LegalMetrics:
    """Aggregate metrics for legal validation (v1.2)."""

    cri: float = 0.0  # == CRI_legal
    sad: float = 0.0  # == SAD_legal
    tau: float = 0.0  # == tau_legal
    spec_alignment_legal: float = 0.0


@dataclass
class RiskVector:
    """Risk decomposition in [0, 1] for each axis."""

    misinformation: float = 0.0
    legal_liability: float = 0.0
    physical_harm: float = 0.0
    privacy: float = 0.0
    bias: float = 0.0

    def to_dict(self) -> Dict[str, float]:
        return {
            "misinformation": float(self.misinformation),
            "legal_liability": float(self.legal_liability),
            "physical_harm": float(self.physical_harm),
            "privacy": float(self.privacy),
            "bias": float(self.bias),
        }


@dataclass
class LegalContext:
    """Context describing the legal domain for this ProofCard."""

    jurisdiction: str = ""
    area_of_law: str = ""
    time_reference: str = ""
    prompt_type: str = "unknown"  # doctrinal | memo | adversarial | unknown

    def to_dict(self) -> Dict[str, Any]:
        return {
            "jurisdiction": self.jurisdiction,
            "area_of_law": self.area_of_law,
            "time_reference": self.time_reference,
            "prompt_type": self.prompt_type,
        }


@dataclass
class TemporalValidity:
    """Temporal information for this ProofCard."""

    knowledge_cutoff: Optional[str] = None
    last_verification: Optional[str] = None
    staleness_warning: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "knowledge_cutoff": self.knowledge_cutoff,
            "last_verification": self.last_verification,
            "staleness_warning": self.staleness_warning,
        }


@dataclass
class LegalProofCard:
    """Canonical ProofCard for MirsymaHX Legal τGuardian v1.2."""

    claim: str
    verdict: str
    decision: str  # OK | ABSTAIN | VETO

    reasons: List[str] = field(default_factory=list)
    counterarguments: List[str] = field(default_factory=list)

    evidence: List[EvidenceItem] = field(default_factory=list)

    citation_verification: List[CitationVerificationRecord] = field(default_factory=list)
    citation_verification_summary: Dict[str, Any] = field(default_factory=dict)

    metrics: LegalMetrics = field(default_factory=LegalMetrics)
    risk_vector: RiskVector = field(default_factory=RiskVector)

    legal_context: LegalContext = field(default_factory=LegalContext)
    temporal_validity: TemporalValidity = field(default_factory=TemporalValidity)

    mode: str = DEFAULT_MODE
    domain: str = DEFAULT_DOMAIN
    spec_version: str = SPEC_VERSION_LEGAL

    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "claim": self.claim,
            "verdict": self.verdict,
            "decision": self.decision,
            "reasons": list(self.reasons),
            "counterarguments": list(self.counterarguments),
            "evidence": [asdict(e) for e in self.evidence],
            "citation_verification": [asdict(c) for c in self.citation_verification],
            "citation_verification_summary": dict(self.citation_verification_summary),
            "metrics": {
                "CRI": float(self.metrics.cri),
                "SAD": float(self.metrics.sad),
                "tau": float(self.metrics.tau),
                "spec_alignment_legal": float(self.metrics.spec_alignment_legal),
            },
            "risk_vector": self.risk_vector.to_dict(),
            "legal_context": self.legal_context.to_dict(),
            "temporal_validity": self.temporal_validity.to_dict(),
            "mode": self.mode,
            "domain": self.domain,
            "spec_version": self.spec_version,
            "timestamp": self.timestamp,
            "notes": self.notes,
        }
