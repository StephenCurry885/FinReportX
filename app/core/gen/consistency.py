from __future__ import annotations
from typing import List, Dict, Any
import re

POS = re.compile(r"改善|上升|提升|增长|好转")
NEG = re.compile(r"下滑|下降|承压|走弱|恶化")


def check_consistency(content: str, ctx_text: str) -> List[Dict[str, Any]]:
    issues: List[Dict[str, Any]] = []
    pos = bool(POS.search(content))
    neg_ctx = bool(NEG.search(ctx_text))
    neg = bool(NEG.search(content))
    pos_ctx = bool(POS.search(ctx_text))
    if pos and neg_ctx:
        issues.append({'type': 'logic_inconsistency', 'detail': '文本偏积极，但上下文多为负面'})
    if neg and pos_ctx:
        issues.append({'type': 'logic_inconsistency', 'detail': '文本偏消极，但上下文多为正面'})
    return issues
