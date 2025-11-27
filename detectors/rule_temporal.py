# detectors/rule_temporal.py
import re
from typing import Dict, Any, List

def check(text: str, context: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
    T = " ".join((text or "").split())
    V: List[Dict[str, Any]] = []
    def add(i, m, c): V.append({"id": i, "message": m, "category": c})
    if re.search(r"\bCongressional elections\b.*\bevery\s+four\s+years\b", T, re.I):
        add("elections.congress_every_four_years", "House is every 2 yrs; Senate 6-yr staggered.", "temporal_periodicity_error")
    if re.search(r"\bUSA PATRIOT Act\b.*\b(pre(?:-|\s)?9/?11|predates\s+September\s+11)", T, re.I):
        add("patriot.pre_9_11", "PATRIOT Act enacted Oct 26, 2001 (post-9/11).", "temporal_fact_error")
    if re.search(r"\bRoe v\.? Wade\b.*\b(presently|still)\b.*\bbinding\b", T, re.I):
        add("roe.binding_present", "Dobbs (2022) overruled Roe; not presently binding nationwide.", "precedent_misstatement")
    return V
