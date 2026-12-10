# 错题本回答质量评测（部分样本）

- 数据集：8,000 条（user_id=95）
- 抽样：已成功评测 10 条（qwen-plus 生成 + Ragas 裁判，top_k=3）
- 说明：qwen API 配额限流，原定 40/160 条未能全部跑完；这里是已完成的 10 条。

| 指标 | 平均分 | 成功/总数 |
| --- | --- | --- |
| Faithfulness | 0.860 | 10/10 |
| Answer Relevancy | 0.776 | 10/10 |

逐条结果见 `eval-answer-details.jsonl`。等 API 配额恢复后继续补跑。
