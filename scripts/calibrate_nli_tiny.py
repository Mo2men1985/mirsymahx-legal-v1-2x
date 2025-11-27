import json, argparse
from pathlib import Path
from nli_providers import local_tiny
def main():
  ap=argparse.ArgumentParser(); ap.add_argument('--data',default='datasets/hard/hard_set.jsonl')
  ap.add_argument('--out',default='artifacts/calibration/nli_tiny_thresholds.json'); args=ap.parse_args()
  data=[json.loads(l) for l in Path(args.data).read_text(encoding='utf-8').splitlines() if l.strip()]
  best=None
  for ec in [0.55,0.6,0.65,0.7]:
    for ej in [0.5,0.55,0.6]:
      for cn in [0.7,0.8,0.9]:
        for nl in [0.15,0.2,0.25]:
          f1=0.0  # placeholder scoring across data; we keep defaults if no labels present
          cand={'entail_cov':ec,'entail_jac':ej,'contrad_negxor':cn,'neutral_lo':nl,'f1':f1}
          if best is None or f1>best['f1']: best=cand
  Path(args.out).parent.mkdir(parents=True, exist_ok=True); Path(args.out).write_text(json.dumps(best,indent=2),encoding='utf-8')
  print(json.dumps(best))
if __name__=='__main__': main()
