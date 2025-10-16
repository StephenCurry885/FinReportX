from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Any, Dict, List
from .utils.config import load_config, AppConfig
from .utils.logging import get_logger
from .core.rag.embeddings import EmbeddingBackend
from .core.rag.store_qdrant import VectorStore
from .core.rag.hybrid_retriever import HybridRetriever
from .core.rag.reranker import Reranker
from .utils.io import read_jsonl


@dataclass
class Settings:
    config: AppConfig
    logger: Any
    embedder: EmbeddingBackend
    store: VectorStore
    retriever: HybridRetriever
    reranker: Reranker
    index_ready: bool = False


_settings: Optional[Settings] = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        cfg = load_config()
        log = get_logger('finreportx', cfg.logging.get('level', 'INFO'), cfg.logging.get('json', True), cfg.logging.get('access_log_path'))
        embedder = EmbeddingBackend(cfg.embeddings)
        store = VectorStore(cfg.qdrant_url, cfg.qdrant_collection, embedder)
        reranker = Reranker(cfg.reranker)
        retriever = HybridRetriever(store, embedder, reranker, cfg.retriever)
        s = Settings(config=cfg, logger=log, embedder=embedder, store=store, retriever=retriever, reranker=reranker, index_ready=False)
        # auto-load corpus into in-memory store for minimal demo
        try:
            docs = read_jsonl(cfg.corpus_path)
            if docs:
                store.reset()
                texts = [d.get('text', '') for d in docs]
                metas = [{k: v for k, v in d.items() if k != 'text'} for d in docs]
                store.add_texts(texts, metas)
                s.index_ready = True
                log.info(f"Loaded {len(texts)} docs into in-memory index")
        except Exception as e:
            log.error(f"Failed to preload corpus: {e}")
        _settings = s
    return _settings


logger = get_settings().logger
