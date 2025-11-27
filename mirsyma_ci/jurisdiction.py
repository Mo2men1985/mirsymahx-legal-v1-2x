
import json, os, re
from typing import Dict, List, Tuple

BINDING_PHRASES = re.compile(r"(?i)\b(binding (?:on|over)|binds|controlling(?: over)?|governs)\b")
OVERRULE_PHRASES = re.compile(r"(?i)\b(overrule[sd]?|was overruled by|abrogate[sd]?)\b")

def _load_json(path: str) -> dict:
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

class JurisdictionAnalyzer:
    def __init__(self, base_dir: str):
        self.fed = _load_json(os.path.join(base_dir, "data", "hierarchy", "federal_hierarchy.json"))
        self.states = _load_json(os.path.join(base_dir, "data", "hierarchy", "state_courts_min.json"))
        self.circuit_names = set(self.fed.get("circuits", []))
        self.circuit_synonyms = set(self.fed.get("synonyms", {}).get("Circuit", []))
        self.scotus_syns = set(self.fed.get("synonyms", {}).get("SCOTUS", []))
        self.district_syns = set(self.fed.get("synonyms", {}).get("District", []))
        circ_alts = [re.escape(n) for n in self.circuit_names.union(self.circuit_synonyms)]
        self.re_circuit = re.compile(r"(?<!\w)(" + "|".join(sorted(circ_alts, key=len, reverse=True)) + r")(?!\w)")
        self.re_scotus = re.compile(r"(?<!\w)(" + "|".join(re.escape(s) for s in self.scotus_syns) + r")(?!\w)")
        self.re_district = re.compile(self.fed.get("district_pattern", r"(?!)"))
        self.state_top = {
            "CA": {"name": "Supreme Court of California", "alts": ["California Supreme Court", "Supreme Court of California"]},
            "NY": {"name": "New York Court of Appeals", "alts": ["NY Court of Appeals", "New York Court of Appeals"]},
            "TX": {"name": "Supreme Court of Texas", "alts": ["Texas Supreme Court", "Supreme Court of Texas"]},
            "FL": {"name": "Florida Supreme Court", "alts": ["Supreme Court of Florida","Florida Supreme Court"]},
        }
        self.re_state_top = re.compile(r"(?<!\w)(" + "|".join(re.escape(a) for v in self.state_top.values() for a in [v["name"], *v["alts"]]) + r")(?!\w)")

    def scan_courts(self, text: str) -> List[tuple]:
        found = []
        for m in self.re_scotus.finditer(text):
            found.append((m.group(1), "SCOTUS"))
        for m in self.re_circuit.finditer(text):
            found.append((m.group(1), "Circuit"))
        for m in self.re_district.finditer(text):
            found.append((m.group(0), "District"))
        for m in self.re_state_top.finditer(text):
            found.append((m.group(1), "StateTop"))
        out = []
        seen = set()
        for t in found:
            if t not in seen:
                out.append(t); seen.add(t)
        return out

    def _pairwise(self, items):
        pairs = []
        n = len(items)
        for i in range(n):
            for j in range(i+1, n):
                pairs.append((items[i], items[j]))
        return pairs

    def analyze(self, text: str) -> Dict[str, List[str]]:
        flags: List[str] = []
        notes: List[str] = []
        courts = self.scan_courts(text)
        if not courts:
            return {"flags": flags, "notes": notes, "tokens": []}
        if OVERRULE_PHRASES.search(text):
            for (a_tok, a_kind), (b_tok, b_kind) in self._pairwise(courts):
                if a_kind == "Circuit" and b_kind == "Circuit" and a_tok != b_tok:
                    flags.append(f"Impossible overrule: {a_tok} cannot overrule {b_tok}")
                if a_kind == "Circuit" and b_kind == "SCOTUS":
                    flags.append(f"Impossible overrule: Circuit cannot overrule SCOTUS")
                if a_kind == "District" and b_kind in {"Circuit","SCOTUS","StateTop"}:
                    flags.append(f"Impossible overrule: District court cannot overrule {b_kind}")
                if a_kind == "StateTop" and b_kind in {"Circuit", "SCOTUS"}:
                    flags.append(f"Impossible overrule: State high court cannot overrule federal {b_kind}")
        if BINDING_PHRASES.search(text):
            for (a_tok, a_kind), (b_tok, b_kind) in self._pairwise(courts):
                if a_kind == "Circuit" and b_kind == "Circuit" and a_tok != b_tok:
                    flags.append(f"Binding misstatement: {a_tok} is not binding on {b_tok}")
                if a_kind == "Circuit" and re.search(r"(?i)\bnationwide\b", text):
                    flags.append(f"Binding misstatement: Circuit decisions are not nationwide binding")
                if a_kind == "StateTop" and b_kind in {"Circuit","SCOTUS"}:
                    flags.append(f"Binding misstatement: State high court is not binding on federal {b_kind}")
                if a_kind == "District" and b_kind in {"Circuit","SCOTUS"}:
                    flags.append("Binding misstatement: District court decisions are not binding on higher federal courts")
                if a_kind == "SCOTUS":
                    notes.append("SCOTUS decisions are binding on federal and state courts on federal questions")
            if re.search(r"(?i)\bDistrict Court\b", text) and re.search(r"(?i)\b(?:[0-9]{1,2}(?:st|nd|rd|th)|First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|D\\.C\\.|Federal)\\s+Circuit\\b", text):
                flags.append("Binding scope: verify circuit-to-district alignment (circuit decisions bind district courts within the same circuit)")
        return {"flags": flags, "notes": notes, "tokens": [t for t,_ in courts]}
