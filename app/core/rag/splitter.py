import re
from typing import List, Dict, Any

TITLE_PATTERNS = [
    r"^\s*摘\s*要\s*$",
    r"^\s*行业.*现状|趋势\s*$",
    r"^\s*风险提示\s*$",
    r"^\s*结论|建议\s*$",
    r"^\s*财务.*数据|分析\s*$",
]


def title_aware_split(paragraphs: List[Dict[str, Any]], max_len: int = 1000, overlap: int = 100) -> List[Dict[str, Any]]:
    chunks: List[Dict[str, Any]] = []
    buf = ''
    meta_buf: List[Dict[str, Any]] = []

    def push_chunk():
        nonlocal buf, meta_buf
        if buf.strip():
            meta = meta_buf[0].copy() if meta_buf else {}
            meta['para_span'] = (meta_buf[0].get('para_id'), meta_buf[-1].get('para_id')) if meta_buf else None
            chunks.append({"text": buf.strip(), "meta": meta})
        buf = ''
        meta_buf = []

    for para in paragraphs:
        text = para.get('text', '').strip()
        if not text:
            continue
        if any(re.search(p, text) for p in TITLE_PATTERNS):
            push_chunk()
        buf += (text + '\n')
        meta_buf.append(para)
        if len(buf) >= max_len:
            push_chunk()
            # overlap by last 'overlap' chars
            if chunks:
                prev = chunks[-1]['text']
                buf = prev[-overlap:]
                meta_buf = [meta_buf[-1]]
    push_chunk()
    return chunks
