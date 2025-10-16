from __future__ import annotations
import argparse
from app.core.eval.metrics import compute_bleu, compute_rouge_l


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--hypo', type=str, required=True)
    ap.add_argument('--ref', type=str, required=True)
    args = ap.parse_args()
    print({'bleu': compute_bleu(args.hypo, args.ref), 'rougeL': compute_rouge_l(args.hypo, args.ref)})


if __name__ == '__main__':
    main()
