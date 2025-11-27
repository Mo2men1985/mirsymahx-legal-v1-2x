
import csv, json, os, re
from typing import Dict, List

NEGATIVE_SIGNALS = {"overruled", "abrogated", "criticized", "superseded"}

class CitatorLite:
    def __init__(self, base_dir: str):
        self.short_to_meta: Dict[str, dict] = {}
        self.full_to_short: Dict[str, str] = {}
        self.edges = []  # dicts: source, target, signal, year
        self._load(base_dir)

    def _load(self, base_dir: str):
        alias_csv = os.path.join(base_dir, "data", "citator", "case_aliases.csv")
        edges_jsonl = os.path.join(base_dir, "data", "citator", "treatments.jsonl")
        if os.path.exists(alias_csv):
            with open(alias_csv, "r", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    short = row["short"].strip()
                    full = row["case"].strip()
                    self.short_to_meta[short] = row
                    self.full_to_short[full] = short
        if os.path.exists(edges_jsonl):
            with open(edges_jsonl, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        self.edges.append(json.loads(line))

    def scan_text(self, text: str) -> List[str]:
        found = []
        for short in self.short_to_meta.keys():
            if re.search(rf"(?<!\w){re.escape(short)}(?!\w)", text):
                found.append(short)
        for full, short in self.full_to_short.items():
            if full in text:
                found.append(short)
        # dedupe preserving order
        out = []
        seen = set()
        for t in found:
            if t not in seen:
                out.append(t); seen.add(t)
        return out

    def treatments_for(self, token: str):
        return [e for e in self.edges if e.get("source")==token or e.get("target")==token]

    def negative_for(self, token: str):
        return [e for e in self.treatments_for(token) if e.get("signal") in NEGATIVE_SIGNALS]
