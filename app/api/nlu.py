from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict, Any
from ..core.nlu.intent_classifier import classify_intent
from ..core.nlu.slot_extractor import extract_slots

router = APIRouter()


class NluInput(BaseModel):
    text: str
    history: List[Dict[str, Any]] | None = None


@router.post("")
async def nlu_endpoint(payload: NluInput):
    intent = classify_intent(payload.text)
    slots, missing, questions = extract_slots(payload.text, intent)
    return {
        "intent": intent,
        "slots": slots,
        "missing_fields": missing,
        "clarify_questions": questions,
    }
