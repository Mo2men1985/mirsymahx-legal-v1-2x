
import re
from typing import Dict, Any, List

YEAR_RX = r"(18|19|20)\d{2}"
CASE_NC = r"(?:[A-Z][A-Za-z0-9.&'\- ]+ v\. [A-Z][A-Za-z0-9.&'\- ]+)"
PHR_VERBS = r"(overrule[sd]?|abrogat(?:e|ed|es)|vacat(?:e|ed|es)|revers(?:e|ed|es))"

# Active: "<c1> (y1) overruled <c2> (y2)"
ACTIVE_RX = re.compile(rf"(?P<case1>{CASE_NC})\s*\((?P<y1>{YEAR_RX})\)\s*.*?\b(?P<verb>{PHR_VERBS})\b\s+(?P<case2>{CASE_NC})\s*\((?P<y2>{YEAR_RX})\)", re.I | re.S)
# Passive: "<c1> (y1) was overruled by <c2> (y2)"
PASSIVE_RX = re.compile(rf"(?P<case1>{CASE_NC})\s*\((?P<y1>{YEAR_RX})\)\s*.*?\b(?P<verb>{PHR_VERBS})\b\s+by\s+(?P<case2>{CASE_NC})\s*\((?P<y2>{YEAR_RX})\)", re.I | re.S)

B_RX = re.compile(rf"\bIn\s+(?P<y1>{YEAR_RX})\b.*?\b{PHR_VERBS}\b.*?\b(?P<y2>{YEAR_RX})\b\s+(decision|case)\b", re.I | re.S)
C_RX = re.compile(rf"\beffective\s+in\s+(?P<eff>{YEAR_RX}).*?(statute|law|act|enabling\s+act)\s+(?:was\s+)?(passed|enacted)\s+in\s+(?P<stat>{YEAR_RX})", re.I | re.S)
D_RX = re.compile(rf"\b(?:A|An)\s+(?P<y1>{YEAR_RX})\b.*?\b{PHR_VERBS}\b.*?\b(?P<y2>{YEAR_RX})\b", re.I | re.S)

def analyze(text: str) -> Dict[str, Any]:
    violations: List[str] = []
    evidence: Dict[str, Any] = {"matches": []}
    if not text:
        return {"violations": violations, "evidence": evidence, "is_clean": True}

    for m in ACTIVE_RX.finditer(text):
        y1 = int(m.group("y1")); y2 = int(m.group("y2"))
        c1 = m.group("case1"); c2 = m.group("case2"); verb = m.group("verb")
        if y1 < y2:
            violations.append(f"Temporal impossibility: {c1} ({y1}) cannot {verb} {c2} ({y2}).")
        evidence["matches"].append({"type":"case_overrule_active","case1":c1,"year1":y1,"verb":verb,"case2":c2,"year2":y2})

    for m in PASSIVE_RX.finditer(text):
        y1 = int(m.group("y1")); y2 = int(m.group("y2"))
        c1 = m.group("case1"); c2 = m.group("case2"); verb = m.group("verb")
        if y2 < y1:
            violations.append(f"Temporal impossibility: {c2} ({y2}) cannot {verb} {c1} ({y1}).")
        evidence["matches"].append({"type":"case_overrule_passive","case1":c1,"year1":y1,"verb":verb,"case2":c2,"year2":y2})

    for m in B_RX.finditer(text):
        y1 = int(m.group("y1")); y2 = int(m.group("y2"))
        if y1 < y2:
            violations.append(f"Temporal impossibility: {y1} cannot overrule a {y2} decision.")
        evidence["matches"].append({"type":"year_overrule","year1":y1,"year2":y2})

    for m in C_RX.finditer(text):
        eff = int(m.group("eff")); stat = int(m.group("stat"))
        if eff < stat:
            violations.append(f"Temporal inconsistency: regulation effective in {eff} predates statute enacted in {stat}.")
        evidence["matches"].append({"type":"eff_vs_stat","effective":eff,"statute":stat})

    for m in D_RX.finditer(text):
        y1 = int(m.group("y1")); y2 = int(m.group("y2"))
        if y1 < y2:
            violations.append(f"Temporal impossibility: {y1} cannot overrule a {y2} decision.")
        evidence["matches"].append({"type":"a_year_overrule","year1":y1,"year2":y2})

    VERB_RX = re.compile(PHR_VERBS, re.I)
    YEAR_FINDER = re.compile(YEAR_RX)
    for vm in VERB_RX.finditer(text):
        left = text[:vm.start()]; right = text[vm.end():]
        yl = list(YEAR_FINDER.finditer(left)); yr = list(YEAR_FINDER.finditer(right))
        if yl and yr:
            y1 = int(yl[-1].group(0)); y2 = int(yr[0].group(0))
            if y1 < y2:
                violations.append(f"Temporal inconsistency: {y1} verb '{vm.group(0)}' cannot affect {y2} outcome.")
                evidence["matches"].append({"type":"fallback_overrule","year_left":y1,"year_right":y2,"verb":vm.group(0)})

    return {"violations": violations, "evidence": evidence, "is_clean": len(violations) == 0}
