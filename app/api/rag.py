from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any, List
from ..deps import get_settings
from ..core.rag.context_builder import build_section_query
from ..utils.io import read_jsonl

router = APIRouter()


class RagSearchInput(BaseModel):
    query: str
    filters: Dict[str, Any] | None = None
    section: str | None = None


@router.post("/search")
async def rag_search(payload: RagSearchInput):
    s = get_settings()
    query = payload.query or build_section_query(payload.section or "", payload.filters or {})
    results = s.retriever.search(query, top_k=s.config.retriever.get('top_k', 8))
    out = []
    for r in results:
        meta = r.get('meta', {})
        out.append({
            "text": r.get('text'),
            "doc_id": meta.get('doc_id', meta.get('source', 'doc')),
            "page": meta.get('page', 0),
            "score": r.get('score', 0.0),
            "link": meta.get('link', ''),
        })
    return {"results": out}


class RagIngestInput(BaseModel):
    corpus: str | None = None


@router.post("/ingest")
async def rag_ingest(payload: RagIngestInput):
    s = get_settings()
    corpus_path = payload.corpus or s.config.corpus_path
    docs = read_jsonl(corpus_path)
    texts = [d.get('text', '') for d in docs]
    metas = [{k: v for k, v in d.items() if k != 'text'} for d in docs]
    s.store.reset()
    s.store.add_texts(texts, metas)
    s.index_ready = True
    return {"ingested": len(texts)}
