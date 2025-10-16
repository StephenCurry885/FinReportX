from __future__ import annotations
import argparse
from app.core.eval.judge import Judge


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--hypo', type=str, required=True)
    ap.add_argument('--ref', type=str, required=True)
    ap.add_argument('--use-local', action='store_true')
    args = ap.parse_args()
    j = Judge()
    print(j.score(args.hypo, args.ref))


if __name__ == '__main__':
    main()
