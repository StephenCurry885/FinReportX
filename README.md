# FinReportX — 金融研报结构化生成与评测系统

FinReportX 提供从 PDF 解析、RAG 检索、分章节生成、事实与一致性校验、到客观/主观评测的一体化管线，并包含 SFT 与 DPO 训练脚本与 SwanLab 训练监控。

本项目可在最小样例下本地运行：支持基于本地向量检索（Qdrant 可选）+ BM25 的混合检索；生成层默认提供“简单生成器”以避免下载超大模型，生产环境可切换至 HuggingFace LLM（参数化配置，支持 32B）。

## 1）项目背景

我方有银行侧提供的脱敏金融研报 PDF 作为 SFT 微调数据源，目标是构建面向中文金融研报生成的系统。

模型路线：32B 开源模型 → SFT（金融研报风格/规范） → DPO 偏好对齐 → RAG 知识增强（行业/公司维度资料、公告、政策、财报）。

生成流程采用多阶段可控生成：NLU 意图识别 + 槽位抽取 → 澄清问答补全槽位 → 生成大纲（征询用户确认）→ 分章节 RAG 检索与生成 → 事实与逻辑校验 → 润色与统一风格 → 专家审阅导出。

训练过程用 SwanLab 监控 train/val loss（过程指标），训练完成后用 BLEU/ROUGE + LLM-as-a-judge + 专家盲评（结果指标）做综合评估。

## 2）总体架构

- 入口层：FastAPI 提供 REST 接口（/nlu、/plan、/generate、/evaluate、/rag/ingest 等）。
- NLU 层：意图识别（指标分析/公司对比/整篇研报等）+ 槽位抽取（行业、公司、时间区间、指标集合、报告类型）。
- 计划层：基于模板库生成大纲（行业模板差异），支持用户确认与修改。
- RAG 层：PDF 解析/清洗 → 分段切分 → 向量化 → 写入向量库（混合检索：向量 + BM25）→ 章节级检索与重排序（交叉编码器重排）。
- 生成层：SFT+DPO 模型进行分章节生成并附引用；随后统一风格与衔接（Polisher）。
- 校验层：事实核对（数字/实体比对、来源可追溯）、逻辑一致性检查；对可疑段落打标。
- 评测层：BLEU/ROUGE、LLM-as-a-judge（多维度 rubric）、专家盲审打分表单；汇总 Weighted Score。
- 监控层：SwanLab（训练）+ API 访问日志 + 指标面板（可留 JSON 指标、Prometheus 接入位）。

```mermaid
flowchart TD
    A[FastAPI /nlu /plan /rag /generate /evaluate] --> B[NLU 意图识别\n槽位抽取]
    B --> C[规划器\n行业模板 Jinja2]
    C --> D[RAG 编排\nSplitter->Embedding->Qdrant+BM25\nCrossEncoder 重排]
    D --> E[分章节生成\nSFT+DPO 模型]
    E --> F[校验\n事实核对/一致性]
    F --> G[润色统一风格]
    G --> H[导出/评测\nBLEU/ROUGE/Judge]

    subgraph 数据与训练
    I[PDF 解析] --> J[SFT 数据集]
    J --> K[SFT 训练+SwanLab]
    J --> L[DPO 偏好对齐]
    end
```

## 3）技术选型

- 语言/运行：Python 3.11；requirements.txt；Uvicorn 运行 FastAPI。
- Web 框架：FastAPI。
- 数据解析：PyMuPDF + unstructured（解析 PDF/表格/图片中的文字；保留段落层级与页码）。
- 切分策略：标题感知 + 语义切分（优先按 H1/H2 或标题正则；否则 800–1200 字符，重叠 80–120）。
- 向量库：Qdrant（docker-compose 可选）；同时实现 BM25（fastbm25）混合检索。
- Embedding：bge-m3（`BAAI/bge-m3`）；重排：`BAAI/bge-reranker-large`。
- LLM 训练：Transformers + PEFT（LoRA/QLoRA）+（可选）bitsandbytes。
- SFT：监督微调脚本，支持 JSONL 指令格式。
- DPO：TRL（trl）实现偏好对齐。
- RAG：LangChain Router 思路 + 自研检索路由（按意图过滤域）。
- 评测：sacrebleu、rouge-score；LLM-as-a-judge 接口（OpenAI/本地）。
- 监控：SwanLab SDK（训练指标上报）、API JSON 日志；.env 管理密钥。

## 4）仓库结构

详见文件树与源码。本 README 末尾附演示命令。

## 5）API 设计与用法

- POST `/nlu`
  - 输入：`{"text":"...", "history": [...]}`
  - 输出：`{"intent":"...","slots":{...},"missing_fields":[...],"clarify_questions":[...]}`

- POST `/plan`
  - 输入：`{"intent":"...","slots":{...},"confirm":false}`
  - 输出：`{"outline":[...],"editable":true}`

- POST `/rag/search`
  - 输入：`{"query":"...","filters":{...},"section":"行业现状"}`
  - 输出：`{"results":[{"text":"...","doc_id":"...","page":3,"score":...,"link":"..."}]}`

- POST `/generate`
  - 输入：`{"outline":[...],"slots":{...}}`
  - 输出：`{"sections":[{"title":"...","content_marked":"...","facts_flags":[...]}],"final_polished":"..."}`

- POST `/evaluate`
  - 输入：`{"hypo":"...","ref":"...","use_judge": true}`
  - 输出：`{"bleu":...,"rougeL":...,"judge":{"fact":...,"logic":...,"readability":...,"coverage":...,"weighted":...}}`

## 6）配置与运行

环境变量样例（`.env.example`）：

```
QDRANT_URL=http://localhost:6333
OPENAI_API_KEY=
HF_HOME=./.hf
CUDA_VISIBLE_DEVICES=0
```

配置文件：`configs/app.yaml`、`configs/retriever.yaml`、`configs/training.yaml`、`configs/eval.yaml`。

安装与运行（Windows/Powershell 或 WSL 建议，需 Python 3.11）：

- 使用 Makefile（推荐已安装 make）：
```
make venv
make dev
make api
```

- 无 make 情况：
```
python -m venv .venv
. .venv/Scripts/Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

可选启动 Qdrant：
```
docker compose up -d qdrant
```

## 7）最小演示流程

- 生成样例 PDF（可选）：
```
python scripts/parse_pdf_to_corpus.py data/raw_pdfs --make-demo
```
- 解析 PDF → JSONL：
```
python scripts/parse_pdf_to_corpus.py data/raw_pdfs -o data/corpora/sample.jsonl
```
- 向量化入库（Qdrant+BM25，本地无 Qdrant 时自动使用内存存储）：
```
python scripts/ingest_corpus.py --corpus data/corpora/sample.jsonl
```
- 规划与生成：
```
curl -X POST http://localhost:8000/nlu -H "Content-Type: application/json" -d '{"text":"生成一篇银行业2024年三季度行业研究报告，覆盖招商银行与工商银行对比，关注净息差与不良率"}'

curl -X POST http://localhost:8000/plan -H "Content-Type: application/json" -d '{"intent":"whole_report","slots":{"industry":"银行","companies":["招商银行","工商银行"],"period":{"quarter":"2024Q3"},"indicators":["净息差","不良率"],"report_type":"深度报告"},"confirm":false}'

curl -X POST http://localhost:8000/generate -H "Content-Type: application/json" -d @examples/generate_body.json
```
- 评测（客观+Judge）：
```
python scripts/evaluate_bleu_rouge.py --hypo "示例输出" --ref "示例参考"
python scripts/evaluate_judge.py --hypo "示例输出" --ref "示例参考" --use-local
```

## 8）训练（SFT & DPO）

- SFT：
```
python scripts/build_sft_dataset.py --corpus data/corpora/sample.jsonl --out data/sft/train.jsonl
python scripts/train_sft.py --config configs/training.yaml
```
- DPO：
```
python scripts/train_dpo.py --config configs/training.yaml
```
- SwanLab 监控：训练脚本会自动上报 `train_loss`、`eval_loss` 等指标。

查看方法：登录 SwanLab 控制台，在对应项目下查看 run；或本地打开 `swanlog/` 目录导出的指标（示意图：`docs/swanlab_example.png`）。

## 9）安全与合规

- 输入/输出自动脱敏（账户号、手机号等模式掩码）。
- 输出自动附“投资风险与时效性”声明段落。
- 检索与生成保留引用来源（doc_id、页码、段落 id）以便审计。

## 10）测试

```
pytest -q
```

## 11）注意

- 生成层默认使用 `simple` 引擎以便快速演示。生产请在 `configs/app.yaml` 将 `generation.engine` 设置为 `hf` 并配置 `BASE_MODEL_ID`（建议 32B）与加速环境。
- bitsandbytes 在 Windows 上安装可能受限，训练脚本会在不可用时自动回退至 FP16/FP32。
