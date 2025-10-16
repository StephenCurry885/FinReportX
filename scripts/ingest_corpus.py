from __future__ import annotations
import argparse
from app.utils.config import load_config
from app.core.rag.embeddings import EmbeddingBackend
from app.core.rag.store_qdrant import VectorStore
from app.utils.io import read_jsonl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--corpus', type=str, default='data/corpora/sample.jsonl')
    args = ap.parse_args()

    cfg = load_config('configs/app.yaml')
    embedder = EmbeddingBackend(cfg.embeddings)
    store = VectorStore(cfg.qdrant_url, cfg.qdrant_collection, embedder)

    docs = read_jsonl(args.corpus)
    texts = [d.get('text','') for d in docs]
    metas = [{k: v for k, v in d.items() if k != 'text'} for d in docs]
    store.reset()
    store.add_texts(texts, metas)
    print(f'Ingested {len(texts)} segments into store.')


if __name__ == '__main__':
    main()
