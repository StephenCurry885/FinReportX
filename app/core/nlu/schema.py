from typing import List, Literal, Optional, Dict, Any
from pydantic import BaseModel

Intent = Literal["whole_report","indicator_analysis","company_compare","summary"]


class Period(BaseModel):
    start: Optional[str] = None
    end: Optional[str] = None
    quarter: Optional[str] = None  # e.g., 2024Q3


class Slots(BaseModel):
    industry: Optional[str] = None
    companies: List[str] = []
    period: Optional[Period] = None
    indicators: List[str] = []
    report_type: Optional[str] = None


class NLUResult(BaseModel):
    intent: Intent
    slots: Slots
    missing_fields: List[str]
    clarify_questions: List[str]
