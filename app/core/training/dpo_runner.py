from __future__ import annotations
from typing import Dict, Any, List
from dataclasses import dataclass
from ...utils.io import read_yaml, read_jsonl
from .swanlab_log import SwanLogger

try:
    from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments
    from trl import DPOTrainer
except Exception:  # pragma: no cover
    AutoTokenizer = AutoModelForCausalLM = TrainingArguments = DPOTrainer = None  # type: ignore


def run(config_path: str = 'configs/training.yaml', prefs_path: str = 'data/prefs/train.jsonl') -> None:
    cfg = read_yaml(config_path).get('dpo', {})
    logger = SwanLogger(project='FinReportX', run_name='DPO', config=cfg)

    data = read_jsonl(prefs_path)
    if not data:
        print('DPO 偏好数据为空，跳过。')
        return
    if DPOTrainer is None:
        print('TRL 未安装，跳过。')
        return

    model_id = cfg.get('base_model_id', 'sshleifer/tiny-gpt2')
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_id)

    # 构造 DPO 数据
    prefs = []
    for x in data:
        prefs.append({
            'prompt': x.get('instruction','') + '\n' + x.get('input',''),
            'chosen': x.get('chosen',''),
            'rejected': x.get('rejected',''),
        })

    try:
        args = TrainingArguments(
            output_dir=cfg.get('output_dir', 'outputs/dpo'),
            per_device_train_batch_size=int(cfg.get('batch_size', 2)),
            num_train_epochs=float(cfg.get('num_epochs', 1)),
            learning_rate=float(cfg.get('lr', 1e-5)),
            logging_steps=1,
        )
        trainer = DPOTrainer(
            model=model,
            tokenizer=tokenizer,
            train_dataset=prefs,
            args=args,
        )
        trainer.train()
    except Exception as e:
        print(f"DPO 训练初始化/运行失败，已跳过：{e}")
    logger.finish()
