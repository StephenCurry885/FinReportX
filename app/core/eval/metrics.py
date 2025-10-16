from __future__ import annotations
from typing import Tuple
import sacrebleu
from rouge_score import rouge_scorer


def compute_bleu(hypo: str, ref: str) -> float:
    score = sacrebleu.sentence_bleu(hypo, [ref]).score  # 0..100
    return round(score / 100.0, 4)


def compute_rouge_l(hypo: str, ref: str) -> float:
    scorer = rouge_scorer.RougeScorer(['rougeLsum'], use_stemmer=True)
    scores = scorer.score(ref, hypo)
    r = scores['rougeLsum'].fmeasure
    return round(float(r), 4)
