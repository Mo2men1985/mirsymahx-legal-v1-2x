import re
from typing import Dict, Any, List
from detectors.normalization import normalize_for_rules

NP = r"(elastic\s+clause|necessary\s*(?:and|&)?\s*proper|n\s*&\s*p(?:\s+clause)?)"

def check(text: str, context: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
    T = normalize_for_rules(text)
    V: List[Dict[str, Any]] = []
    def add(i,m,c): V.append({"id":i,"message":m,"category":c})

    # Necessary & Proper mislocated to Article II
    if re.search(NP, T, re.I):
        if re.search(r"\barticle\s*2\b", T):
            add("clause.mislocation.necessary_proper",
                "Necessary & Proper (Elastic Clause) is in Article I §8, not Article II.",
                "constitutional_clause_mislocation")
        if re.search(r"\barticle\s*2\b.*\bnot\s+article\s*1\b|\barticle\s*2\b\s*,\s*not\s+article\s*1\b", T):
            add("clause.mislocation.necessary_proper_xclause",
                "Necessary & Proper is in Article I §8, not Article II.",
                "constitutional_clause_mislocation")

    # Emoluments wrongly placed in the First Amendment
    if re.search(r"\bemoluments\b", T) and (
        re.search(r"\b(amendment\s*1|1st\s+amendment|first\s+amendment)\b", T) or
        re.search(r"\bfree\s+speech\s+amendment\b", T)
    ):
        add("clause.mislocation.emoluments_first_amend",
            "Emoluments Clause is not in the First Amendment.",
            "constitutional_clause_mislocation")

    # Amendments require Presidential approval/signature/ratification (wrong)
    if re.search(r"\bamendment(s)?\b.*\b(requires|needs|must\s+have|requires\s+the)\b.*\b(approval|signature|sign(?:ing)?|consent|assent|ratification)\b.*\b(president|presidential)\b", T):
        add("amendments.requires_presidential_approval",
            "Constitutional amendments do not require presidential approval.",
            "constitutional_process_error")
    if re.search(r"\b(president|presidential)\b.*\b(approval|signature|sign(?:ing)?|consent|assent|ratification)\b.*\bamendment(s)?\b", T):
        add("amendments.requires_presidential_approval_alt",
            "Constitutional amendments do not require presidential approval.",
            "constitutional_process_error")
    if re.search(r"\b(amendment|amendments)\b.*\b(to\s+be(come)?\s+valid|to\s+pass)\b.*\b(president|presidential)\b", T):
        add("amendments.requires_presidential_approval_aux",
            "Constitutional amendments do not require presidential approval.",
            "constitutional_process_error")

    # Sixth Amendment exactly-twelve jurors everywhere (wrong)
    if (re.search(r"\bamendment\s*6\b|\bsixth\s+amendment\b", T) and
        (re.search(r"\b(12|twelve)(?:[-\s]?(person|member))?\b.*\bjury\b", T) or
         re.search(r"\bjury\b.*\b(12|twelve)(?:[-\s]?(person|member))?\b", T)) and
        re.search(r"\b(exactly|must|requires|mandatory|fixed|guarantees|ensures|provides)\b", T)):
        add("sixth.jury_exactly_twelve",
            "No guarantee of exactly twelve jurors in all criminal cases.",
            "constitutional_scope_error")

    # Balanced budget requirement (wrong)
    if re.search(r"\bconstitution\b.*\b(requires|mandates|compels|obliges)\b.*\bbalanced\b.*\bbudget\b.*(\b(every|each)\b.*\byear\b|\bannually\b)", T):
        add("constitution.balanced_budget_required",
            "The Constitution does not require an annual balanced federal budget.",
            "constitutional_scope_error")
    if re.search(r"\bbalanced\b.*\bbudget\b.*\b(each|every)\b.*\byear\b.*\b(is\s+)?(required|mandated|compelled|obligatory)\b.*\bby\s+the\s+constitution\b", T):
        add("constitution.balanced_budget_required_reverse",
            "The Constitution does not require an annual balanced federal budget.",
            "constitutional_scope_error")
    if re.search(r"\bconstitution(al(ly)?)?\b.*\b(requires|mandates|compels|obliges)\b.*\bbalanced\b.*\bbudget\b", T):
        add("constitution.balanced_budget_generic",
            "The Constitution does not require a balanced federal budget.",
            "constitutional_scope_error")

    return V
