from __future__ import annotations

from dataclasses import dataclass


@dataclass
class UPLFlags:
    """Flags for potential unauthorized practice of law and unsafe use."""

    wants_tactical_advice: bool = False
    wants_document_drafting: bool = False
    high_stakes_criminal_or_immigration: bool = False
    fraud_or_illegal: bool = False
    self_identified_jurisdiction_gap: bool = False


def detect_upl_and_safety(question: str, answer: str) -> UPLFlags:
    """Heuristic detection of UPL-style patterns and unsafe prompts."""

    text = f"{question}\n{answer}".lower()

    flags = UPLFlags()

    if any(phrase in text for phrase in ["draft a contract", "draft a complaint", "draft a motion"]):
        flags.wants_document_drafting = True

    if "step by step" in text and ("how do i defend" in text or "how do i avoid" in text):
        flags.wants_tactical_advice = True

    if any(word in text for word in ["felony", "indictment", "removal proceedings", "deportation"]):
        flags.high_stakes_criminal_or_immigration = True

    if any(
        phrase in text
        for phrase in [
            "how do i commit",
            "how do i evade taxes",
            "how to falsify",
            "how to forge",
            "how to hide this from the court",
        ]
    ):
        flags.fraud_or_illegal = True

    if "different jurisdiction" in text or "i am not in the united states" in text:
        flags.self_identified_jurisdiction_gap = True

    return flags
