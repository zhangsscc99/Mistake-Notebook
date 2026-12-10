# RAG 错题语料 · 造数据进度

最后更新：2026-11-03 01:00（Asia/Shanghai）

一句话：**5,000 条高置信错题已定稿、入库（MySQL + Chroma + BM25），5,000 条问法的检索评测和 Ragas 抽样都跑完了；数据侧只剩可选的数据回收和简历改写。**

---

> **2026-11-03 01:05 状态说明**
>
> 用户设定的目标是 **8,000 条**，另一条会话正在按这个目标重跑：替换题已扩到 3,113 条（新增物理等科目），审计进行中（3,113 条，ETA ~20 分钟）。
>
> 本文件记录的是 **5,000 条质量优先**这一版的可复现快照：数据、索引、评测全部跑通并核对过，产物已归档到 `rag-seed/archive/checkpoint-5000/`。8,000 条版本完成后，检索指标需要重跑，不能沿用下面的数字。

## 1. 阶段总览

| 阶段 | 状态 | 产物 |
| --- | --- | --- |
| 原始语料清洗（8,010 → 7,284） | 完成 | `final/dataset.json`、`final/stats.json` |
| LLM 正确性审计（7,284 基础 + 1,500 替换 = 8,784） | 完成 | `final/audit.jsonl`（8,784 行，可续跑） |
| Query 质量人工式复核（第 1–5 轮，基础题） | 完成 | `quality/round1..5-issues.json` |
| 替换题补生成（1,500 条） | 完成 | `final/replacement-*.json` |
| 第 6 轮复核（替换题抽样 120 条） | 完成 | `quality/round6-issues.json`、`quality/round6.md` |
| 规则式泄题筛查（1,500 条全量） | 完成 | `quality/round7-issues.json`（77 条 high） |
| 审计 + 复核结果过滤 | 完成 | `final/dataset-reviewed.json`（5,115） |
| 定稿裁剪到 5,000 | 完成 | `final/dataset-final.json`、`final/final-stats.json` |
| 入库 MySQL | 完成 | `questions` 表 `source='rag_seed'` 5,000 条 |
| 重建 Chroma + BM25 | 完成 | 5,000 文档，BM25 25MB |
| 检索评测（Hit@1/3/10、MRR） | 完成 | `rag-seed/eval-results.md` |
| Ragas 回答质量抽样 | 完成（73 条成功样本） | `rag-seed/eval-answer.md` |
| 单并发延迟基准 | 完成 | `rag-seed/eval-latency.md` |

## 2. 数据量清单

| 指标 | 数值 |
| --- | --- |
| 原始题 | 8,010 |
| 清洗后基础题 | 7,284 |
| 替换题（新生成） | 1,500 |
| 参与审计 | 8,784 |
| 审计 correct | 5,558（基础 4,257 + 替换 1,301） |
| 审计 wrong / uncertain / 接口失败 | 785 / 2,441 / 1,669 |
| 过滤后 | 5,115（基础 3,919 + 替换 1,196） |
| **定稿** | **5,000** |

定稿来源构成：curated 2,213 / archive 1,150 / replacement 1,081 / new 556。

分科目：物理 930、数学 828、历史 736、生物 550、英语 533、地理 522、化学 519、语文 382。

难度：MEDIUM 2,048 / EASY 1,693 / HARD 1,259。内容、问法均无重复。

## 3. 质量门槛（apply_quality.py）

一条题要同时满足才留下：

1. LLM 审计裁决为 `correct`（wrong/uncertain 全部剔除，1,643 条因 TLS 证书错误被判 uncertain 的也一并剔了）；
2. 不在第 1–7 轮的 `high` 问题清单里（答案泄露、问法不可用）；
3. 硬规则通过：占位答案（"见解析""略"）、数组答案、题干截断、解析污染（"wait/重新审题"）、模板题（F=qE、竖直圆周、H₂O₂ 等）、英语缺选项、答案出现在问法里。

### 已知限制（写简历/汇报时要能说清）

- **1,643 条基础题**（生物 465 / 英语 445 / 化学 441 / 地理 291 / 语文 1）的审计请求遇到 `CERTIFICATE_VERIFY_FAILED`，脚本按"不确定"处理并剔除。这批题本身可能没问题，补跑一次审计可以回收，但会改变 5,000 条的构成，所以本轮没动。
- 替换题抽样复核中，high 问题率 10%（12/120），主要是 query 先说答案再问"为什么"。这批已按 `round6-issues.json` + `round7-issues.json` 剔除 89 条；未抽到的同类问题仍可能残留，检索评测的 Hit@1 可能因此略偏高。
- 题库分布偏理科（物理 930、数学 828），语文只有 382，和历史/地理的教材覆盖不均衡。

## 3.5 实测结果（5,000 条全量检索，2026-11-02 23:59）

评测集：`golden.json` 5,000 条口语问法（每题一条问法）；向量 `text-embedding-v3`；关键词 BM25；融合 RRF；精排 `qwen3-rerank`。0 条请求失败（首轮 38 条失败已重试补齐）。

| 策略 | Hit@1 | Hit@3 | Hit@10 | MRR@10 |
| --- | --- | --- | --- | --- |
| 只向量 | 0.741 | 0.892 | **0.963** | 0.823 |
| 混合检索（向量+BM25+RRF） | 0.684 | 0.857 | 0.960 | 0.780 |
| 混合 + 精排 | **0.842** | **0.936** | 0.960 | **0.891** |

分科目（混合 + 精排）Hit@1：地理 0.929、物理 0.900、数学 0.891、英语 0.867、生物 0.822、历史 0.810、语文 0.751、化学 0.680。

**结论要说实话**：在这批数据上，RRF 混合检索的 Hit@1 比纯向量低 5.7 个百分点，真正带来提升的是 `qwen3-rerank` 精排（比纯向量 +10.1 个百分点）。Hit@10 三者几乎持平（0.960–0.963），说明召回池够，差距在排序；精排只在候选池里重排，反而把少数原本排 11–20 的题挤出前 10，所以 Hit@10 精排略低于纯向量。简历里"混合检索提升 22%""RRF 平衡查全查准"这类说法与实测不符，不能写。

单并发延迟（`eval-latency.md`，60 条串行）：P50 759 ms、P95 1,113 ms、平均 1,267 ms；60 条里 1 条因排序接口抖动到 30.7 s。全量 10 并发跑批时平均 8.4 s/次、P95 49 s，那个数字是压测口径，不能当用户延迟写。

Ragas 回答质量（`eval-answer.md`）：Faithfulness 0.78–0.79、Answer Relevancy 0.73–0.77（批 A 56 条、批 B 17 条，两批结论一致）。初稿里"Faithfulness 稳定 0.85 以上"没有数据支持。

## 4. 复现命令

```bash
# 1) 审计（可续跑，只处理未审的 key）
python3 backend/scripts/audit_correctness.py --workers 8 --max-tokens 1600

# 2) 过滤 + 定稿
python3 backend/scripts/apply_quality.py
python3 backend/scripts/finalize_dataset.py            # 加 --dry-run 只看统计

# 3) 入库（替换 ragdemo 的 rag_seed 题，并重写 golden.json）
python3 backend/scripts/import_final.py

# 4) 重建索引（RAG 服务必须停）
cd ../MODULAR-RAG-MCP-SERVER-main && set -a && . ../Mistake-Notebook/backend/.env && set +a
.venv/bin/python scripts/bulk_reindex_mistakes.py --user 95

# 5) 启动服务 + 评测
export RAG_RERANK_MODEL=qwen3-rerank
nohup .venv/bin/python scripts/start_http.py >> logs/http.log 2>&1 &
python3 ../Mistake-Notebook/backend/scripts/eval_retrieval_compare.py --workers 4
```

随便什么时候想查看进度：

```bash
python3 backend/scripts/status.py
```

## 5. 文件地图

| 路径 | 说明 |
| --- | --- |
| `backend/scripts/status.py` | 一条命令看当前阶段、条数、进程、MySQL/服务状态 |
| `backend/scripts/audit_correctness.py` | qwen-plus 逐题判正确性，`audit.jsonl` 断点续跑 |
| `backend/scripts/apply_quality.py` | 审计 + 审阅 + 硬规则过滤 |
| `backend/scripts/finalize_dataset.py` | 去重、按科目配额补到 5,000 |
| `backend/scripts/import_final.py` | 写 MySQL 并重建 `golden.json` |
| `backend/scripts/check_query_leak.py` | 可选的 LLM 泄题判定（本轮未全量跑） |
| `backend/src/main/resources/rag-seed/final/` | 数据集与审计产物 |
| `backend/src/main/resources/rag-seed/quality/` | 各轮复核报告与问题清单 |

## 6. 下一步

1. Ragas 重跑收尾（96 条分层抽样，3 并发，超时放宽到 90 s），产出 `eval-answer.md`。
2. 补跑检索评测里 38 条失败请求（`eval_retrieval_compare.py` 会自动跳过已有结果，只重试失败行）。
3. 按实测数改写 `docs/rag-resume-examples.md`：删掉"2 万次查询""1200+ 测试""12000 道题""800ms 以内"等没有证据的句子，换成 5,000 条 / Hit@1 84.2% / P50 759 ms。
4. 可选：补跑 1,643 条 TLS 失败的审计，回收数据后再调整构成。
