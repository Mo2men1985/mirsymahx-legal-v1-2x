import re

DOMAINS = [
    ("FRE", [
        r"\b(rule\s*80[1-9]|8(0[1-9]|1[0-9]|2[0-9]|3[0-9]|4[0-9]|5|6|7|8|9))\b",
        r"\bhearsay\b", r"\b803\b", r"\b804\b", r"\b801\b", r"\b902\b", r"\b404\b", r"\b403\b",
        r"\bconfrontation clause\b", r"\btestimonial\b"
    ]),
    ("FRCP", [
        r"\bfrcp\b", r"\brule\s*1[0-9]\b", r"\brule\s*26\b", r"\bsummary judgment\b", r"\b12\(b\)\s*6\b",
        r"\bdiscovery\b", r"\bpersonal jurisdiction\b", r"\bminimum contacts\b", r"\bdiversity jurisdiction\b",
        r"\b1332\b", r"\b1367\b", r"\bremoval\b", r"\bvenue\b"
    ]),
    ("CONTRACTS", [
        r"\bcontract\b", r"\bagreement\b", r"\bclause\b", r"\bwarranty\b", r"\bindemnif(y|ication)\b",
        r"\btermination\b", r"\bforce majeure\b", r"\bchoice of law\b", r"\bno[- ]shop\b", r"\bearn[- ]out\b",
        r"\bmost favored nation\b", r"\bconfidential(ity)?\b", r"\barbitration\b"
    ]),
    ("ANTITRUST_SECURITIES", [
        r"\bsherman act\b", r"\bclayton act\b", r"\brico\b", r"\bsection\s*10\(b\)\b", r"\bpslra\b", r"\bslusa\b",
        r"\bsecurities\b", r"\bcurt flood\b", r"\bbespeaks caution\b"
    ]),
    ("CONSTITUTIONAL", [
        r"\bfirst amendment\b", r"\bfourth amendment\b", r"\bfifth amendment\b", r"\bsixth amendment\b",
        r"\bdue process\b", r"\bmiranda\b", r"\bex post facto\b", r"\brooker-?feldman\b", r"\byounger\b"
    ]),
]

def tag_domain(text: str) -> str:
    t = (text or "").lower()
    for dom, pats in DOMAINS:
        for p in pats:
            if re.search(p, t):
                return dom
    # fallback routing
    if "jurisdiction" in t or "minimum contacts" in t or "diversity" in t:
        return "FRCP"
    if "clause" in t or "agreement" in t or "contract" in t:
        return "CONTRACTS"
    return "FRE"
