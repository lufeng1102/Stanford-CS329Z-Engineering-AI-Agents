# 7. 错误分析

状态：**已评分 1 个构造失败样本；P0 审计发现 verifier/执行契约缺口**

| 失败样本 | 错误类别 | 触发阶段 | 原始证据 | 是否可复现 | 修复／后续 |
|---|---|---|---|---|---|
| T03-config-repair-fail | 任务输出未满足断言 | `artifacts/config.json` 中 `debug=true` | `code-score.json` 的 `ASSERTION_FAILED`，score=0.0 | 是；重跑字节一致 | 保留失败，不修 scorer；后续可加正确修复轨迹 |

T03 的 `stop_reason=max_steps` 是 fixture 手写值，不能证明真实达到 8-step 上限；事件仅有两条，未运行预算控制。本次分数为 0 的直接证据是字段断言失败，不能归因于模型。

P0 新增 verifier 误拒、子串误接收、类型缺口、身份不符时 fail/1.0、预算未执行等分类；完整实际反例见 [13-swe-smith-decidability.md](13-swe-smith-decidability.md) 和 [audit-result.json](09-demo-evidence/decidability-v1/audit-result.json)。

每个失败保留完整 request、环境、停止原因、原始输出、代码 scorer 和 judge 输入。错误类别只能在查看证据后确定；不能把所有失败归因于模型。

