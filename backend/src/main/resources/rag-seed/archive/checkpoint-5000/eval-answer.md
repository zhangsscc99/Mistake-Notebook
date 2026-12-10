# 错题本回答质量评测（Ragas）

- 评测集：`golden.json`（5,000 条），分科目分层抽样
- 生成模型：`qwen-plus`；评测：Ragas Faithfulness / Answer Relevancy（judge 也是 `qwen-plus`）
- 检索：`/v1/query`，top_k=3
- 运行时间：2026-11-02 22:33–23:21（批 A）、23:50–00:30（批 B）

## 结果

| 批次 | 抽样 | 成功 | Faithfulness | Answer Relevancy | 说明 |
| --- | --- | --- | --- | --- | --- |
| A | 80 | 56 | 0.793 | 0.774 | 与检索全量评测并发跑，24 条 30 s 超时失败 |
| B | 17 | 17 | 0.780 | 0.733 | 无并发、超时放宽到 90 s，全部成功 |

两批结论一致：**Faithfulness 约 0.78–0.79，Answer Relevancy 约 0.73–0.77。**

简历初稿里"Faithfulness 稳定在 0.85 以上"没有数据支持，不能写。

## 分科目（批 A，56 条）

| 科目 | 条数 | Faithfulness | Answer Relevancy |
| --- | --- | --- | --- |
| 化学 | 9 | 0.862 | 0.817 |
| 历史 | 9 | 0.761 | 0.774 |
| 地理 | 8 | 0.621 | 0.791 |
| 数学 | 8 | 0.888 | 0.685 |
| 物理 | 6 | 0.757 | 0.762 |
| 生物 | 7 | 0.829 | 0.793 |
| 英语 | 4 | 0.835 | 0.749 |
| 语文 | 5 | 0.807 | 0.822 |

## 已知问题

- **批 A 的 24 条超时不是模型问题**：那是 10 并发检索压测同时打满本地 RAG 服务和 DashScope，单条 30 s 超时。批 B 无并发后 17/17 全部成功。
- **样本量偏小**：合并两批共 73 条成功样本，分科目只有 4–9 条，科目级结论（例如地理 0.621）噪声很大，只能看整体。
- **完整 96 条重跑没跑完**：2026-11-03 00:33 起 DashScope 明显变慢（16 分钟只完成 3 条），为避免拖到凌晨直接停掉，没有凑数。

## 复现

```bash
# 无并发重跑，样本量按需调整
/Users/yanqinluo/Desktop/MODULAR-RAG-MCP-SERVER-main/.venv-eval/bin/python \
  backend/scripts/eval_answer_quality.py --per-category 6 --workers 2
```

单条样本耗时 40–90 s（1 次生成 + 2 个 Ragas judge），48 条约 30–60 分钟。
