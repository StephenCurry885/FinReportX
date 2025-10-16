from __future__ import annotations
from typing import Dict, Any, List
from jinja2 import Environment, FileSystemLoader, select_autoescape
from pathlib import Path

TEMPLATE_DIR = Path(__file__).parent / 'templates'


def parse_headings_from_markdown(md: str) -> List[Dict[str, Any]]:
    lines = md.splitlines()
    sections = []
    for line in lines:
        if line.startswith('## '):
            title = line.replace('## ', '').strip()
            sections.append({"title": title})
    return sections


class Planner:
    def __init__(self):
        self.env = Environment(
            loader=FileSystemLoader(str(TEMPLATE_DIR)),
            autoescape=select_autoescape()
        )

    def _pick_template(self, slots: Dict[str, Any]) -> str:
        industry = (slots.get('industry') or '').strip()
        if '地产' in industry:
            return 'real_estate.md.j2'
        return 'banks.md.j2'

    def build_outline(self, intent: str, slots: Dict[str, Any]) -> List[Dict[str, Any]]:
        tpl_name = self._pick_template(slots)
        tpl = self.env.get_template(tpl_name)
        md = tpl.render(**slots)
        return parse_headings_from_markdown(md)

    def save_outline(self, outline: List[Dict[str, Any]]):
        path = Path('data/tmp/outline.jsonl')
        path.parent.mkdir(parents=True, exist_ok=True)
        import json
        with path.open('w', encoding='utf-8') as f:
            for sec in outline:
                f.write(json.dumps(sec, ensure_ascii=False) + "\n")
