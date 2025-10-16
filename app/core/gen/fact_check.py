from __future__ import annotations
import re
from typing import List, Dict, Any

NUM_RE = re.compile(r"\d+(?:\.\d+)?%?")


def check_facts(content: str, ctxs: List[Dict[str, Any]], slots: Dict[str, Any]) -> List[Dict[str, Any]]:
    flags: List[Dict[str, Any]] = []
    ctx_text = '\n'.join(c.get('text','') for c in ctxs)
    # 数字核对：数字应出现在某个上下文段中
    for m in NUM_RE.finditer(content):
        val = m.group(0)
        if val not in ctx_text:
            flags.append({
                'type': 'number_unverified',
                'span': val,
                'issue': '数字未在检索上下文中找到，需要人工确认',
            })
    # 实体（公司）核对
    for c in slots.get('companies', []):
        if c and (c not in content):
            flags.append({
                'type': 'entity_missing',
                'span': c,
                'issue': '应在该章节中覆盖的公司未出现或缺少引用',
            })
    return flags
