# 11. 报告证据缺口

状态：**2026-11-04 更新**

P0 复查结论优先于下表原状态：已有 A 级证据仅覆盖 artifact 的 scorer 进程输出。fixture 事件不是真实 Agent 日志，四个声明输入均未落盘，预算/隔离未执行，T04 不具独立测试性。10 个探针发现 4 个审计期望不匹配，另有 1 个 fail/1.0，完整四元组与逐例证据见 [13-swe-smith-decidability.md](13-swe-smith-decidability.md)。正式任务门禁未通过。

| 主张 | 所需证据 | 现有证据 | 缺口 | 补证动作 | 影响 |
|---|---|---|---|---|---|
| 任务定义可复核 | request、environment、停止条件、scorer | handout 26.1.0（B）+ `03-tasks.json`（A/C） | 本地切片不是完整 Harbor task | 按 handout 创建正式 `tasks/<task-id>/` | 影响 HW2 合规性 |
| scorer 结果可信 | 确定性命令、版本、原始输出 | 4 条 `code-score.json`（A） | 仅 4 个 fixture，无 Docker 隔离 | 用 Harbor oracle 和错误样本再验 | 影响泛化结论 |
| judge 可用 | rubric、模型版本、人工复核 | 4 条 `judge.json`（A，均 not_run） | 无 API 响应、无一致率 | 配置批准的 LLM 后双审并保存原文 | 影响主观质量分 |
| demo 可重放 | manifest、轨迹、环境指纹 | manifest + 4 条 trace（A） | fixture agent 非正式 mini-SWE-agent | 冻结正式 run 命令和环境 | 影响演示可信度 |
| 报告结果独立 | 开发／测试隔离、样本分母 | T01–T03 dev，T04 test（A） | 测试集仅 1 个任务 | 增加正式独立测试任务 | 影响泛化结论 |
| HW1 外部提交 | 平台回执、提交编号 | 本地 ZIP（B） | 无上传证据 | 本人核对平台记录 | 影响 HW1 状态表述 |

优先级：先补会改变结论的缺口，再补展示性材料；无法补齐的项目保留为明确限制。

