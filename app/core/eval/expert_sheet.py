from __future__ import annotations
from typing import List, Dict, Any
from ...utils.io import write_csv


FIELDS = [
    'id','hypo','ref','fact','logic','readability','coverage','comment'
]


def export_sheet(path: str, rows: List[Dict[str, Any]]):
    write_csv(path, rows, fieldnames=FIELDS)
