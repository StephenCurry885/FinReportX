from __future__ import annotations
import hashlib
import numpy as np
from typing import List, Dict, Any

try:
    from sentence_transformers import SentenceTransformer
except Exception:  # pragma: no cover
    SentenceTransformer = None  # type: ignore


class EmbeddingBackend:
    def __init__(self, cfg: Dict[str, Any]):
        self.engine = cfg.get('engine', 'auto')
        self.model_id = cfg.get('model_id', 'BAAI/bge-m3')
        self.dim = int(cfg.get('dim', 1024))
        self.model = None
        if self.engine == 'auto' and SentenceTransformer is not None:
            try:
                self.model = SentenceTransformer(self.model_id)
                # align dim if known
                try:
                    self.dim = int(self.model.get_sentence_embedding_dimension())
                except Exception:
                    pass
            except Exception:
                self.engine = 'hash'
        elif self.engine != 'hash':
            self.engine = 'hash'

    def _hash_embed(self, text: str) -> np.ndarray:
        vec = np.zeros(self.dim, dtype=np.float32)
        for tok in text.split():
            h = int(hashlib.md5(tok.encode('utf-8')).hexdigest(), 16)
            idx = h % self.dim
            vec[idx] += 1.0
        n = np.linalg.norm(vec) + 1e-8
        return vec / n

    def encode(self, texts: List[str]) -> np.ndarray:
        if self.model is not None:
            emb = self.model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
            return emb.astype(np.float32)
        return np.stack([self._hash_embed(t) for t in texts], axis=0)

    def similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        return float(np.dot(a, b))
