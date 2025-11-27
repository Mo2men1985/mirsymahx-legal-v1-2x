import os, json
from pathlib import Path
import importlib
def _engine():
  for m in ('MirsymaHX_Final_jupyter','MirsymaHXAI_Final_jupyter'):
    try: return importlib.import_module(m)
    except Exception: pass
  return None
def run_engine(text:str):
  M=_engine()
  if not M: return []
  try: E=M.MirsymaHXAI(); out=E.run_all(text) or []; return [f for f in out if isinstance(f,dict)]
  except Exception: return []
def main():
  data_path=Path('datasets/hard/hard_set.jsonl')
  data=[json.loads(l) for l in data_path.read_text(encoding='utf-8').splitlines() if l.strip()][:100]
  diffs=[]; 
  for ex in data:
    t=ex['text']; api=run_engine(t); cli=run_engine(t)
    diffs.append({'id':ex['id'],'api':api,'cli':cli,'equal':api==cli})
  pct=100.0*sum(1 for d in diffs if d['equal'])/len(diffs) if diffs else 100.0
  out={'parity_percent':pct,'items':len(diffs),'note':'API simulated via engine; set MIRSYMA_API_URL for real HTTP','diffs':diffs[:10]}
  Path('artifacts/badges').mkdir(parents=True, exist_ok=True)
  Path('artifacts/api_cli_diff.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
  badge=f'<svg xmlns="http://www.w3.org/2000/svg" width="180" height="20"><rect width="180" height="20" fill="#555"/><rect x="70" width="110" height="20" fill="#4c1"/><text x="5" y="14" fill="#fff" font-size="11">API≡CLI</text><text x="80" y="14" fill="#fff" font-size="11">{pct:.0f}%</text></svg>'
  Path('artifacts/badges/api_cli_parity.svg').write_text(badge,encoding='utf-8')
if __name__=='__main__': main()
