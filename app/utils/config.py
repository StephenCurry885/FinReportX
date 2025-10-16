from __future__ import annotations
import os
from dataclasses import dataclass
from typing import Any, Dict
from pathlib import Path
from .io import read_yaml


@dataclass
class AppConfig:
    server_host: str
    server_port: int
    corpus_path: str
    qdrant_url: str | None
    qdrant_collection: str
    retriever: Dict[str, Any]
    embeddings: Dict[str, Any]
    reranker: Dict[str, Any]
    generation: Dict[str, Any]
    evaluation: Dict[str, Any]
    security: Dict[str, Any]
    logging: Dict[str, Any]


def load_config(app_yaml: str = 'configs/app.yaml') -> AppConfig:
    cfg = read_yaml(app_yaml)
    server = cfg.get('server', {})
    corpus = cfg.get('corpus', {})
    qdrant = cfg.get('qdrant', {})
    return AppConfig(
        server_host=server.get('host', '0.0.0.0'),
        server_port=int(server.get('port', 8000)),
        corpus_path=corpus.get('path', 'data/corpora/sample.jsonl'),
        qdrant_url=os.getenv('QDRANT_URL', qdrant.get('url')),
        qdrant_collection=qdrant.get('collection', 'finreportx'),
        retriever=cfg.get('retriever', {}),
        embeddings=cfg.get('embeddings', {}),
        reranker=cfg.get('reranker', {}),
        generation=cfg.get('generation', {}),
        evaluation=cfg.get('evaluation', {}),
        security=cfg.get('security', {}),
        logging=cfg.get('logging', {}),
    )
