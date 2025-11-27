import os
from typing import List, Dict, Any
from nli_providers import registry as nli_registry, alt_lexical, local_tiny
def apply_committee_v2(findings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
  out=[]
  for f in findings:
    if f.get('code')!='HOLDING_MISQUOTE': out.append(f); continue
    ev=f.get('evidence') or {}; claim=ev.get('claim_text') or ''; passage=ev.get('holding_snippet') or ''
    if not passage: out.append(f); continue
    a,_=nli_registry.predict_entailment(claim,passage); b,_=alt_lexical.predict_entailment(claim,passage); c,_=local_tiny.predict_entailment(claim,passage)
    ev['committee_v2']={'a':a,'b':b,'c':c,'agreement':max([a,b,c].count('contradict'),[a,b,c].count('entail'),[a,b,c].count('neutral'))/3.0}
    if [a,b,c].count('contradict')>=2: f['severity']='critical'
    elif [a,b,c].count('contradict')==1 and f.get('severity','').lower()!='critical': f['severity']='high'
    f['evidence']=ev; out.append(f)
  return out
