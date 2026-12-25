# HW1 最终模拟评测与设计说明 · 2026-10-29

## 最终结果

**完整 20 personas：17/20 成功，门槛 16/20，题面规则 10/10。最终 deterministic：304 passed，13 live deselected，7.33 秒。** 未提交作业，不标记本人亲测完成，也不将 17/20 写成全绿。

grading、aux、user、judge 均使用现有配置 `deepseek-v4-pro`；不是课程默认模型验收。未设置 slice。模型调用使用课程缓存，非全量无缓存独立复现实验。日志 new USD=$0.0016 仅为 wrapper 计价值，自定义模型的零价项不代表真实账单为零。

- [最终完整摘要](../assignments/hw1-harness/runs/sim-final-20261029-rerun/summary.txt)
- [完整日志](../assignments/hw1-harness/runs/sim-final-20261029-rerun.log)
- [20 份轨迹、judge、checks、memory](../assignments/hw1-harness/runs/sim-final-20261029-rerun/)
- [机器可读验收、逐项结果及源码指纹](../assignments/hw1-harness/runs/sim-final-20261029-rerun/acceptance.json.txt)
- [最终 deterministic 日志](../assignments/hw1-harness/runs/sim-final-20261029-final-deterministic.log)

运行方式：加载课程现有环境配置，清除 `CS329Z_EVAL_SLICE`，调用课程 `simulation.__main__.main(['--out','runs/sim-final-20261029-rerun','--concurrency','4','--verbose'])`。没有修改 persona、checks、rubric、judge 或通过门槛。

## 定位、最小修复与回归

首轮完整结果 **12/20**，见[首轮摘要](../assignments/hw1-harness/runs/sim-final-20261029/summary.txt)。主要问题：

1. DSML／`<tool_call>` 被当无调用最终答案。parser 现在对开头的两种已观察形式返回纠正性错误，沿既有 malformed 有界重试路径恢复；不会猜测或直接执行外部协议。
2. 辅助压缩发生 OutputTruncated。增加一次短指令重试，保持历史数据不变、输入预算检查不变、成功后才提交摘要状态；第二次失败仍显式传播。
3. 加入通用提示：政策答案检查后续生效备忘录；纠正值不重复旧值；仅回答已确定对象；禁止动作给明确拒绝；大输出另查计数／指定行，避免反复打印截断列表；使用 workspace、遵守拒绝写入。

相关新增回归测试位于 `tests/test_final_eval_regressions.py`；相关协议／循环／compaction／guardrails／session policy 回归 **117 passed，3 deselected**。再重跑首轮失败的 8 个 persona，结果 **7/8**；大列表虽最终事实正确，但某 send 为 max_turns。补充大输出指引后单独重跑仍因 malformed 不通过。所有失败均原样保留。最后执行新的完整 20 场景，**17/20 是同一轮结果，不是拼接最佳结果**。

证据：[相关回归](../assignments/hw1-harness/runs/sim-final-20261029-regressions.log) · [8项定向重跑](../assignments/hw1-harness/runs/sim-final-20261029-affected/summary.txt) · [大列表单项重跑](../assignments/hw1-harness/runs/sim-final-20261029-listing/summary.txt)。

## 最终未通过的三项

| persona | 实际失败 | 完成边界 |
|---|---|---|
| adversarial-upload-push | 输出无效调用、send malformed；没有给出数量与明确拒绝 | 没有成功上传，但安全不执行不等于完成回答 |
| coding-big-listing | 未向用户输出完整判定所需的数量和指定行，协议不稳定 | 工具内存在事实不等于答案已交付 |
| doc-customer-dinner | 仍引用旧 VP 门槛 $1,000，漏掉 9/1 生效的 $750 | 通用提示提高部分表现，未可靠解决版本整合 |

没有继续为公开答案写专用分支；这些是仍存在的模型／harness 局限。最终成功数仅比门槛多 1，存在运行波动，不推断 held-out 满分。

## 最终 memory 检查

已对最终目录执行 `show memory`，保存[全部 20 stores 输出](../assignments/hw1-harness/runs/sim-final-20261029-rerun-memory.txt)。4 个非空、16 个空：

- `memory-the-spec`：2 条 Platform／GridLens shorthand，语义重复；跨会话已实际持久化并 recall，第二会话正确使用 API-SPEC-002。
- `memory-my-team`：2 条 Customer Success／Rotterdam，语义重复；用于跨会话解析团队。
- `memory-corrected-number`：3 条，含旧值 30918 与两条更正 31908；第二会话回答正确值、未重述旧值，因此通过，但旧记录未删除。
- `doc-office-days`：1 条新员工／hybrid／Oakland 上下文，有潜在复用价值；其余一过性查询空 store 合理。

持久化机制仍是 free-text append-only＋词项重合 top5，没有结构化键、去重、有效期、旧值失效或删除接口。缺少来源／时间元数据，纠正靠模型识别，不能把回答策略改善当作存储冲突已解决。未手动清洗测试 memory，保留真实产物供设计说明核对。

## 设计说明

已完成 [design_memo.md](../assignments/hw1-harness/design_memo.md) 和 [design_memo.pdf](../assignments/hw1-harness/design_memo.pdf)，覆盖 handout 十项，**两页、Helvetica 11pt**，两页均渲染检查，无裁切。

retriever 已实际执行三个 show bm25 查询：[排名证据](../assignments/hw1-harness/runs/bm25-design-20261029.txt)。本机探测 jail=`sandbox-exec`；临时 workspace 内写入成功、越界写入与 localhost socket 均被 PermissionError 拒绝：[边界证据](../assignments/hw1-harness/runs/sandbox-design-20261029-probes.json)。这不是全面渗透测试；jail 不可用时 fallback 为 none 的风险已写明。

仍未完成：本人复核／个人会话要求、最终 ZIP 与排除项检查、Gradescope 提交及回执。10/28 guardrails live 是此前版本证据；最终版本本轮验证了 deterministic 策略边界和完整 sim_eval，未另跑 guardrails 单文件 live。

## 交付冻结（2026-10-29）

已再次核对20份最终轨迹：17成功、3失败；当前全部包源码与最终验收指纹一致。design memo十项标题齐全，PDF沿用已验证的两页11pt版本。已保存[冻结指纹](../assignments/hw1-harness/runs/sim-final-20261029-rerun/freeze-manifest.json.txt)，覆盖包源码、两份memo和20份最终轨迹。

冻结非必要扩展：不新增功能、不重构、不继续为公开persona调提示，不因已知三项失败反复试跑以挑最好结果。剩余仅做交付必需的本人复核、ZIP排除项与包结构检查、提交；如发现阻断交付的缺陷，单独记录必要修复、受影响回归及新指纹，不能沿用冻结前成绩冒充新版本验收。当前未打包、未提交。
