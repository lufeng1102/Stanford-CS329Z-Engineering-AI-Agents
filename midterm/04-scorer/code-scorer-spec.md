# 4.1 代码评分器

状态：**已实现并运行（code-scorer-0.1.0）**

## 输入输出

- 输入：`03-tasks.json` 中的任务 ID、attempt manifest、`artifacts/` 下的实际输出。
- 输出：`pass`／`fail`、分项分数、失败原因、评分器版本和可审计证据。
- 评分器必须确定性运行；外部模型不参与代码评分。

## 最小契约

```json
{
  "task_id": "T01-json-normalize",
  "status": "pass|fail",
  "score": 0,
  "failure_code": null,
  "failure_codes": [],
  "scorer_version": "code-scorer-0.1.0",
  "checks": [],
  "evidence": {"attempt_manifest_sha256": "...", "task_spec_sha256": "..."}
}
```

实现：[code_scorer.py](code_scorer.py)。断言为精确 JSON、JSON 字段精确值和文本包含；非零退出、超时、缺 artifact、路径越界和解析错误均失败。输出中保留每条 check 的 actual/expected 或 needle、failure code、任务和 attempt SHA-256。实际回执见 `09-demo-evidence/traces/*/code-score.json`；T01/T02/T04 为 1.0，T03 为 0.0（`ASSERTION_FAILED`）。

