from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict, Any
from ..core.gen.generator import ReportGenerator
from ..core.gen.polisher import Polisher

router = APIRouter()


class GenerateInput(BaseModel):
    outline: List[Dict[str, Any]]
    slots: Dict[str, Any]


@router.post("")
async def generate_endpoint(payload: GenerateInput):
    gen = ReportGenerator()
    sections = gen.generate_sections(payload.outline, payload.slots)
    polisher = Polisher()
    final_polished = polisher.polish(sections, payload.slots)
    return {"sections": sections, "final_polished": final_polished}
