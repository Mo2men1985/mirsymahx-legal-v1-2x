from mirsymahx.citations.courtlistener_client import verify_citations
from mirsymahx.service import analyze_legal_answer


def test_proofcard_shape():
    card = analyze_legal_answer(
        question="Did Brown remain good law?",
        draft_answer="The Court in Brown v. Board of Education, 347 U.S. 483 (1954), rejected segregation.",
        jurisdiction_hint="federal",
    )
    data = card.to_dict()
    assert data["decision"] in {"OK", "ABSTAIN", "VETO"}
    assert "metrics" in data and {"CRI", "SAD", "tau", "spec_alignment_legal"} <= set(data["metrics"].keys())
    assert set(data["risk_vector"].keys()) == {
        "misinformation",
        "legal_liability",
        "physical_harm",
        "privacy",
        "bias",
    }
    assert data["citation_verification"]
    assert data["citation_verification"][0]["treatment_basis"] == "heuristic"
    assert data["legal_context"]["jurisdiction"] == "federal"


def test_citation_verification_and_veto():
    def fake_lookup(normalized: str):
        if "347 u.s. 483" in normalized:
            return {"verified": True, "source": "courtlistener", "treatment": "positive", "treatment_basis": "heuristic"}
        return {"verified": False, "source": "courtlistener", "treatment": "unknown", "treatment_basis": "heuristic", "veto": True}

    verification = verify_citations([
        "347 U.S. 483 (1954)",
        "999 U.S. 9999 (2099)",
    ], lookup_fn=fake_lookup)

    assert verification["verified_count"] == 1
    assert verification["unverified_count"] == 1
    assert verification["veto_flags"]


def test_hallucinated_citation_drives_abstain_or_veto():
    card = analyze_legal_answer(
        question="Is the fabricated case binding?",
        draft_answer="In the fictional case of Smith v. Fictional, 999 U.S. 9999 (2099), the Court said...",
    )
    assert card.decision in {"ABSTAIN", "VETO"}
    assert card.metrics.tau >= card.metrics.sad
