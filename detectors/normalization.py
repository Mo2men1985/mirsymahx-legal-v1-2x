import re

_REPLACEMENTS = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u00A0": " ", "\u2212": "-",
}

_ROMAN_MAP = {
    "i":1,"ii":2,"iii":3,"iv":4,"v":5,"vi":6,"vii":7,"viii":8,"ix":9,
    "x":10,"xi":11,"xii":12,"xiii":13,"xiv":14,"xv":15,"xvi":16,"xvii":17,"xviii":18,"xix":19,"xx":20,
    "xxi":21,"xxii":22,"xxiii":23,"xxiv":24,"xxv":25,"xxvi":26,"xxvii":27,
}

_ORDINAL_WORDS = {
    "first":1,"second":2,"third":3,"fourth":4,"fifth":5,"sixth":6,"seventh":7,"eighth":8,"ninth":9,"tenth":10,
    "eleventh":11,"twelfth":12,"thirteenth":13,"fourteenth":14,"fifteenth":15,"sixteenth":16,"seventeenth":17,
    "eighteenth":18,"nineteenth":19,"twentieth":20,"twenty-first":21,"twenty-second":22,"twenty-third":23,
    "twenty-fourth":24,"twenty-fifth":25,"twenty-sixth":26,"twenty-seventh":27
}

_CARDINAL_WORDS = {
    "one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10,
    "eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,"sixteen":16,"seventeen":17,
    "eighteen":18,"nineteen":19,"twenty":20,"twenty one":21,"twenty two":22,"twenty three":23,
    "twenty four":24,"twenty five":25,"twenty six":26,"twenty seven":27
}

def _unicode_simplify(text: str) -> str:
    if not text: return ""
    return "".join(_REPLACEMENTS.get(ch, ch) for ch in text)

def _expand_abbrevs(t: str) -> str:
    # handle 'Art.' and variants: 'art', 'art.', 'art:', 'art-'
    t = re.sub(r"\bart[.\-:]?\s*", "article ", t)
    t = re.sub(r"\bamdt\.?\b|\bamend\.?\b", "amendment", t)
    t = re.sub(r"\bsec\.?\b|§", " section ", t)
    t = re.sub(r"\bu\.?\s*s\.?\b", "united states", t)
    return t

def _normalize_articles_and_amendments(t: str) -> str:
    # collapse stray punctuation between 'article/amendment' and the token
    t = re.sub(r"\b(article|amendment)\s*[.\-,:]\s*", r"\1 ", t)

    def repl_article(m):
        tok = m.group(1).lower()
        if tok in _ROMAN_MAP:      return f"article { _ROMAN_MAP[tok] }"
        if tok in _ORDINAL_WORDS:  return f"article { _ORDINAL_WORDS[tok] }"
        if tok in _CARDINAL_WORDS: return f"article { _CARDINAL_WORDS[tok] }"
        return m.group(0)

    def repl_amend(m):
        tok = m.group(1).lower()
        if tok in _ROMAN_MAP:      return f"amendment { _ROMAN_MAP[tok] }"
        if tok in _ORDINAL_WORDS:  return f"amendment { _ORDINAL_WORDS[tok] }"
        if tok in _CARDINAL_WORDS: return f"amendment { _CARDINAL_WORDS[tok] }"
        if re.fullmatch(r"\d+(st|nd|rd|th)", tok):
            num = re.sub(r"\D", "", tok)
            return f"amendment {num}"
        return m.group(0)

    t = re.sub(r"\barticle\s+([ivx]+|\w+(?:-\w+)?)\b", repl_article, t)
    t = re.sub(r"\bamendment\s+([ivx]+|\w+(?:-\w+)?|\d+(?:st|nd|rd|th)?)\b", repl_amend, t)
    return t

def _simplify_double_negations(t: str) -> str:
    t = re.sub(r"\bis\s+not\s+not\s+in\b", "is in", t)
    t = re.sub(r"\bisn['’]t\s+not\s+in\b", "is in", t)
    return t

def normalize_for_rules(text: str) -> str:
    t = (_unicode_simplify(text or "")).lower()
    t = _expand_abbrevs(t)
    t = re.sub(r"\s+", " ", t).strip()
    t = _normalize_articles_and_amendments(t)
    t = _simplify_double_negations(t)
    t = re.sub(r"\s+", " ", t).strip()
    return t
