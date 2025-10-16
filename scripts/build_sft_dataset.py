from __future__ import annotations
import argparse
from pathlib import Path
import json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--corpus', type=str, default='data/corpora/sample.jsonl')
    ap.add_argument('--out', type=str, default='data/sft/train.jsonl')
    args = ap.parse_args()

    src = Path(args.corpus)
    if not src.exists():
        raise SystemExit('corpus not found')

    # 简化构造：取若干段落拼接为输入，输出为一段总结
    rows = []
    with src.open('r', encoding='utf-8') as f:
        paras = [json.loads(x) for x in f]
    text = '\n'.join(p['text'] for p in paras[:10])
    sample = {
        'instruction': '根据给定的行业文本，撰写简要摘要。',
        'input': text,
        'output': '行业整体承压但结构优化，净息差小幅下行，不良率基本稳定。',
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', encoding='utf-8') as f:
        f.write(json.dumps(sample, ensure_ascii=False) + '\n')
    print(f'wrote SFT dataset to {out}')


if __name__ == '__main__':
    main()
