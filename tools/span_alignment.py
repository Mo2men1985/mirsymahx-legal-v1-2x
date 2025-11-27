
# Span-level alignment: rough token overlap highlighting with character offsets.
from typing import Dict, Any, List, Tuple
import re

def _token_spans(s: str) -> List[Tuple[str, int, int]]:
    return [(m.group(0).lower(), m.start(), m.end()) for m in re.finditer(r"[A-Za-z0-9]+", s or "")]

def align_spans(claim: str, passage: str) -> Dict[str, Any]:
    ctoks = _token_spans(claim); ptoks = _token_spans(passage)
    pidx = {}
    for tok, a, b in ptoks:
        pidx.setdefault(tok, []).append((a,b))
    matches=[]; covered=set()
    for tok, a, b in ctoks:
        if tok in pidx:
            pb = pidx[tok][0]  # first occurrence
            matches.append({"token": tok, "claim_span": [a,b], "passage_span": [pb[0], pb[1]]})
            covered.add(tok)
    cov = len(covered)/len(set(t for t,_,__ in ctoks)) if ctoks else 1.0
    return {"coverage": cov, "matches": matches}
