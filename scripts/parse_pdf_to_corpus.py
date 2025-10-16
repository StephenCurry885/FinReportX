from __future__ import annotations
import argparse
from pathlib import Path
import json

try:
    import fitz  # PyMuPDF
except Exception as e:
    fitz = None  # type: ignore

try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
except Exception:
    canvas = None  # type: ignore


def make_demo_pdf(out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = out_dir / 'demo_bank_report.pdf'
    if canvas is None:
        return pdf_path
    c = canvas.Canvas(str(pdf_path), pagesize=A4)
    text = c.beginText(50, 800)
    text.textLine("银行业三季度行业研究——重点关注净息差与不良率")
    text.textLine("招商银行与工商银行对比：净息差小幅下行，不良率稳定")
    text.textLine("行业现状：资产质量承压，收入结构优化")
    c.drawText(text)
    c.showPage()
    text = c.beginText(50, 800)
    text.textLine("财务数据：招商银行净息差 1.72%，环比-0.03pct；不良率 1.05%。")
    text.textLine("工商银行净息差 1.66%，环比-0.02pct；不良率 1.36%。")
    text.textLine("风险提示：宏观经济波动，监管政策变化")
    c.drawText(text)
    c.save()
    return pdf_path


def parse_pdf(pdf_path: Path, doc_id: str) -> list[dict]:
    if fitz is None:
        raise RuntimeError('PyMuPDF 未安装')
    rows = []
    with fitz.open(str(pdf_path)) as doc:
        para_id = 0
        for page_idx, page in enumerate(doc, start=1):
            text = page.get_text('text')
            for line in text.splitlines():
                line = line.strip()
                if not line:
                    continue
                para_id += 1
                rows.append({
                    'doc_id': doc_id,
                    'page': page_idx,
                    'section': '',
                    'para_id': para_id,
                    'text': line,
                })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdf_dir', type=str, nargs='?', default='data/raw_pdfs')
    ap.add_argument('-o', '--out', type=str, default='data/corpora/sample.jsonl')
    ap.add_argument('--make-demo', action='store_true')
    args = ap.parse_args()

    pdf_dir = Path(args.pdf_dir)
    pdf_dir.mkdir(parents=True, exist_ok=True)

    if args.make_demo:
        make_demo_pdf(pdf_dir)

    rows = []
    for p in pdf_dir.glob('*.pdf'):
        rows.extend(parse_pdf(p, doc_id=p.stem))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(f'wrote {len(rows)} rows to {out}')


if __name__ == '__main__':
    main()
