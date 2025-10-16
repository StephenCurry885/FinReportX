import re
from typing import Dict, Any, List

SENSITIVE_PATTERNS = [
    # 银行卡/账户号（12-19 位）
    (re.compile(r"(?<!\d)(\d{12,19})(?!\d)"), lambda m: m.group(1)[:6] + '*'*(len(m.group(1))-10) + m.group(1)[-4:]),
    # 手机号
    (re.compile(r"(?<!\d)(1[3-9]\d{9})(?!\d)"), lambda m: m.group(1)[:3] + '****' + m.group(1)[-4:]),
    # 身份证（15或18位，简化）
    (re.compile(r"(?<!\d)(\d{15}|\d{17}[\dxX])(?!\d)"), lambda m: m.group(1)[:6] + '********' + m.group(1)[-4:]),
]

RISK_DISCLAIMER = (
    "风险提示：本报告基于公开资料与自动化生成，仅供参考，不构成投资建议。"
    "数据具有时效性，结论需结合最新披露信息复核。"
)


def mask_text(text: str) -> str:
    for pat, repl in SENSITIVE_PATTERNS:
        text = pat.sub(repl, text)
    return text


def sanitize_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    def _apply(x):
        if isinstance(x, str):
            return mask_text(x)
        if isinstance(x, list):
            return [_apply(i) for i in x]
        if isinstance(x, dict):
            return {k: _apply(v) for k, v in x.items()}
        return x
    return _apply(payload)


def attach_disclaimer(text: str, enabled: bool = True) -> str:
    if not enabled:
        return text
    if RISK_DISCLAIMER not in text:
        return text.strip() + "\n\n" + RISK_DISCLAIMER
    return text


def audit_references(sections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    # 记录引用来源（doc_id、页码、段落 id）
    audit = []
    for sec in sections:
        refs = sec.get('references', [])
        for r in refs:
            audit.append({
                'section': sec.get('title'),
                'doc_id': r.get('doc_id'),
                'page': r.get('page'),
                'para_id': r.get('para_id'),
            })
    return audit
