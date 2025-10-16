from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any, List
from ..core.planning.planner import Planner

router = APIRouter()


class PlanInput(BaseModel):
    intent: str
    slots: Dict[str, Any]
    confirm: bool = False


@router.post("")
async def plan_endpoint(payload: PlanInput):
    planner = Planner()
    outline = planner.build_outline(payload.intent, payload.slots)
    if payload.confirm:
        planner.save_outline(outline)
    return {"outline": outline, "editable": True}
