from __future__ import annotations
from typing import List, Dict, Any
from ...utils.security import attach_disclaimer


class Polisher:
    def __init__(self):
        pass

    def polish(self, sections: List[Dict[str, Any]], slots: Dict[str, Any]) -> str:
        # 简易拼接与风格统一（符号与连贯性）
        parts = []
        for s in sections:
            title = s.get('title','')
            content = s.get('content_marked','').strip()
            content = content.replace('  ', ' ').replace('..', '.')
            parts.append(f"## {title}\n\n{content}")
        text = '\n\n'.join(parts)
        text = attach_disclaimer(text, enabled=True)
        return text
