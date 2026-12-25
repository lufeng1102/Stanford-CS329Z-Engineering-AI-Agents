# HW1 预算边界修复与回归（2026-10-26）

## 已执行

- 新增定向用例后运行：**2 failed，4 passed**，复现未配置 aux_lm 时压缩报错，以及大工具结果在紧接的模型调用前被摘要。
- 修复后相关回归：**59 passed，2 live deselected**。
- 补充接近预算上限与无法容纳的观察用例后，全量 deterministic：**301 passed，13 live deselected，0 failed，6.12 秒**。
- 本轮没有调用真实模型，没有运行最终 sim_eval，没有生成提交 PDF 或 ZIP。

## 实现变化

1. Session 明确选择 `config.aux_lm if config.aux_lm is not None else lm`，通过配置副本将同一辅助调用对象传给 compaction。配置了 aux 时摘要仍使用 aux；未配置时按题面回退 lm。
2. 工具结果在进入 transcript 前按完整固定消息开销计算可用空间，包括 system、当前请求与工具结果消息开销；将剩余空间的一半作为工具观察上限，为摘要和其他消息留出空间，截断标记包含在上限内。
3. ContextBuilder 保护最后一条 assistant 之后尚未交给模型的 tool_result/error；摘要空间根据这些原样消息的实际占用调整，旧历史才能被压缩。
4. 固定消息或最新观察无法容纳时显式抛出 ContextBudgetError，不静默丢失最新观察。辅助调用失败与预算检查失败均不提交摘要边界。

“原样保留”指 transcript 中已按观察策略截断的 tool_result 内容，与下一次模型输入一致；不承诺无限长原始工具输出全部进入上下文。当前截断策略不新增完整输出落盘功能。

## 测试覆盖

- 未配置 aux_lm 的实际 Session 压缩回退，所有记录的辅助与主调用输入均在预算内。
- 接近上限的最新工具结果在压缩时原样保留。
- 3000 行工具输出与较长当前请求共存，下一次输入原样包含记录的工具结果且完整消息预算不超限。
- 无法容纳的最新观察在辅助调用前失败，摘要边界保持未提交。
- 原有增量摘要、辅助失败、60 次主调用、terminal、agent loop、策略与交互等全量离线回归。

新增与调整的测试位于 `readings/assignments/hw1-harness/tests/test_compaction_edges.py`。实现改动位于同项目 `cs329z_hw1/adapters.py` 与 `cs329z_hw1/compaction.py`，未修改课程提供的计数器或配置类型。

全量命令（项目根目录）：

```sh
.venv/bin/python -m pytest -o addopts='' -m 'not live' -q -ra -p no:cacheprovider
```

## 仍待执行

- memory 等完整单文件 live，以及真实摘要保留用户约束的验证。
- 最终模拟用户评测及 memory 内容审查。
- 五类本人亲测、field_notes.pdf、design_memo.pdf、ZIP 内容检查与提交。

本结果验证已有离线用例及新增边界，不代表任意极小预算都能完成任务，也不代表 live 或提交已完成。
