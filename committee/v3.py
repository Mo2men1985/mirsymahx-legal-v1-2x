
from typing import List, Dict, Any
from nli_providers import registry as nli_registry, alt_lexical, local_tiny
try:
    from nli_providers import hf_nli
    HAVE_HF=True
except Exception:
    HAVE_HF=False

LABEL_TO_INT = {"contradict": -1, "neutral": 0, "entail": 1}

def _vote(claim: str, passage: str):
    a,sa = nli_registry.predict_entailment(claim, passage)   # default
    b,sb = alt_lexical.predict_entailment(claim, passage)    # alt
    c,sc = local_tiny.predict_entailment(claim, passage)     # tiny
    votes=[("default",a,sa),("alt",b,sb),("tiny",c,sc)]
    if HAVE_HF:
        h,sh = hf_nli.predict_entailment(claim, passage)
        votes.append(("hf",h,sh))
    return votes

def _agg(votes):
    # Majority by label; break ties by summed score magnitudes
    counts={"contradict":0,"neutral":0,"entail":0}
    sums={"contradict":0.0,"neutral":0.0,"entail":0.0}
    for _,lab,sc in votes:
        counts[lab]=counts.get(lab,0)+1
        sums[lab]=sums.get(lab,0.0)+float(sc)
    top = sorted(counts.items(), key=lambda kv: (kv[1], sums[kv[0]]), reverse=True)[0][0]
    agreement = counts[top]/len(votes)
    return top, agreement, counts, sums

def apply_committee_v3(findings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out=[]
    for f in findings:
        if f.get("code") != "HOLDING_MISQUOTE":
            out.append(f); continue
        ev = f.get("evidence") or {}
        claim = ev.get("claim_text") or ""
        passage = ev.get("holding_snippet") or ""
        if not passage: out.append(f); continue
        votes = _vote(claim, passage)
        top, agree, counts, sums = _agg(votes)
        ev["committee_v3"]={"votes":votes,"top":top,"agreement":agree,"counts":counts,"sums":sums}
        # Severity policy (monotone): critical if top=contradict and agree>=0.6; high if top=contradict else keep existing
        if top=="contradict":
            f["severity"] = "critical" if agree>=0.6 else "high"
        f["evidence"]=ev
        out.append(f)
    return out
