# 3. Benchmark 规格

状态：**最小 schema 已冻结（cs329z-minimal-task-1.0）**

HW2 handout 将 problem statement、environment、verification 作为核心组件；本地采用 `request / environment / stopping criteria / scorer` 四元组，将停止条件显式化。这是本地工程映射，不能把三个字段误称为题面的“四元组”。每个任务记录：

```yaml
schema_version: cs329z-minimal-task-1.0
task_id: Txx-slug
split: dev|test
request: string
environment: {root, assets[], network}
stopping_criteria: {max_steps, timeout_sec, success_condition}
expected_artifact: relative path under artifacts/
scorer: {name, version, checks[]}
judge: {enabled, dimensions[]}
```

`checks[].kind` 当前只允许 `json_equal`、`json_field_equal`、`text_contains`；代码 scorer 只读取 attempt manifest 和 artifact，不调用模型。任务集合已冻结在 [03-tasks.json](03-tasks.json)：T01/T02/T03 为开发集，T04 为测试集；T01、T02、T04 是通过样本，T03 是可解释失败样本。正式 HW2 仍需在 `tasks/<task-id>/` 目录中提供 Harbor 文件、oracle artifact、5 个模型 artifact 和 report.pdf。

## P0 判定性复查（2026-11-04）

**冻结了字段不等于任务已可执行/正确可判定。** v1.0 输入资产未落盘、停止条件未由 runner 执行，轨迹是 fixture 构造事件。T04 的 `split=test` 仅是历史标签，已公开使用，不具独立 holdout 性质。当前分数只用于 artifact/scorer smoke。

四个任务补齐后的候选四元组、10 个实际探针及升级门禁见 [13-swe-smith-decidability.md](13-swe-smith-decidability.md)。候选设计未替换已冻结 JSON；采用时需升级版本并重跑。当前正式任务可判定性门禁：**未通过**。

