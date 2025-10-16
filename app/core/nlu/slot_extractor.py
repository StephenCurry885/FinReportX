import re
from typing import Tuple, Dict, Any, List
from .schema import Intent

INDUSTRY_WORDS = ["银行", "地产", "科技", "汽车", "医药"]
INDICATOR_WORDS = ["净息差", "不良率", "ROE", "ROA", "营收", "利润", "拨备覆盖率"]
COMPANY_HINTS = ["银行", "股份", "有限", "控股"]


def extract_companies(text: str) -> List[str]:
    # 简化：中文大写/机构名 + 关键词
    cands = re.findall(r"[\u4e00-\u9fa5A-Za-z0-9]{2,10}(?:银行|股份|集团|控股|有限|公司)", text)
    return list(dict.fromkeys(cands))[:5]


def extract_period(text: str) -> Dict[str, Any]:
    m = re.search(r"(20\d{2})年?(?:第?([1-4])季度|Q([1-4]))", text)
    if m:
        year = m.group(1)
        q = m.group(2) or m.group(3)
        return {"quarter": f"{year}Q{q}"}
    m2 = re.search(r"(20\d{2})[\./-](\d{1,2})[\./-](\d{1,2})\s*[-~至到]\s*(20\d{2})[\./-](\d{1,2})[\./-](\d{1,2})", text)
    if m2:
        s = f"{m2.group(1)}-{m2.group(2)}-{m2.group(3)}"
        e = f"{m2.group(4)}-{m2.group(5)}-{m2.group(6)}"
        return {"start": s, "end": e}
    return {}


def extract_industry(text: str) -> str | None:
    for w in INDUSTRY_WORDS:
        if w in text:
            return w
    return None


def extract_indicators(text: str) -> List[str]:
    return [w for w in INDICATOR_WORDS if w in text][:6]


def extract_slots(text: str, intent: Intent) -> Tuple[Dict[str, Any], List[str], List[str]]:
    industry = extract_industry(text)
    companies = extract_companies(text)
    period = extract_period(text)
    indicators = extract_indicators(text)

    slots = {
        "industry": industry,
        "companies": companies,
        "period": period if period else None,
        "indicators": indicators,
        "report_type": "深度报告" if intent == 'whole_report' else None,
    }

    missing = []
    if not industry:
        missing.append("industry")
    if intent in ('whole_report', 'company_compare') and len(companies) < 1:
        missing.append("companies")
    if not (period.get('quarter') if period else None):
        missing.append("period")

    questions = []
    if "industry" in missing:
        questions.append("请补充目标行业，例如：银行/地产/科技等？")
    if "companies" in missing:
        questions.append("请补充公司名单（建议 1-3 家）？")
    if "period" in missing:
        questions.append("请补充时间区间，例如：2024Q3 或 2024-01-01 至 2024-09-30？")

    return slots, missing, questions
