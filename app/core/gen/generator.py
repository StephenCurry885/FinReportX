from __future__ import annotations
from typing import List, Dict, Any
from ..rag.context_builder import build_context_for_section
from ...deps import get_settings
from .fact_check import check_facts

try:
    from transformers import pipeline
except Exception:  # pragma: no cover
    pipeline = None  # type: ignore


class ReportGenerator:
    def __init__(self):
        s = get_settings()
        self.cfg = s.config.generation
        self.retriever = s.retriever
        self.engine = self.cfg.get('engine', 'simple')
        self.hf_pipe = None
        if self.engine == 'hf' and pipeline is not None:
            try:
                self.hf_pipe = pipeline(
                    'text-generation',
                    model=self.cfg.get('base_model_id', 'sshleifer/tiny-gpt2'),
                    max_new_tokens=int(self.cfg.get('max_new_tokens', 256)),
                    do_sample=False,
                    temperature=float(self.cfg.get('temperature', 0.2)),
                )
            except Exception:
                self.hf_pipe = None
                self.engine = 'simple'

    def _compose_context_text(self, ctxs: List[Dict[str, Any]]) -> str:
        lines = []
        for i, c in enumerate(ctxs):
            m = c.get('meta', {})
            doc = m.get('doc_id', m.get('source', 'doc'))
            page = m.get('page', 0)
            para = m.get('para_id', '')
            lines.append(f"[{i+1}] ({doc} p.{page} #{para}) {c.get('text','').strip()}")
        return '\n'.join(lines)

    def _simple_generate(self, title: str, slots: Dict[str, Any], ctxs: List[Dict[str, Any]]) -> str:
        # 简易模板：摘取上下文关键句并添加引用
        chunks = []
        for i, c in enumerate(ctxs[:3]):
            m = c.get('meta', {})
            doc = m.get('doc_id', m.get('source','doc'))
            page = m.get('page', 0)
            sent = c.get('text','').strip()
            chunks.append(f"{sent} [ref: {doc} p.{page}]")
        if not chunks:
            chunks = [f"{title}：当前上下文不足，请补充数据。"]
        return '\n'.join(chunks)

    def generate_sections(self, outline: List[Dict[str, Any]], slots: Dict[str, Any]) -> List[Dict[str, Any]]:
        sections_out: List[Dict[str, Any]] = []
        for sec in outline:
            title = sec.get('title', '章节')
            ctxs = build_context_for_section(self.retriever, title, slots, top_k=5)
            context_text = self._compose_context_text(ctxs)
            if self.hf_pipe is not None:
                prompt = (
                    f"[标题]{title}\n[行业]{slots.get('industry','')} [公司]{','.join(slots.get('companies',[]))} "
                    f"[期间]{slots.get('period',{}).get('quarter','')} [指标]{','.join(slots.get('indicators',[]))}\n"
                    f"[上下文]\n{context_text}\n请生成该章节，段落中附引用标注。"
                )
                try:
                    gen = self.hf_pipe(prompt)[0]['generated_text']
                except Exception:
                    gen = self._simple_generate(title, slots, ctxs)
            else:
                gen = self._simple_generate(title, slots, ctxs)

            references = []
            for c in ctxs[:3]:
                m = c.get('meta', {})
                references.append({
                    'doc_id': m.get('doc_id', m.get('source','doc')),
                    'page': m.get('page', 0),
                    'para_id': m.get('para_id', ''),
                })
            facts_flags = check_facts(gen, ctxs, slots)
            sections_out.append({
                'title': title,
                'content_marked': gen,
                'facts_flags': facts_flags,
                'references': references,
            })
        return sections_out
