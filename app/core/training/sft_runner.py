from __future__ import annotations
from typing import Dict, Any, List
from dataclasses import dataclass
from pathlib import Path
import torch
from ..eval.metrics import compute_bleu
from ..training.swanlab_log import SwanLogger
from ...utils.io import read_yaml, read_jsonl

try:
    from transformers import AutoTokenizer, AutoModelForCausalLM, Trainer, TrainingArguments, DataCollatorForLanguageModeling
    from peft import LoraConfig, get_peft_model
except Exception as e:  # pragma: no cover
    AutoTokenizer = AutoModelForCausalLM = Trainer = TrainingArguments = DataCollatorForLanguageModeling = None  # type: ignore
    LoraConfig = get_peft_model = None  # type: ignore


@dataclass
class Example:
    text: str


def _format_example(item: Dict[str, Any]) -> str:
    instr = item.get('instruction','')
    inp = item.get('input','')
    out = item.get('output','')
    return f"[指令]{instr}\n[输入]{inp}\n[输出]{out}"


def run(config_path: str = 'configs/training.yaml', dataset_path: str = 'data/sft/train.jsonl') -> None:
    cfg = read_yaml(config_path).get('sft', {})
    logger = SwanLogger(project='FinReportX', run_name='SFT', config=cfg)

    data = read_jsonl(dataset_path)
    if not data:
        raise RuntimeError('SFT 数据集为空，请先运行 build_sft_dataset.py')

    if AutoTokenizer is None:
        print('Transformers 未安装，跳过训练。')
        return

    model_id = cfg.get('base_model_id', 'sshleifer/tiny-gpt2')
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_id)

    # LoRA
    if LoraConfig is not None:
        lora_cfg = LoraConfig(
            r=int(cfg.get('lora_r', 8)),
            lora_alpha=int(cfg.get('lora_alpha', 16)),
            lora_dropout=float(cfg.get('lora_dropout', 0.05)),
            target_modules=['c_attn','q_proj','v_proj'] if hasattr(model, 'transformer') else None,
            bias='none',
            task_type='CAUSAL_LM',
        )
        model = get_peft_model(model, lora_cfg)

    # dataset
    texts: List[str] = [_format_example(x) for x in data]
    enc = tokenizer(texts, truncation=True, padding=True, max_length=int(cfg.get('seq_len', 512)))
    dataset = [{k: torch.tensor(v[i]) for k, v in enc.items()} for i in range(len(texts))]

    args = TrainingArguments(
        output_dir=cfg.get('output_dir', 'outputs/sft'),
        per_device_train_batch_size=int(cfg.get('batch_size', 2)),
        per_device_eval_batch_size=int(cfg.get('batch_size', 2)),
        num_train_epochs=float(cfg.get('num_epochs', 1)),
        max_steps=int(cfg.get('max_steps', 50)),
        learning_rate=float(cfg.get('lr', 5e-5)),
        logging_steps=1,
        save_steps=10,
        evaluation_strategy='no',
        fp16=False,
    )

    data_collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)

    def compute_metrics(eval_pred):
        return {}

    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=dataset,
        tokenizer=tokenizer,
        data_collator=data_collator,
        compute_metrics=compute_metrics,
    )

    trainer.train()
    logger.log({'train_loss': float(trainer.state.log_history[-1].get('loss', 0.0))}, step=int(trainer.state.global_step))
    logger.finish()
