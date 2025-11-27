import os
from typing import List, Dict, Any

MODE = os.getenv("MIRSYMA_RETRIEVER", "bm25").lower()

# Optional BM25 stage
try:
    from .retrieve import topk as bm25_topk  # type: ignore
except Exception:
    bm25_topk = None

# Optional embed reranker
try:
    from .embed import rank as embed_rank  # type: ignore
except Exception:
    embed_rank = None

# Online check (exported)
try:
    from .checkonline import check_online  # type: ignore
except Exception:
    def check_online(timeout: float = 0.6) -> bool:  # type: ignore
        return False

def topk(query: str, k: int = 5, docs: List[Dict[str, Any]] | None = None) -> List[Dict[str, Any]]:
    """Unified retrieval entry.

    Returns a list of {id, text, score, span_start, span_end}.

    Strategy:
      1) If MODE=embed and embed_rank available and docs provided → embed rerank over docs.
      2) Else if BM25 available → BM25 top-k over the local corpus.
      3) Else if embed_rank available and docs provided → embed-only ranking.
      4) Else → [].
    """
    if MODE == "embed" and embed_rank is not None and docs is not None:
        ranked = embed_rank(query, docs, topn=k)
        out = []
        for d in ranked[:k]:
            out.append({
                'id': d.get('id'),
                'text': d.get('text',''),
                'score': float(d.get('score', 0.0)),
                'span_start': int(d.get('span_start', 0) or 0),
                'span_end': int(d.get('span_end', 0) or 0),
            })
        return out
    if bm25_topk is not None:
        return bm25_topk(query, k=k)
    if embed_rank is not None and docs is not None:
        ranked = embed_rank(query, docs, topn=k)
        out = []
        for d in ranked[:k]:
            out.append({
                'id': d.get('id'),
                'text': d.get('text',''),
                'score': float(d.get('score', 0.0)),
                'span_start': int(d.get('span_start', 0) or 0),
                'span_end': int(d.get('span_end', 0) or 0),
            })
        return out
    return []
