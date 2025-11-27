
import os, json, math, re
from pathlib import Path
from typing import List, Dict, Any

ROOT = Path(__file__).resolve().parents[1]

# Candidate corpus paths to try (first existing will be used)
_CANDIDATE_PATHS = [
    os.getenv("MIRSYMA_RETRIEVAL_CORPUS", ""),
    ROOT / "datasets" / "retrieval_corpus.jsonl",
    ROOT / "datasets" / "qa" / "qa100.jsonl",
    ROOT / "datasets" / "legalbench" / "cfr100.jsonl",
]

_WORD_RE = re.compile(r"[A-Za-z0-9_]+", re.U)

def _tok(s: str) -> List[str]:
    return [t.lower() for t in _WORD_RE.findall(s or "") if t]

class _BM25:
    def __init__(self, docs: List[Dict[str, Any]], k1: float=1.5, b: float=0.75):
        self.docs = docs
        self.k1, self.b = k1, b
        self.N = len(docs)
        self.avgdl = 0.0
        self.df = {}   # term -> document frequency
        self.idf = {}  # term -> idf
        self.tfs = []  # list of dicts: term -> tf for each doc
        self.lengths = []  # doc lengths

        for d in docs:
            toks = d.get("_tokens")
            if toks is None:
                toks = _tok(d.get("text",""))
                d["_tokens"] = toks
            tf = {}
            for t in toks:
                tf[t] = tf.get(t, 0) + 1
            self.tfs.append(tf)
            self.lengths.append(len(toks))
            for t in tf.keys():
                self.df[t] = self.df.get(t, 0) + 1
        self.avgdl = sum(self.lengths)/max(1, self.N)
        for t, df in self.df.items():
            # IDF with +1 safety
            self.idf[t] = math.log(1 + (self.N - df + 0.5)/(df + 0.5))

    def score(self, q: List[str], idx: int) -> float:
        tf = self.tfs[idx]
        dl = self.lengths[idx]
        score = 0.0
        for t in q:
            if t not in tf:
                continue
            f = tf[t]
            idf = self.idf.get(t, 0.0)
            denom = f + self.k1 * (1 - self.b + self.b * (dl / max(self.avgdl, 1e-9)))
            score += idf * (f * (self.k1 + 1)) / max(denom, 1e-9)
        return float(score)

    def topk(self, query: str, k: int=5) -> List[Dict[str, Any]]:
        q = _tok(query)
        if not q:
            return []
        scored = []
        for i, d in enumerate(self.docs):
            s = self.score(q, i)
            if s <= 0:
                continue
            # naive span: first occurrence of any query token
            text = d.get("text","")
            span_start = 0
            for t in q:
                m = re.search(re.escape(t), text, flags=re.I)
                if m:
                    span_start = m.start()
                    break
            span_end = min(len(text), span_start + max(1, len(q[0])))
            scored.append({
                "id": d.get("id", i),
                "text": text,
                "score": s,
                "span_start": span_start,
                "span_end": span_end,
            })
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:k]

_CORPUS: List[Dict[str, Any]] = []
_BM = None

def _load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows = []
    if not path or not str(path):
        return rows
    p = Path(path)
    if not p.exists():
        return rows
    with p.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                # Normalize keys
                text = obj.get("text") or obj.get("body") or obj.get("content") or ""
                rid  = obj.get("id") or obj.get("doc_id") or obj.get("case_id") or None
                rows.append({"id": rid, "text": text})
            except Exception:
                continue
    return rows

def _ensure_corpus():
    global _CORPUS, _BM
    if _BM is not None:
        return
    paths = [p for p in _CANDIDATE_PATHS if p]
    loaded = []
    for p in paths:
        try:
            rows = _load_jsonl(Path(p))
            if rows:
                loaded = rows
                break
        except Exception:
            continue
    if not loaded:
        # tiny built-in fallback
        loaded = [
            {"id": "ex1", "text": "The Supreme Court of the United States has nine justices."},
            {"id": "ex2", "text": "Federal Rules of Civil Procedure Rule 65 concerns injunctions."},
            {"id": "ex3", "text": "Title 42 of the United States Code covers public health and welfare."},
            {"id": "ex4", "text": "The Constitution establishes the judicial branch and the Supreme Court."},
        ]
    _CORPUS = loaded
    _BM = _BM25(_CORPUS)

def topk(query: str, k: int=5):
    _ensure_corpus()
    return _BM.topk(query, k=k)
