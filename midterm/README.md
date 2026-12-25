# 中期项目材料目录

本目录服务于 **HW2 最小评测、中期 demo 与 midway report**。已取得官方 handout 和 starter 仓库快照，并完成 4 个固定 artifact 的确定性 scorer 运行。原 trace 由 fixture 脚本构造，未执行 Agent；2026-11-04 的 P0 复查发现 verifier 与契约缺口，完整任务门禁未通过。这里的结果不等同于 HW2 要求的 5 次 Gemini/mini-SWE-agent 正式运行。

## 目录

```text
midterm/
  README.md
  01-problem-and-scope.md
  02-agent-and-environment.md
  03-benchmark-spec.md
  03-tasks.json
  00-official-hw2/                 # handout 与 starter 快照（固定 commit）
  04-scorer/
    code-scorer-spec.md
    llm-judge-rubric.md
  05-stopping-criteria.md
  06-baseline-results.md
  07-error-analysis.md
  08-demo-script.md
  09-demo-evidence/
    run-manifest.md
    smoke-result.json
    smoke-result.stdout.json
    traces/.gitkeep
    screenshots/.gitkeep
  10-midway-report-outline.md
  11-open-evidence-gaps.md
  12-smoke-replay.md
  13-swe-smith-decidability.md
```

## 证据等级

- **A：已运行且可重放**：命令、输入、输出、版本和结果齐全。
- **B：静态检查或课程材料确认**：有文件、题面或官网来源，但没有本地运行结果。
- **C：设计／推测**：用于待办或模板，不得写成实验结论。

## 使用顺序

1. 先在 `01`–`03` 冻结任务、环境和四元组。
2. 再在 `04`–`05` 冻结 scorer、judge 和停止条件。
3. 用 `06`–`09` 保存最小运行与 demo 证据，不拼接不同轮次的最佳结果。
4. 最后用 `10`–`11` 组织报告和补证动作。

可重放 smoke、版本指纹和失败分类见 [12-smoke-replay.md](12-smoke-replay.md)。

**P0 阅读与审计**：[SWE-smith 核心工作及证据边界](../readings/notes/w7-swe-smith-verifiable-data.md)；[四元组补充与可判定性审计](13-swe-smith-decidability.md)。10 个注入探针均可重放，4 个不符合审计期望，另有 1 个 status/reward 不一致；不计为模型结果。

## 官方来源（B 级证据）

- 官网课程页：<https://cs329z.stanford.edu/>；当前显示 HW2 Released：2026-11-01，Task Submission Due：2026-11-23 23:59，Peer Reviews：2026-12-02。
- starter/handout：<https://github.com/cs329z/assignment2-harness>，commit `be78339f6e74d58cd426f272f61885d619f6edd1`，Version 26.1.0。
- 本地快照：[00-official-hw2](00-official-hw2/)。handout 规定一个完整 Harbor task、oracle 满分、verifier 检查结果而非仅文件存在、reward ∈ [0,1]、5 次独立 Gemini 3.8 Flash 运行和 report.pdf。
- **完整 starter 副本**（28 个文件，含 `writeup/` 四节模板、`uv.lock`、逐文件 SHA-256）：[readings/assignments/hw2-harness/](../readings/assignments/hw2-harness/)。`00-official-hw2/` 只是为保证本目录证据自足的部分快照，13 个重叠文件已核字节一致；**上游若有变动，以完整副本为准**。

本轮没有启动 Docker/Harbor 或外部模型；`03-tasks.json` 是中期最小切片，不能替代正式提交目录。

