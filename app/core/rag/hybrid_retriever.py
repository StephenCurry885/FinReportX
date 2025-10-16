from __future__ import annotations
from typing import List, Dict, Any
import numpy as np


class HybridRetriever:
    def __init__(self, store, embedder, reranker, cfg: Dict[str, Any]):
        self.store = store
        self.embedder = embedder
        self.reranker = reranker
        self.cfg = cfg or {}
        self.hybrid_weight = float(self.cfg.get('hybrid_weight', 0.6))

    def _normalize(self, scores: List[float]) -> List[float]:
        if not scores:
            return []
        s = np.array(scores)
        mn, mx = float(s.min()), float(s.max())
        if mx - mn < 1e-9:
            return [0.0 for _ in scores]
        return [float((x - mn) / (mx - mn)) for x in scores]

    def search(self, query: str, top_k: int = 8) -> List[Dict[str, Any]]:
        vres = self.store.similarity_search(query, top_k=top_k*2)
        bres = self.store.bm25_search(query, top_k=top_k*2)
        vs = self._normalize([r['score'] for r in vres])
        bs = self._normalize([r['score'] for r in bres])
        for i, r in enumerate(vres):
            r['hybrid_score'] = self.hybrid_weight * vs[i]
        for i, r in enumerate(bres):
            r['hybrid_score'] = (1 - self.hybrid_weight) * bs[i]
        pool = vres + bres
        # deduplicate by text + doc_id
        dedup: Dict[str, Dict[str, Any]] = {}
        for r in pool:
            meta = r.get('meta', {})
            key = f"{meta.get('doc_id', meta.get('source','doc'))}:{r.get('text','')[:50]}"
            if key not in dedup or r['hybrid_score'] > dedup[key]['hybrid_score']:
                dedup[key] = r
        merged = list(dedup.values())
        merged.sort(key=lambda x: x.get('hybrid_score', 0.0), reverse=True)
        merged = merged[:max(top_k*2, top_k)]

        # optional rerank
        if self.cfg.get('use_reranker', True) and self.reranker is not None:
            merged = self.reranker.rerank(query, merged, top_k=top_k)
            return merged[:top_k]

        return merged[:top_k]
