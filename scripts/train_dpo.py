from __future__ import annotations
import argparse
from app.core.training.dpo_runner import run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--config', type=str, default='configs/training.yaml')
    ap.add_argument('--prefs', type=str, default='data/prefs/train.jsonl')
    args = ap.parse_args()
    run(args.config, args.prefs)


if __name__ == '__main__':
    main()
