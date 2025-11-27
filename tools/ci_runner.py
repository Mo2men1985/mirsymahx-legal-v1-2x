
import os, sys, json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MIRSYMA_MODE","offline")
outdir = ROOT/"ci_reports/synth50"; outdir.mkdir(parents=True, exist_ok=True)

def run(name, cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p, p.returncode == 0

cov, cov_ok = run("rule_coverage", [sys.executable, str(ROOT/"tests/test_rule_coverage.py")])
cit, cit_ok = run("citator_coverage", [sys.executable, str(ROOT/"tests/test_citator_coverage.py")])
citp, citp_ok = run("citation_parser_coverage", [sys.executable, str(ROOT/"tests/test_citation_parser_coverage.py")])
tempg, tempg_ok = run("temporal_overrule_coverage", [sys.executable, str(ROOT/"tests/test_temporal_overrule_coverage.py")])

bench = subprocess.run([sys.executable, str(ROOT/"bench/run_bench.py"), "--dataset", str(ROOT/"tests/datasets/synthetic_legal_obvious_50.jsonl"), "--outdir", str(outdir)], capture_output=True, text=True)
metrics_path = outdir/"metrics.json"; m = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
THR = {"recall_invalid": 0.95, "accuracy": 0.90}
recall_ok = m.get("recall_invalid", 0.0) >= THR["recall_invalid"]
acc_ok = m.get("accuracy", 0.0) >= THR["accuracy"]

passed = cov_ok and cit_ok and citp_ok and tempg_ok and recall_ok and acc_ok
summary = {"coverage": cov.stdout.strip(), "coverage_passed": cov_ok, "citator_passed": cit_ok, "citation_parser_passed": citp_ok, "temporal_passed": tempg_ok, "metrics": m, "thresholds": THR, "passed": passed, "bench_stdout": bench.stdout, "bench_stderr": bench.stderr}
(outdir/"ci_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps({"passed": passed, "recall_ok": recall_ok, "acc_ok": acc_ok, "cov_ok": cov_ok, "citator_ok": cit_ok, "citation_parser_ok": citp_ok, "temporal_ok": tempg_ok}, indent=2))
sys.exit(0 if passed else 1)
