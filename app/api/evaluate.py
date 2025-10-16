from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any
from ..core.eval.metrics import compute_bleu, compute_rouge_l
from ..core.eval.judge import Judge, default_weights

router = APIRouter()


class EvalInput(BaseModel):
    hypo: str
    ref: str
    use_judge: bool = True


@router.post("")
async def evaluate_endpoint(payload: EvalInput):
    bleu = compute_bleu(payload.hypo, payload.ref)
    rougeL = compute_rouge_l(payload.hypo, payload.ref)
    judge_scores = None
    if payload.use_judge:
        j = Judge()
        judge_scores = j.score(payload.hypo, payload.ref)
    return {"bleu": bleu, "rougeL": rougeL, "judge": judge_scores}
