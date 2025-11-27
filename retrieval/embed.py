import math, hashlib, re
from typing import List, Tuple, Dict

# Deterministic "embedding" using hashed n-grams → dense vector bins.
# This is a production-safe fallback when real embedding models are not available.
# It preserves ranking signal and is deterministic for CI/profiling.

class HashEmbedder:
    def __init__(self, dim: int = 384, normalize: bool = True):
        self.dim = int(dim)
        self.normalize = normalize

    def _tokens(self, text: str):
        # simple alnum tokens
        return [t for t in re.findall(r"[A-Za-z0-9]+", (text or "").lower()) if t]

    def _ngrams(self, toks, n=3):
        for i in range(len(toks)):
            for L in (1, 2, 3):
                if i+L <= len(toks):
                    yield " ".join(toks[i:i+L])

    def _hash_to_idx(self, s: str) -> int:
        h = hashlib.sha256(s.encode("utf-8")).digest()
        return int.from_bytes(h[:4], "little") % self.dim

    def embed(self, text: str):
        v = [0.0]*self.dim
        toks = list(self._tokens(text))
        for g in self._ngrams(toks):
            idx = self._hash_to_idx(g)
            v[idx] += 1.0
        if self.normalize:
            norm = math.sqrt(sum(x*x for x in v)) or 1.0
            v = [x/norm for x in v]
        return v

    @staticmethod
    def cosine(a, b):
        # assume normalized
        return sum(x*y for x,y in zip(a,b))

def rank(query: str, docs: List[Dict], topn: int = 5, dim: int = 384) -> List[Dict]:
    emb = HashEmbedder(dim=dim, normalize=True)
    qv = emb.embed(query)
    scored = []
    for d in docs:
        tv = d.get("_vec")
        if tv is None:
            tv = emb.embed(d.get("text",""))
            d["_vec"] = tv
        s = HashEmbedder.cosine(qv, tv)
        dd = dict(d)
        dd["score"] = float(s)
        scored.append(dd)
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:topn]
