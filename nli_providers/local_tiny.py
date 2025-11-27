import re
from typing import Tuple, Dict

NEG_PAT = re.compile(r"\b(no|not|never|without|lack|absent)\b", re.I)
def _tokens(s: str): return re.findall(r"[a-z0-9]+", (s or "").lower())
def _features(claim: str, passage: str):
    c=set(_tokens(claim)); p=set(_tokens(passage)); inter=c&p; union=c|p
    cov=len(inter)/len(c) if c else 1.0; jac=len(inter)/len(union) if union else 1.0
    neg_xor=float(bool(NEG_PAT.search(claim or "")) ^ bool(NEG_PAT.search(passage or "")))
    return {"cov":cov,"jac":jac,"neg_xor":neg_xor}
THRESH={"entail_cov":0.65,"entail_jac":0.55,"contrad_negxor":0.8,"neutral_lo":0.20}
def predict_entailment(claim: str, passage: str) -> Tuple[str, float]:
    f=_features(claim, passage)
    if f["neg_xor"]>=THRESH["contrad_negxor"] and (f["cov"]>=0.25 or f["jac"]>=0.25): return "contradict",0.85
    if f["cov"]>=THRESH["entail_cov"] or f["jac"]>=THRESH["entail_jac"]: return "entail", max(f["cov"],f["jac"])
    if f["cov"]<THRESH["neutral_lo"] and f["jac"]<THRESH["neutral_lo"]: return "neutral",0.45
    return "neutral",0.5
