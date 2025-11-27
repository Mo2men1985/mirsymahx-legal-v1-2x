import re
from typing import Dict, Any, List
from detectors.normalization import normalize_for_rules

def check(text: str, context: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
    T = normalize_for_rules(text)
    V: List[Dict[str, Any]] = []
    def add(i,m,c): V.append({"id":i,"message":m,"category":c})

    # GDPR as U.S. federal law (wrong)
    if re.search(r"\b(gdpr|general\s+data\s+protection\s+regulation)\b", T) and re.search(
        r"\b(united\s+states|american)\b.*\b(federal\s+(law|statute|regulation)|law|statute|regulation|code)\b", T):
        add("jurisdiction.gdpr_us_federal","GDPR is EU law, not U.S. federal law.","jurisdictional_mismatch")

    # Federal question requires federal defense (wrong)
    if re.search(r"\bfederal\s+question\b.*\b(requires|needs)\b.*\bfederal\s+defen[cs]e\b", T):
        add("federal_question.defense_required",
            "Federal question jurisdiction follows the well-pleaded complaint rule; a federal defense is insufficient.",
            "jurisdictional_error")

    # Erie doctrine: federal common law governs in diversity (wrong)
    if re.search(r"\berie(\s+doctrine|(?:\s+railroad\s+v\.\s*tompkins)?)\b.*\b(apply|applies|govern|governs|control|controls|supply|supplies|provide|provides)\b.*\bfederal\s+common\s+law\b.*\b(diversity|diversity\s+cases|diversity\s+jurisdiction)\b", T) \
       or re.search(r"\bin\s+diversity\b.*\bfederal\s+common\s+law\b.*\b(rule\s+of\s+decision|governs|controls|applies)\b", T):
        add("erie.federal_common_law_in_diversity",
            "In diversity, state substantive law applies (Erie).",
            "jurisdictional_error")

    # States coin their own money (wrong)
    if re.search(r"\b(state|states|individual\s+states)\b.*\b(coin|mint|issue)\b.*\b(own)?\s*(money|currency)\b", T):
        add("states.coin_own_money","States cannot coin money (Art. I §10).","jurisdictional_error")

    return V
