# 1. 问题与范围

状态：**已冻结最小切片；本地 scorer 已运行**

2026-11-04 P0 更正：已运行范围仅为固定 artifact 的评分；没有 Agent 执行、真实输入资产或隔离/预算 runner。以下四元组中的环境与预算是设计约定，完整可判定性门禁未通过；补齐后的候选定义见 [13-swe-smith-decidability.md](13-swe-smith-decidability.md)。

## 任务主张

- 要解决的问题：验证 coding-agent 任务的 request、环境、停止条件和 scorer 能否形成可重放闭环。
- 给定输入：`03-tasks.json` 中 4 个任务（3 dev、1 test）及每个任务声明的初始资产。
- Agent 输出：任务声明的 artifact；原始轨迹保存于 `09-demo-evidence/traces/<run>/trace.json`。
- 成功定义：代码 scorer 的所有检查通过，且退出码为 0、未超时；judge 只补充解释性维度。
- 不在范围内：完整平台、自动搜索、生产部署。

## 四元组草案

| 要素 | 当前记录 |
|---|---|
| request | 任务自然语言请求，见 `03-tasks.json` |
| environment | 隔离工作区、声明资产、断网；正式 HW2 则由 Harbor/Docker 提供 |
| stopping criteria | 每任务 8–10 steps、30s；详见 `05-stopping-criteria.md` |
| scorer | `code-scorer-0.1.0`，确定性 JSON/文本断言 |

