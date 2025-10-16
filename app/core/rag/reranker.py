from __future__ import annotations
from typing import List, Dict, Any
import math

try:
    from sentence_transformers import CrossEncoder  # type: ignore
except Exception:  # pragma: no cover
    CrossEncoder = None  # type: ignore


def _overlap_score(query: str, text: str) -> float:
    # 简易重排打分：基于词重叠与长度惩罚
    q_set = set(query.strip())
    t_set = set(text.strip())
    inter = len(q_set & t_set)
    denom = math.sqrt(len(t_set) + 1)
    return inter / denom


class Reranker:
    def __init__(self, cfg: Dict[str, Any]):
        self.cfg = cfg or {}
        self.engine = self.cfg.get('engine', 'auto')
        self.model_id = self.cfg.get('model_id', 'BAAI/bge-reranker-large')
        self.top_k = int(self.cfg.get('top_k', 5))
        self.threshold = float(self.cfg.get('threshold', 0.0))
        self.model = None
        if self.engine == 'auto' and CrossEncoder is not None:
            try:
                self.model = CrossEncoder(self.model_id)
            except Exception:
                self.model = None

    def rerank(self, query: str, candidates: List[Dict[str, Any]], top_k: int | None = None) -> List[Dict[str, Any]]:
        if top_k is None:
            top_k = self.top_k
        if not candidates:
            return []
        if self.model is not None:
            pairs = [(query, c.get('text', '')) for c in candidates]
            scores = self.model.predict(pairs)
            for i, c in enumerate(candidates):
                c['rerank_score'] = float(scores[i])
        else:
            for c in candidates:
                c['rerank_score'] = _overlap_score(query, c.get('text', ''))
        candidates.sort(key=lambda x: x.get('rerank_score', 0.0), reverse=True)
        if self.threshold > 0:
            candidates = [c for c in candidates if c.get('rerank_score', 0.0) >= self.threshold]
        return candidates[:top_k]
