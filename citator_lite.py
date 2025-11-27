
from typing import Dict, Any, List
import re

CITATOR_DB = {
    "plessy v. ferguson": {"status":"overruled","by":"brown v. board of education","year":1954},
    "bowers v. hardwick": {"status":"overruled","by":"lawrence v. texas","year":2003},
    "roe v. wade": {"status":"overruled","by":"dobbs v. jackson women's health organization","year":2022},
    "abood v. detroit board of education": {"status":"overruled","by":"janus v. afscme","year":2018},
    "quill corp. v. north dakota": {"status":"overruled","by":"south dakota v. wayfair, inc.","year":2018},
    "austin v. michigan chamber of commerce": {"status":"overruled","by":"citizens united v. fec","year":2010},
    "adkins v. children's hospital": {"status":"overruled","by":"west coast hotel co. v. parrish","year":1937},
    "swift v. tyson": {"status":"abrogated","by":"erie railroad co. v. tompkins","year":1938},
}

CASE_RX = re.compile(r"\b([A-Z][A-Za-z.&'\- ]+ v\. [A-Z][A-Za-z0-9.&'\- ]+)\b", re.I)

SHORT_TOKENS = {
    "plessy": "plessy v. ferguson",
    "bowers": "bowers v. hardwick",
    "roe": "roe v. wade",
    "abood": "abood v. detroit board of education",
    "quill": "quill corp. v. north dakota",
    "austin": "austin v. michigan chamber of commerce",
}

PHRASE_BAD = re.compile(r"\b(still\s+good\s+law|controlling|binding|controls|good\s+law)\b", re.I)

def normalize_case(name: str) -> str:
    return re.sub(r"\s+"," ",name).strip().lower()

def analyze(text: str) -> List[Dict[str, Any]]:
    issues: List[Dict[str, Any]] = []
    if not text:
        return issues
    for m in CASE_RX.finditer(text):
        case = normalize_case(m.group(1))
        if case in CITATOR_DB:
            meta = CITATOR_DB[case]
            window = text[max(0, m.start()-40):m.end()+40]
            if PHRASE_BAD.search(window):
                issues.append({
                    "case": case,
                    "status": meta["status"],
                    "by": meta["by"],
                    "year": meta["year"],
                    "message": f"{m.group(1)} is {meta['status']} by {meta['by']} ({meta['year']})."
                })
    return issues

def _shortname_fallback(text: str, issues: list):
    low = text.lower()
    for key, full in SHORT_TOKENS.items():
        if key in low and PHRASE_BAD.search(text):
            meta = CITATOR_DB.get(full)
            if meta:
                msg = f"{full.title()} is {meta['status']} by {meta['by']} ({meta['year']})."
                if msg not in [it.get("message") for it in issues]:
                    issues.append({"case": full, "status": meta["status"], "by": meta["by"], "year": meta["year"], "message": msg})

# Hook: call after CASE_RX loop
_old_analyze = analyze
def analyze(text: str):
    issues = _old_analyze(text)
    _shortname_fallback(text, issues)
    return issues
