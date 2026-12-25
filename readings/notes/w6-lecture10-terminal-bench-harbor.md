# L10：Terminal-Bench 与 Harbor——怎样让 agent 评测可信

> 课程：2026-10-26，Alex Shaw / Ryan Marten。采集与整理：2026-10-31。
> 讲义：[lecture10.pdf](../../slides/lecture10.pdf)，**64 页**。下文页码均为 PDF 页。
> 来源为实际讲义正文；这是学习整理，没有运行 Harbor 或复现论文成绩。

## 这讲的主线

开发 agent 的关键产物逐渐从手写规则转向任务、环境和评测。L10 用 Terminal-Bench 的任务经验介绍 Harbor：Terminal-Bench 是具体 benchmark；Harbor 是定义、执行、优化和审计不同 benchmark 的基础设施。不能把模型、agent harness 和 evaluation harness 混成同一个对象。

前半段（PDF 2–29）用软件工程、机器学习到 agent 的演变解释为何 evaluation 正在成为开发接口；后半段（PDF 30–64）才落到任务设计、评分、隔离、质量控制和版本管理。

## 术语与任务契约

PDF 42 区分：task 是一个有输入和成功条件的任务；trial 是一次尝试；benchmark 是一组任务；verifier／grader 是评分逻辑；trajectory／trace／transcript 是一次尝试的完整记录；evaluation harness 负责评测执行，agent harness 负责使模型能采取行动。

PDF 43 给出任务组织形式：

```text
my-task/
  instruction.md
  task.toml
  environment/
    Dockerfile
  solution/
    solve.sh
  tests/
    test.sh
```

这里的布局是讲义示例，不是本仓已经实现的任务。任务应能脱离某个特定 agent 独立定义，并支持不同模型或 scaffold 运行。

PDF 38 用从二维示意图生成 `/app/out.step` 的任务说明：检查的不只是“生成了文件”，而是有效格式、水密性、体积、面积、惯性和拓扑等产物性质。最终回答声称成功不能替代环境检查。

## 写任务时必须一起设计的部分

| 部分 | 讲义要点 | 页码 |
|---|---|---:|
| instruction | 充分说明要求，尽可能简洁自然；与 verifier 一一对齐 | 44–45 |
| environment | 尽量接近实际工作环境；真实软件／服务与模拟的取舍；固定易漂移的网络依赖 | 47 |
| verifier | 检查环境最终状态；程序化检查与 agent／LLM judge 分工；审查假阳性与假阴性 | 49 |
| isolation | 隔离 agent 执行与 verifier，防止改测试或污染评分环境；经 artifact 交接 | 51 |
| solution | 参考解用于调试环境和评分器；避免靠 agent 无法获得的硬编码信息通过 | 53 |
| infrastructure | 容错、可复现、独立 trial 并行，以及本地／云端可移植性 | 56 |
| task QA | 静态检查、oracle agent、frontier agents、cheat agents 和轨迹 judge 配合 | 59 |

“instructions 与 tests 一致”有两个方向：要求的东西应被检查；测试不应额外要求题目没说的唯一实现。只运行参考解通过，不能排除过严 verifier；只运行一个模型失败，也不能证明任务本身困难而正确。

## 持续维护与证据

PDF 60 明确说 tasks are software：任务会有 bug。新增模型行为、环境噪声、依赖变化和 reward hacking 都可能暴露原来没发现的问题。

PDF 61 把版本变化区分为 agent environment、verifier 和 metadata，分别对应 rerun、regrade 与 reuse 的需求。不能在评分器修正后继续把旧分数当成同一评测版本，也不能修改任务／资源后只更新一个表格数字。

PDF 62 的要求是 **full receipts for every row**：每个 trial 都要有 trajectory、日志、artifact 和 reward。结果表的每一行都应能追溯到原始运行，而不只展示成功截图。

## 对本仓最小评测的准备动作

以下是个人应用建议，不是本讲新作业要求：

1. 先为一个任务写完整 instruction、环境状态和产物检查，再增加任务数量。
2. 把 agent 目录与 scorer／测试目录隔离，保存被评分 artifact 的指纹。
3. 为一个可接受替代解和一个作弊／假成功解检查 grader 的误判。
4. 在 manifest 中分别记录环境、agent、scorer 和任务版本，以及停止原因。
5. 最小 demo 保留成功与失败各一条；结果按整轮保存，不拼接最佳 trial。

## 阅读与版本边界

- [Terminal-Bench 论文](../papers/04-multi-agent-optimization/2601.11868-terminal-bench.pdf)与[原论文笔记](w6-terminal-bench.md)。论文描述其报告时的版本与结果。
- [Terminal-Bench 项目站快照](../blogs/w6-terminal-bench-project.md)：2026-10-31 首页显示 **4.0**；动态榜单行没有完整采集，不能把论文中的 2.0 成绩外推为当前榜单。
- Harbor 入口：[harborframework.com](https://harborframework.com/)，文档：[docs.harborframework.com](https://docs.harborframework.com/)。讲义中的任务格式与当前文档可能有版本差异，实际运行须锁定版本。
- 讲义多次引用 Anthropic 的 Demystifying Evals；已有[工程文全文](../blogs/w8-anthropic-demystifying-evals.md)。这不是本轮新实验。

