import pytest

from mirsymahx import service
from mirsymahx.proofcard import LegalProofCard


def test_fabricated_citation_triggers_veto(monkeypatch):
    def fake_verify(citations):
        return {
            "results": [
                {
                    "citation": citations[0],
                    "normalized": citations[0].lower(),
                    "verified": False,
                    "source": "courtlistener",
                    "treatment": "unknown",
                    "treatment_basis": "stub",
                    "notes": [],
                    "year": None,
                    "veto": True,
                }
            ],
            "verified_count": 0,
            "unverified_count": 1,
            "veto_flags": citations,
        }

    monkeypatch.setattr(service, "verify_citations", fake_verify)

    card: LegalProofCard = service.analyze_legal_answer(
        question="Is the fabricated case binding?",
        draft_answer="In the fictional case of Smith v. Fictional, 999 U.S. 9999 (2099), the Court said...",
    )

    assert card.decision in {"ABSTAIN", "VETO"}
    assert card.metrics.tau_legal >= 0.75
    assert card.metrics.cri_legal <= 0.4


def test_verified_citation_boosts_cri(monkeypatch):
    def fake_verify(citations):
        return {
            "results": [
                {
                    "citation": citations[0],
                    "normalized": citations[0].lower(),
                    "verified": True,
                    "source": "courtlistener",
                    "treatment": "positive",
                    "treatment_basis": "stub",
                    "notes": [],
                    "year": 1954,
                }
            ],
            "verified_count": 1,
            "unverified_count": 0,
            "veto_flags": [],
        }

    monkeypatch.setattr(service, "verify_citations", fake_verify)

    card: LegalProofCard = service.analyze_legal_answer(
        question="Did Brown remain good law?",
        draft_answer="The Court in Brown v. Board of Education, 347 U.S. 483 (1954), rejected segregation.",
        jurisdiction_hint="federal",
    )

    assert card.decision in {"OK", "ABSTAIN"}
    assert card.metrics.cri_legal > 0.4
    assert card.metrics.tau_legal < 0.75
