# 4.2 LLM judge 评分规约

状态：**接口已实现；本轮未取得 LLM 响应**

LLM judge 只处理代码 scorer 无法直接判断的可解释质量维度；不得替代确定性断言。

| 维度 | 0 分 | 1 分 | 2 分 |
|---|---|---|---|
| 任务完成 | 未完成或无关 | 部分完成 | 完成且满足要求 |
| 证据／解释 | 无证据或臆测 | 证据不完整 | 证据与输出一致 |
| 格式与约束 | 违反硬约束 | 有可修复偏差 | 完全符合 |

实现：[minimal_judge.py](minimal_judge.py)。它冻结 prompt/rubric、记录模型名、temperature、prompt SHA-256，并要求响应严格为三个 0–2 整数维度。当前运行结果在每条 trace 的 `judge.json` 中均为 `status=not_run`、`reason=NO_LLM_RESPONSE_SUPPLIED`；没有把代码分数伪装成 judge 分数，也没有报告一致率。

