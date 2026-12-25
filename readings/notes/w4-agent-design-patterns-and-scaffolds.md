# Lecture 6：Agent Design Patterns and Scaffolds

课程：Stanford CS329Z · Engineering AI Agents  
讲义：[lecture06.pdf](../../slides/lecture06.pdf)（86 页，2026-10-12）

## 核心观点

Agent 的能力不只来自模型或工具，还来自围绕模型设计的 scaffold：谁拥有控制流、如何组织推理与行动、如何限制上下文、以及系统如何恢复和迭代。工程上通常把固定流程（workflow）与模型决定下一步的 agent 组合起来，而不是二选一。

## 1. Workflow 与 Agent

| 维度 | Workflow | Agent |
|---|---|---|
| 控制流 | 程序代码预先规定 | LLM 根据观察选择下一步 |
| 适应性 | 分支、路由、循环固定 | 可探索、可根据工具反馈调整 |
| 优势 | 可复现、可调试、成本可估计 | 灵活，适合开放式任务 |
| 典型任务 | 工单分类 → 查政策 → 生成回复 | 用多个工具调查并解决工单 |

真实系统往往是混合体：外层用代码提供边界和可靠性，局部步骤交给 agent 做决策。

## 2. 五种可组合的 Workflow 模式

1. **Prompt chaining（提示词链）**：把大任务拆成有依赖的步骤。准确率和可控性通常提升，但增加延迟与中间状态。
2. **Routing（路由）**：先分类，再将请求送入不同模型、提示词或流程；可针对任务类型优化质量和成本。
3. **Parallelization（并行化）**：将独立子任务并行执行（sectioning），或多次采样后投票（voting）；聚合器负责合并结果。
4. **Orchestrator-workers（编排器–工作者）**：编排器动态决定子任务数量和内容，再派发 worker；适合事前无法枚举子任务的任务。
5. **Evaluator-optimizer（评估器–优化器）**：生成器产出结果，评估器给出可执行反馈，循环改进。前提是反馈标准清晰，且生成器能据此修正。

STORM 是组合这些模式的例子；Archon 则把推理时架构搜索本身作为优化对象。模式的价值在于提供可解释的设计空间，而不是套用固定模板。

## 3. Reasoning / Acting 模式

### ReAct

ReAct 把 **reasoning** 与 **acting** 交替组织：先形成下一步思路，再调用工具，读取 observation 后继续。它说明工具调用不应只是一次性 JSON 预测，推理状态需要显式进入下一轮上下文；原论文也显示，面向 agent 行为的微调能进一步改善效果。

### Reflexion 与 CRITIC

Reflexion 将环境反馈或评估结果转成下一轮 actor 可读取的“记忆”，因此提升来自反思信息，而不只是重复旧轨迹。单纯让模型自评可能降低表现；外部环境反馈或可验证器更可靠。CRITIC 延伸了这个思想：给 verifier 配置外部工具，使验证过程具有行动能力。

### CodeAct

CodeAct 把代码作为 action 的主要形式。相比枚举大量 JSON 操作，代码可以组合多个原子动作、保存中间变量并进行计算；实验中通常以更少的交互轮次完成任务，但必须配合沙箱、权限和资源限制。

### Plan-and-execute：ReWOO 与 LLMCompiler

ReWOO 先生成计划和工具依赖，再执行，减少每一步都重新推理的 token 开销。LLMCompiler 在此基础上支持并行执行和动态重规划，将 agent 的部分行动编译成更接近 workflow 的图。规划并不意味着完全放弃 agent：执行中仍需要处理失败、依赖和新观察。

## 4. Context Engineering

两个原则：

- **Focus the context**：上下文窗口只保留当前任务需要的信息，避免历史和工具输出造成 context bloat。
- **Preserve continuity**：压缩或重建上下文时保留目标、约束、进度、关键事实，并尽量维持 KV cache 的连续性。

讲义列出五种互补策略：

| 策略 | 做法 | 主要取舍 |
|---|---|---|
| Persistent event log | 追加保存系统事件，每次调用前从事件重建输入 | 可审计、可回放；重建成本和上下文选择仍需设计 |
| Memory offloading | 把稳定知识写入记忆或文件，再从当前上下文裁剪 | 可跨轮次保留；检索、更新和冲突处理变复杂 |
| Compaction | 用模型把旧推理、行动、观察总结成更少 token | 节省窗口；摘要可能丢失细节或引入错误 |
| Observation masking | 隐藏或截断旧工具输出，不重新生成摘要 | 快、便宜，适合代码输出；可能丢掉被遮蔽的证据 |
| Context isolation | 用子 agent / 子任务隔离上下文，只返回必要结果 | 控制噪声和 token；增加编排与状态传递成本 |

Progressive disclosure 是 context isolation 的一个实用形式：初始只暴露少量工具和说明，需要时再加载 skill 文件或专门上下文。Pi 将事件日志、skill 文件和 compaction 组合起来；OpenHands 采用不可变事件日志；MemGPT 通过外部记忆让模型主动换入/换出信息。

这些策略可以叠加，例如先把长期知识外置，再对当前事件做 compaction，同时遮蔽很长的旧 observation。

## 5. Pi Minimalist Agent Harness

Pi 的设计哲学是“适配 Pi 到工作流”，而不是让工作流迁就大型框架。默认工具只有 `read`、`bash`、`edit`、`write`，刻意减少工具膨胀；它缺少 sub-agent、权限弹窗、plan mode、待办列表和后台 bash。

Pi 使用 ReAct 风格的 JSON 工具调用；上下文以树状事件结构保存，可以回到历史分支继续不同线程。上下文管理依赖：

1. 将事件日志转换为 LLM 输入；
2. 通过 skill 文件渐进披露能力；
3. compaction 压缩旧上下文。

Pi 与受控 harness 的重要差异是安全边界：它按进程权限运行、没有权限确认弹窗，因此接近始终 auto mode。生产系统应在此基础上补充沙箱、deny rules、审批和可观测性。

## 6. 与 HW1 的对应关系

HW1 的 agentic harness 可直接用来实现本讲模式：

- tool registry / agent loop 对应 ReAct 的观察–行动循环；
- `run_terminal`、deny rules 和 confirm mode 对应 CodeAct 的安全边界；
- compaction、memory、event transcript 对应上下文管理策略；
- `search_emails`、`email_qa`、`daily_digest` 展示 workflow 与 agent 工具的组合；
- tests 中的 token budget、context budget、support email 和 guardrail 检查对应可复现性与评测要求。

## 参考材料

- 论文与脚本：[`_fetch_l6_agent_design_refs.sh`](../../_fetch_l6_agent_design_refs.sh)
- Anthropic：[Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)、[Effective Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- LangChain：[How to Think About Agent Frameworks](https://www.langchain.com/blog/how-to-think-about-agent-frameworks)、[Context Engineering for Agents](https://www.langchain.com/blog/context-engineering-for-agents)
- Pi：[pi.dev](https://pi.dev/)、[tools](https://pi.dev/docs/latest/cli#tools)、[compaction](https://pi.dev/docs/latest/compaction)

