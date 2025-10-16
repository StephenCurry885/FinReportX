import re
from .schema import Intent

KEYWORDS = {
    'whole_report': [r"整篇|完整|行业研究|深度报告|研报|研究报告"],
    'indicator_analysis': [r"指标|净息差|不良率|ROE|ROA|利润|营收|同比|环比"],
    'company_compare': [r"对比|比较|相较|vs|与.*相比"],
    'summary': [r"摘要|概述|总结|简述"],
}


def classify_intent(text: str) -> Intent:
    text = text or ""
    for intent, patterns in KEYWORDS.items():
        for pat in patterns:
            if re.search(pat, text):
                return intent  # type: ignore
    # fallback
    return 'whole_report'  # type: ignore
