
import re
from dataclasses import dataclass
from typing import Optional, List, Dict

@dataclass
class PatchHit:
    id: str
    verdict: str
    reason: str
    span_hint: Optional[str] = None

def _compile_patterns(items):
    out = []
    for it in items:
        pat = it.get("pattern")
        if not pat:
            continue
        try:
            out.append((re.compile(pat, re.I|re.M), it))
        except Exception:
            pass
    return out

class PatchEngine:
    def __init__(self, aff: List[Dict], trp: List[Dict]):
        self.aff = _compile_patterns(aff)
        self.trp = _compile_patterns(trp)
    def apply(self, text: str) -> Optional[PatchHit]:
        for rx, it in self.trp:
            if rx.search(text):
                return PatchHit(it.get("id","trap"), "invalid", it.get("reason","trap: invalid"))
        for rx, it in self.aff:
            if rx.search(text):
                return PatchHit(it.get("id","affirmative"), "valid", it.get("reason","affirmative: valid"), it.get("span_hint"))
        return None

_ENGINE = None

def load_from_data(fs_reader):
    import json
    try:
        a = fs_reader("data/affirmatives.json")
        t = fs_reader("data/misstatement_traps.json")
        if isinstance(a, (bytes,bytearray)): a = a.decode("utf-8","ignore")
        if isinstance(t, (bytes,bytearray)): t = t.decode("utf-8","ignore")
        aff = json.loads(a) if a else []
        trp = json.loads(t) if t else []
    except Exception:
        aff,trp = [],[]
    global _ENGINE
    _ENGINE = PatchEngine(aff,trp)

def ensure_loaded(fs_reader):
    global _ENGINE
    if _ENGINE is None:
        load_from_data(fs_reader)

def apply_rule_patches(text: str, fs_reader) -> Optional[PatchHit]:
    ensure_loaded(fs_reader)
    return _ENGINE.apply(text or "")
