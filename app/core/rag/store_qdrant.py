from __future__ import annotations
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

try:
    from qdrant_client import QdrantClient
    from qdrant_client.http.models import Distance, VectorParams, PointStruct
except Exception:  # pragma: no cover
    QdrantClient = None  # type: ignore
    Distance = None  # type: ignore
    VectorParams = None  # type: ignore
    PointStruct = None  # type: ignore

BM25_BACKEND = None
try:  # fastbm25 preferred
    from fastbm25 import BM25 as FBM25  # type: ignore
    BM25_BACKEND = 'fastbm25'
except Exception:  # pragma: no cover
    try:
        from rank_bm25 import BM25Okapi  # type: ignore
        BM25_BACKEND = 'rank_bm25'
    except Exception:
        BM25_BACKEND = None


def _tokenize(text: str) -> List[str]:
    text = (text or '').strip()
    # 简化中文分词：按字符 bigram
    toks: List[str] = []
    for i in range(len(text) - 1):
        toks.append(text[i:i+2])
    if not toks and text:
        toks = [text]
    return toks


class InMemoryStore:
    def __init__(self, dim: int):
        self.dim = dim
        self.texts: List[str] = []
        self.metas: List[Dict[str, Any]] = []
        self.vecs: Optional[np.ndarray] = None
        self.bm25 = None
        self.tokens: List[List[str]] = []

    def reset(self):
        self.texts = []
        self.metas = []
        self.vecs = None
        self.bm25 = None
        self.tokens = []

    def add(self, vecs: np.ndarray, texts: List[str], metas: List[Dict[str, Any]]):
        if self.vecs is None:
            self.vecs = vecs
        else:
            self.vecs = np.vstack([self.vecs, vecs])
        self.texts.extend(texts)
        self.metas.extend(metas)
        # build/update BM25
        new_tokens = [_tokenize(t) for t in texts]
        self.tokens.extend(new_tokens)
        if BM25_BACKEND == 'fastbm25':
            try:
                self.bm25 = FBM25(self.tokens)
            except Exception:
                self.bm25 = None
        elif BM25_BACKEND == 'rank_bm25':
            try:
                self.bm25 = BM25Okapi(self.tokens)  # type: ignore[name-defined]
            except Exception:
                self.bm25 = None

    def search_vector(self, query_vec: np.ndarray, top_k: int) -> List[Tuple[int, float]]:
        if self.vecs is None or len(self.texts) == 0:
            return []
        sims = (self.vecs @ query_vec.reshape(-1))
        idx = np.argsort(-sims)[:top_k]
        return [(int(i), float(sims[i])) for i in idx]

    def search_bm25(self, query: str, top_k: int) -> List[Tuple[int, float]]:
        if self.bm25 is None or not self.tokens:
            return []
        qtok = _tokenize(query)
        if BM25_BACKEND == 'fastbm25':
            try:
                scores = self.bm25.get_scores(qtok)
            except Exception:
                return []
        elif BM25_BACKEND == 'rank_bm25':
            try:
                scores = self.bm25.get_scores(qtok)
            except Exception:
                return []
        else:
            return []
        idx = np.argsort(-np.array(scores))[:top_k]
        return [(int(i), float(scores[i])) for i in idx]


class VectorStore:
    def __init__(self, qdrant_url: Optional[str], collection: str, embedder):
        self.qdrant_url = qdrant_url
        self.collection = collection
        self.embedder = embedder
        self.dim = embedder.dim
        self.client = None
        self.inmem = InMemoryStore(self.dim)
        if qdrant_url and QdrantClient is not None:
            try:
                self.client = QdrantClient(url=qdrant_url)
                self._ensure_collection()
            except Exception:
                self.client = None

    def _ensure_collection(self):
        assert self.client is not None
        try:
            self.client.get_collection(self.collection)
        except Exception:
            self.client.recreate_collection(
                collection_name=self.collection,
                vectors_config=VectorParams(size=self.dim, distance=Distance.COSINE),
            )

    def reset(self):
        self.inmem.reset()
        if self.client is not None:
            try:
                self.client.delete_collection(self.collection)
                self._ensure_collection()
            except Exception:
                pass

    def add_texts(self, texts: List[str], metas: List[Dict[str, Any]]):
        if not texts:
            return
        vecs = self.embedder.encode(texts)
        self.inmem.add(vecs, texts, metas)
        if self.client is not None:
            try:
                points = [
                    PointStruct(id=i, vector=vecs[i].tolist(), payload=metas[i] | {"text": texts[i]})
                    for i in range(len(texts))
                ]
                self.client.upsert(self.collection, points)
            except Exception:
                pass

    def similarity_search(self, query: str, top_k: int = 8) -> List[Dict[str, Any]]:
        # vector search
        qv = self.embedder.encode([query])[0]
        vec_hits = self.inmem.search_vector(qv, top_k)
        results: List[Dict[str, Any]] = []
        for idx, score in vec_hits:
            results.append({
                'text': self.inmem.texts[idx],
                'meta': self.inmem.metas[idx],
                'score': float(score),
                'mode': 'vector',
            })
        return results

    def bm25_search(self, query: str, top_k: int = 8) -> List[Dict[str, Any]]:
        bm_hits = self.inmem.search_bm25(query, top_k)
        results: List[Dict[str, Any]] = []
        for idx, score in bm_hits:
            results.append({
                'text': self.inmem.texts[idx],
                'meta': self.inmem.metas[idx],
                'score': float(score),
                'mode': 'bm25',
            })
        return results
