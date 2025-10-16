from __future__ import annotations
from typing import Dict, Any, List


SECTION_HINTS = {
    "摘要": ["摘要", "概述", "总结"],
    "行业": ["行业", "现状", "趋势"],
    "财务": ["财务", "数据", "业绩", "指标"],
    "风险": ["风险", "不确定"],
    "结论": ["结论", "建议"],
}


def build_section_query(section: str, filters: Dict[str, Any]) -> str:
    parts: List[str] = []
    section = section or ''
    parts.append(section)
    industry = filters.get('industry') or filters.get('slots', {}).get('industry')
    if industry:
        parts.append(str(industry))
    companies = filters.get('companies') or filters.get('slots', {}).get('companies') or []
    if companies:
        parts.extend([str(c) for c in companies])
    period = filters.get('period') or filters.get('slots', {}).get('period') or {}
    if isinstance(period, dict):
        if period.get('quarter'):
            parts.append(str(period['quarter']))
        else:
            if period.get('start'):
                parts.append(str(period['start']))
            if period.get('end'):
                parts.append(str(period['end']))
    indicators = filters.get('indicators') or filters.get('slots', {}).get('indicators') or []
    if indicators:
        parts.extend([str(i) for i in indicators])
    return ' '.join([p for p in parts if p])


def build_context_for_section(retriever, section_title: str, slots: Dict[str, Any], top_k: int = 5) -> List[Dict[str, Any]]:
    query = build_section_query(section_title, {"slots": slots})
    results = retriever.search(query, top_k=top_k)
    return results
