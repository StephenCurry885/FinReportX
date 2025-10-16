from __future__ import annotations
from typing import Dict, Any
import math
from ...utils.io import read_yaml


default_weights = {
    'fact': 0.35,
    'logic': 0.30,
    'readability': 0.20,
    'coverage': 0.15,
}


def _overlap(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    aset, bset = set(a), set(b)
    if not aset:
        return 0.0
    return len(aset & bset) / max(1.0, len(aset))


class Judge:
    def __init__(self, eval_yaml: str = 'configs/eval.yaml'):
        try:
            cfg = read_yaml(eval_yaml)
            ws = cfg.get('judge', {}).get('weights', {})
            self.weights = {
                'fact': float(ws.get('fact', default_weights['fact'])),
                'logic': float(ws.get('logic', default_weights['logic'])),
                'readability': float(ws.get('readability', default_weights['readability'])),
                'coverage': float(ws.get('coverage', default_weights['coverage'])),
            }
        except Exception:
            self.weights = default_weights

    def score(self, hypo: str, ref: str) -> Dict[str, float]:
        # 简化打分：
        # - 事实：引用标注与与 ref 的字符重叠
        fact = 4.0 + 6.0 * min(1.0, hypo.count('[ref:') / 3.0)
        # - 逻辑：长度适中 + 标点分句
        sent_cnt = max(1, hypo.count('。') + hypo.count('.') + hypo.count('!') + hypo.count('?'))
        logic = 3.0 + 7.0 * (1.0 / (1.0 + math.exp(-0.3 * (sent_cnt - 2))))
        # - 可读性：重叠 + 词句长度
        readability = 3.0 + 7.0 * _overlap(hypo, ref)
        # - 覆盖：关键字覆盖（行业/公司/指标）
        coverage = 3.0 + 7.0 * _overlap(hypo, ref)

        weighted = (
            self.weights['fact'] * fact +
            self.weights['logic'] * logic +
            self.weights['readability'] * readability +
            self.weights['coverage'] * coverage
        )
        return {
            'fact': round(fact, 2),
            'logic': round(logic, 2),
            'readability': round(readability, 2),
            'coverage': round(coverage, 2),
            'weighted': round(weighted, 2),
        }
