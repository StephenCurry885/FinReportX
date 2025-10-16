# Cross-platform friendly commands for Windows PowerShell / Git Bash

.PHONY: venv dev api ingest train-sft train-dpo eval test clean

venv:
	python -m venv .venv

dev:
	.venv/Scripts/pip install -U pip
	.venv/Scripts/pip install -r requirements.txt

api:
	.venv/Scripts/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

ingest:
	.venv/Scripts/python scripts/ingest_corpus.py --corpus data/corpora/sample.jsonl

train-sft:
	.venv/Scripts/python scripts/train_sft.py --config configs/training.yaml

train-dpo:
	.venv/Scripts/python scripts/train_dpo.py --config configs/training.yaml

eval:
	.venv/Scripts/python scripts/evaluate_bleu_rouge.py --hypo "示例输出" --ref "示例参考"

test:
	.venv/Scripts/pytest -q

clean:
	rd /s /q .\.venv 2> NUL || true
	del /q /f /s __pycache__ 2> NUL || true
