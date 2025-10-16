from __future__ import annotations
import argparse
from app.core.training.sft_runner import run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--config', type=str, default='configs/training.yaml')
    ap.add_argument('--dataset', type=str, default='data/sft/train.jsonl')
    args = ap.parse_args()
    run(args.config, args.dataset)


if __name__ == '__main__':
    main()
