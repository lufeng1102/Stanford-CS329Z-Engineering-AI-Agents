# Week 5：AutoGen 与 MetaGPT 的 Agent 编排适用场景

> 主题：Multi-Agent Systems  
> 核心材料：[AutoGen](../papers/04-multi-agent-optimization/2308.08155-autogen.pdf) · [MetaGPT](../../../CS2680/readings/papers/05-multi-agent-architecture/metagpt.pdf) · [Towards a Science of Scaling Agent Systems](../../../CS2680/readings/papers/05-multi-agent-architecture/scaling-agent-systems.pdf)

## 1. 核心区别

AutoGen 和 MetaGPT 都能组织多个 LLM Agent，但默认设计哲学不同：

- **AutoGen** 面向过程不确定、需要动态协商的任务，核心抽象是可对话 Agent 和 Conversation Programming。
- **MetaGPT** 面向过程稳定、可以标准化交付的任务，核心抽象是 SOP、专业角色和结构化工件。

这不是严格的能力边界。AutoGen 也可以实现固定工作流，MetaGPT 也可以扩展角色和流程；区别在于使用各自默认抽象时，哪类任务更自然、需要补的控制代码更少。

最短决策规则：

> 不知道下一步该做什么，需要根据中间发现动态决定由谁继续，优先 AutoGen。  
> 已经知道工作应经过哪些阶段，以及每个阶段必须产出什么，优先 MetaGPT 式 SOP。

## 2. AutoGen：动态对话与编排

AutoGen 的核心是 `ConversableAgent`。Agent 通过消息、工具调用、自动回复、人工输入和下一发言者选择推进任务。工作流可以在运行时根据观察动态变化。

### 2.1 探索性问题

适合事先不知道完整解题路径，需要根据中间发现调整调查方向的任务。

例如企业研究：

```text
Research Agent：搜索公司与行业信息
Financial Agent：分析财务数据
Risk Agent：调查诉讼和监管风险
Coordinator：根据新证据继续派发任务
```

开始时无法确定要搜索多少信息源，也无法确定哪个发现会触发下一轮调查，因此固定线性 SOP 容易过早约束问题。

典型场景：

- Deep Research
- 竞争情报
- 故障根因调查
- 安全事件响应
- 开放式数据分析
- 科研假设搜索

### 2.2 多视角讨论、批评和验证

适合需要多个角色提出不同方案，再通过 Critic、Judge 或用户完成选择的任务。

```text
Proposer
  ↓
Critic / Domain Expert / Security Reviewer
  ↓
Revised Proposal
  ↓
Judge 或 Human Approval
```

典型场景：

- 架构方案评审
- 安全威胁建模
- 投资研究
- 医疗会诊辅助
- 法律条款审查
- 内容事实核查

这类任务的价值来自真实的视角差异和验证能力，而不是简单让多个相同 Prompt 的 Agent 重复生成答案。

### 2.3 异构工具与动态路由

适合不同 Agent 拥有不同权限、工具或领域能力，由 Coordinator 根据任务状态选择调用对象的系统。

```text
Coordinator
 ├── SQL Agent
 ├── Web Search Agent
 ├── Code Execution Agent
 ├── Email Agent
 └── Human Proxy
```

可用于企业知识助手、复杂客服、跨数据源分析和运维调查。这里使用多个 Agent 的正当理由是工具、权限或上下文需要隔离，而不是角色名称更多。

### 2.4 Human-in-the-loop

AutoGen 的对话循环适合在不确定节点请求用户判断：

```text
Agent 制定或修改计划
  ↓
用户批准、拒绝或补充信息
  ↓
Agent 执行
  ↓
用户检查结果
```

适合高风险命令、外部消息发送、资金操作、生产环境变更和缺少关键业务信息的任务。

### 2.5 拓扑与角色经常变化

同一个入口面对的任务差异很大时，所需角色和调用顺序无法固定。例如一次请求需要 Researcher + Coder，另一次需要 Legal + Data Agent。动态 speaker selection、handoff 和按需创建 Agent 更合适。

### 2.6 AutoGen 的反模式

以下场景不应默认使用自由对话式编排：

- 每次都执行相同的稳定流程。
- 交付物必须符合严格 Schema。
- 对确定性、审计和低成本要求很高。
- 任务主要是严格顺序状态机。
- 单 Agent + tools 已经可以可靠完成。

可以用 AutoGen 实现这些流程，但必须额外加入状态机、预算、最大轮数、终止条件、结构化消息和验证器。否则主要风险是对话循环、上下文丢失、角色冲突和成本失控。

## 3. MetaGPT：SOP 与结构化交付

MetaGPT 把软件公司的标准作业流程编码为专业角色、依赖关系和结构化交付物。后续 Agent 消费前序工件，而不是依赖自由对话摘要。

### 3.1 标准化软件研发

这是 MetaGPT 最原生的场景：

```text
需求
  ↓
Product Manager：PRD 与 User Stories
  ↓
Architect：系统设计、接口和数据结构
  ↓
Project Manager：任务拆分
  ↓
Engineer：代码实现
  ↓
QA Engineer：测试与验收
```

适合：

- 小型应用与内部工具生成
- API 服务和脚手架项目
- 已明确需求的功能模块
- 重复出现的项目初始化流程
- 从设计文档到代码和测试的批量生产

这里的关键不是模拟公司职位，而是每个阶段都有明确输入、输出、完成条件和责任边界。

### 3.2 稳定的企业业务流程

任何可以写成 SOP 的流程，都可以借鉴 MetaGPT 的编排方式。例如报告生产：

```text
Data Agent：生成结构化数据
  ↓
Analyst Agent：生成分析结论
  ↓
Writer Agent：生成报告
  ↓
Compliance Agent：检查敏感内容
  ↓
Publisher Agent：生成最终版本
```

其他适用场景：

- 招聘筛选
- 合同生成与审查
- 周报和经营分析
- 市场活动策划
- 采购审批材料
- 客诉处理
- 审计材料整理

### 3.3 强交付物驱动的任务

如果每一阶段都能产出可验证工件，MetaGPT 式编排更可靠：

- JSON 或数据库记录
- PRD、设计文档和风险清单
- API Schema 与 SQL
- 代码、配置文件和测试报告
- 审批记录和合规检查结果

结构化工件同时承担三项职责：跨 Agent 通信协议、后续阶段的事实来源、失败后的回溯状态。

### 3.4 强审计和责任边界

角色、依赖和交付物明确后，系统较容易回答：

- 谁生成了这项结论？
- 使用了哪些输入和版本？
- 哪一步执行了验证？
- 为什么允许进入下一阶段？
- 失败后应从哪个 checkpoint 恢复？

因此它更适合金融、车载、IoT、政企办公和其他需要审计的场景。

### 3.5 批量、重复执行

同一个流程需要重复执行时，SOP 和工件 Schema 的投入可以被摊薄：

- 每日设备异常报告
- 每周车队运营报告
- 批量客户反馈分析
- 每次发布前的测试、安全扫描和文档更新
- 多租户采用相同规则的合规处理

### 3.6 MetaGPT 的反模式

以下场景不适合直接套固定角色流水线：

- 任务目标本身不清楚。
- 中间发现可能完全改变任务方向。
- 角色和步骤需要频繁动态变化。
- 任务需要大量开放式讨论或假设探索。
- 任务很短，SOP 成本高于执行成本。
- 严格顺序状态必须由同一个 Agent 连续维护。

主要风险是流程僵化，以及错误通过结构化工件沿流水线传播。结构化不等于正确，因此关键工件仍需要确定性验证或人工审批。

## 4. 编排选择对照

| 判断维度 | AutoGen | MetaGPT |
|---|---|---|
| 默认控制模型 | 运行时对话与动态路由 | 预定义 SOP 与依赖图 |
| 步骤能否提前确定 | 不要求 | 最好能够确定 |
| Agent 顺序 | 动态选择、handoff | 固定或半固定 |
| 主要通信载体 | 消息和对话 | 结构化工件 |
| 开放式探索 | 强 | 弱 |
| 重复生产流程 | 需要额外约束 | 强 |
| 工具与权限隔离 | 自然 | 按角色固定 |
| Human-in-the-loop | 任意对话节点 | 阶段检查点 |
| 可审计性 | 需要额外设计 | 相对容易 |
| 终止控制 | 必须显式设计 | SOP 边界较清晰 |
| 主要风险 | 循环、上下文损失、成本失控 | 僵化、上游错误级联 |

## 5. 推荐的生产组合：固定主流程 + 局部动态协作

生产系统通常不应在 AutoGen 和 MetaGPT 之间二选一。更稳妥的方式是让确定性工作流掌握外层控制权，只在确实需要探索的阶段启动动态 Multi-Agent：

```text
外层：MetaGPT 式确定性 SOP
  ↓
复杂阶段：AutoGen 式动态调查或多专家讨论
  ↓
输出符合 Schema 的结构化工件
  ↓
确定性验证器
  ↓
返回外层 SOP
```

以车载事故分析为例：

```text
事件采集与时间对齐
  ↓
证据标准化
  ↓
动态调查
   ├── 车辆状态 Agent
   ├── 道路环境 Agent
   ├── 驾驶行为 Agent
   └── 规则与责任 Agent
  ↓
结构化事故结论
  ↓
规则校验与合规审查
  ↓
人工批准
```

外层 SOP 保证状态、权限、审计和终止；内层动态协作提供并行调查、多视角检查和不确定性处理。

## 6. 增加 Agent 前必须满足的准入门槛

下面不是设计讨论清单，而是 Go / No-Go Gate。每一项都必须有可检查的证据；如果任务分解、验证和同预算收益三个核心条件中任一项不满足，默认不增加 Agent。

### 6.1 Task Fit：任务确实需要协作

- [ ] **已有强 Single-Agent 基线**：使用相同模型、工具、上下文和总推理预算完成评测。不能拿弱 Single-Agent 与精心调优的 Multi-Agent 比。
- [ ] **至少存在两个可独立推进的子任务**：每个子任务能够在较少同步的情况下产生有用工件。严格顺序、强共享状态任务默认保留 Single-Agent。
- [ ] **协作带来真实互补性**：Agent 之间至少在工具、权限、数据源、上下文、模型能力或验证职责上有可说明的差异。只给同一模型换角色名不算互补。
- [ ] **交互需求高于拆分成本**：并行探索、异构证据或交叉验证确实是瓶颈，而不是单 Agent 的 Prompt、检索或推理预算尚未调好。
- [ ] **复杂度来自任务而不是架构**：不能为了使用框架而把本来三步完成的任务人为拆成多个职位和对话轮次。

### 6.2 Coordination Contract：协作协议已明确

- [ ] **每个 Agent 有明确输入、输出和完成条件**：Handoff 传递结构化工件或 Schema，而不是未经约束的自然语言摘要。
- [ ] **共享状态有唯一所有者**：明确谁可以写入、如何版本化、冲突如何合并，以及旧状态何时失效。
- [ ] **消息是最小充分信息**：定义哪些字段必须共享、哪些内容不得广播，避免上下文复制、信息隐藏和无关消息淹没关键信号。
- [ ] **存在终止条件**：最大轮数、最大重复次数、完成 Sentinel、无进展检测和超时均由代码控制，不能完全依赖 Agent 自觉停止。
- [ ] **重试具有幂等性**：工具副作用、外部消息、订单和文件写入必须支持去重、回滚或人工确认。
- [ ] **有可观测的 Trace**：记录 Agent、输入、输出、工具调用、Handoff、状态版本、Verifier 结果和终止原因，能够使用 MAST 一类分类法定位失败。

### 6.3 Verification：验证能力强于生成复杂度

- [ ] **关键阶段有局部验证**：不能只在最后检查是否输出了文件；代码要运行测试，检索要检查证据覆盖，计划要检查约束。
- [ ] **聚合前有独立验证瓶颈**：Centralized / Hybrid 架构应由不依赖候选自报结论的组件过滤错误。
- [ ] **Verifier 有已知精度和失败边界**：弱 LLM Judge 不能作为唯一正确性来源，尤其不能让多个 Agent 通过互相同意代替事实验证。
- [ ] **高风险动作有人或确定性规则兜底**：资金、权限、生产变更和外部发送必须有审批、策略引擎或可回滚事务。

### 6.4 Economics：同预算收益已经被证明

- [ ] **预先声明成功门槛**：例如在同一测试集、相同 Token 预算下，成功率至少提高 5%，且 P95 延迟和单任务费用不超过业务上限。
- [ ] **同时报告质量与成本**：至少记录成功率、Token、模型调用数、轮数、P50/P95 延迟、费用和人工介入率。
- [ ] **做 Equal-compute 对照**：将 Multi-Agent 与 Single-Agent high effort、Best-of-N、Self-Consistency 或 verifier rerank 比较，而不只与单次低预算回答比较。
- [ ] **收益在重复运行和难例切片上稳定**：平均分提升不能由少量离群任务驱动；必须单独检查顺序任务、工具密集任务和长程任务。
- [ ] **存在降级路径**：超预算、协调失败或 Agent 不可用时，可以回到 Single-Agent、确定性 Workflow 或人工处理。

### 6.5 量化证据：为什么这些条件是硬门槛

[Towards a Science of Scaling Agent Systems](../../../CS2680/readings/papers/05-multi-agent-architecture/scaling-agent-systems.pdf) 在 6 个 Agentic benchmark、3 个模型家族和 260 个配置上，用相同 Prompt、工具接口和总推理 Token 比较五种架构。结果不是“Agent 越多越好”，而是强烈依赖任务与拓扑：

| 证据 | 数值 | 对准入检查的含义 |
|---|---:|---|
| MAS 相对 SAS 的总体平均改进 | `-0.3%` | 默认先用 Single-Agent，Multi-Agent 必须举证 |
| 跨任务性能跨度 | `-70.0%` 到 `+80.8%` | 平均数不能替代任务级架构选择 |
| Finance Agent | Centralized `+80.8%`；Decentralized `+74.5%` | 可独立分析、最后统一综合的任务确实能获益 |
| BrowseComp-Plus | Decentralized `+9.2%` | 高熵搜索适合多路探索，但收益远小于 Finance |
| PlanCraft | Independent `-70.0%`；Centralized `-50.3%` | 严格顺序任务被拆分后，协调会占用推理预算 |
| SWE-bench Verified | 所有 MAS 约 `-2%` 到 `-15%` | 强 Single-Agent 基线下，增加 Agent 可能只有成本 |
| 能力饱和边界 | SAS 超过约 `45%` 后常见负收益 | 先测强基线，再决定是否协作 |
| 协调开销 | Independent `58%`、Decentralized `263%`、Centralized `285%`、Hybrid `515%` | Agent 数和消息轮次必须有硬预算 |
| Trace 错误放大 | SAS `1.0×`、Centralized `4.4×`、Hybrid `5.1×`、Decentralized `7.8×`、Independent `17.2×` | 无集中验证的并行候选不能直接聚合 |
| 每 1K Token 成功产出 | SAS `67.7`；Independent `42.4`；Decentralized `23.9`；Centralized `21.5`；Hybrid `13.6` | 只看成功率会掩盖明显的计算效率下降 |
| 架构选择模型 | 留出配置上 `87%` 正确 | 架构可以数据驱动选择，但该数字不是跨域保证 |

论文的回归结果还显示：工具数量与协调效率之间存在显著负交互（`β=-0.096, p=0.002`），Single-Agent 基线与 Agent 数之间也存在负交互（`β=-0.236, p=0.004`）。这支持两个反直觉结论：工具更多不自动意味着需要更多 Agent；基础模型越强，也不自动意味着 Multi-Agent 收益越大。

### 6.6 反方论点：不增加 Agent 的默认理由

1. **更多 Agent 可能只是更多 Test-time Compute**：如果 Single-Agent 使用相同 Token 做 high effort、搜索或 Self-Consistency 就能达到同等效果，多 Agent 没有证明协调本身产生价值。
2. **顺序任务不能靠并行解决**：计划、CLI 操作、状态机和事务流程需要连续状态；拆分会把原本用于推理的 Token 变成同步消息。
3. **角色名不等于认知多样性**：相同模型、相似 Prompt 和相同数据源往往产生相关错误，多个答案不等于独立证据。
4. **通信协议不能修复所有协作问题**：MCP、A2A 或统一 Schema 可以解决格式互操作，却不能保证 Agent 会主动澄清、共享关键信息、采纳他人输入或保持 reasoning-action 一致。
5. **Verifier 不是银弹**：只做编译、格式或最终阶段检查，会漏掉运行时错误、错误假设和早期分解错误；Verifier 自身也可能错误确认。
6. **高 Single-Agent 基线压缩了改进空间**：当单 Agent 已经可靠，协调成本更容易超过剩余可提升空间。
7. **动态协作扩大攻击与权限面**：更多消息、工具和 Agent 增加 Prompt Injection、权限混淆、数据泄漏和不可逆副作用的入口。
8. **可维护性会随拓扑非线性增长**：问题可能来自模型、Prompt、工具、状态、Handoff、聚合器或终止逻辑，复现和归因比单循环困难得多。

因此，“需要多个视角”不是充分理由。只有当互补性、可并行性、验证能力和同预算收益同时成立时，增加 Agent 才是架构选择，而不是复杂度偏好。

## 7. 最终判断

AutoGen 更适合不确定、动态、异构的协作问题；MetaGPT 更适合可标准化、可重复、交付物驱动的生产流程。

两者真正可迁移的原则分别是：

- **AutoGen**：让控制权能够随观察动态流动，但必须限制循环、预算和权限。
- **MetaGPT**：先定义流程和交付契约，再创建 Agent；用工件和验证代替自由闲聊。

生产系统的默认选择应是：确定性代码管理外层流程和状态，只把无法提前编码的局部判断交给 Agent。

## 8. 后续研究：从手工编排到自动架构搜索

AutoGen 和 MetaGPT 之后，Multi-Agent 研究的主线逐渐从“人工定义多个角色”转向动态团队、可优化通信图和自动架构搜索：

```text
固定角色 / 固定流程
        ↓
动态选择 Agent
        ↓
动态生成通信拓扑
        ↓
自动搜索或演化整个编排程序
        ↓
根据任务特征决定是否应该使用 Multi-Agent
```

“基于 AutoGen 和 MetaGPT”可以有两种含义：一类工作明确引用并改进二者的固定角色或固定拓扑；另一类延续相同问题设定，但重点研究自动编排、可靠性和扩展规律。

### 8.1 DyLAN：动态选择 Agent 和通信结构

[A Dynamic LLM-Powered Agent Network for Task-Oriented Agent Collaboration](../papers/04-multi-agent-optimization/2310.02170-dynamic-agent-network.pdf) 明确引用 AutoGen 和 MetaGPT，并指出手工设计的静态团队不能适配不同任务。

DyLAN 使用两阶段流程：

```text
候选 Agent 集合
  ↓
试运行并计算 Agent Importance Score
  ↓
选择对当前任务贡献最大的 Agent
  ↓
动态建立通信网络
  ↓
完成正式任务
```

主要机制：

- 将多轮协作表示为 Temporal Feed-Forward Network。
- 使用前向和反向消息传播估计 Agent 的贡献。
- 根据任务选择 Agent，而不是长期固定团队。
- 支持动态通信、Early Stopping 和团队裁剪。

它可以理解为：保留 AutoGen 的动态消息交互和 MetaGPT 的专业角色，但团队成员和连接关系由当前任务决定。

### 8.2 GPTSwarm：把 Multi-Agent 表示成可优化图

[GPTSwarm: Language Agents as Optimizable Graphs](https://arxiv.org/abs/2402.16823) 将 Agent、工具和操作表示成节点，将消息传递表示成边：

```text
Agent / Tool / Operation = Node
Message flow = Edge
Multi-Agent workflow = Graph
```

AutoGen 的 conversation pattern 和 MetaGPT 的 SOP 主要由开发者定义；GPTSwarm 则进一步把通信拓扑和节点 Prompt 变成可优化对象。它适合拥有稳定评测集、能够反复搜索和验证图结构的任务。

### 8.3 AFlow：自动生成 Agent Workflow

[AFlow: Automating Agentic Workflow Generation](https://arxiv.org/abs/2410.10762) 将 Agent 工作流表示成代码或计算图，并通过搜索自动改进：

- 节点数量和类型
- 调用顺序
- 条件分支与循环
- 聚合方式
- 验证与重试

相对 MetaGPT，AFlow 不要求人提前确定完整 SOP；相对 AutoGen，它不主要依赖运行时自由对话，而是利用评测反馈搜索表现更好的工作流。

### 8.4 MaAS：按 Query 搜索 Multi-Agent 架构

[Multi-Agent Architecture Search via Agentic Supernet](https://openreview.net/forum?id=imcyVlzpXh)（MaAS，ICML 2025）将候选角色、工具、拓扑、聚合器和验证节点组成 Agentic Supernet：

```text
Agentic Supernet
 ├── 不同角色
 ├── 不同拓扑
 ├── 不同工具
 ├── 不同聚合方式
 └── 不同验证节点
```

然后针对具体 Query 搜索合适的子架构。它针对的是 AutoGen 和 MetaGPT 的共同限制：同一组人工预设角色和拓扑不一定适合每个任务。

### 8.5 Evolving Orchestration：自动演化编排逻辑

[Multi-Agent Collaboration via Evolving Orchestration](https://arxiv.org/abs/2505.19591) 把编排器本身视为可优化程序，根据任务反馈演化：

- 任务分解方式
- Agent 调用顺序
- Agent 通信关系
- 结果聚合策略
- 重试和验证逻辑

它比动态选择团队成员更进一步，优化对象是完整的 orchestration program。

### 8.6 Magentic-One：动态 Manager-Worker

[Magentic-One: A Generalist Multi-Agent System for Solving Complex Tasks](https://arxiv.org/abs/2411.04468) 与 AutoGen 的关系最直接，由 Microsoft AutoGen 团队提出。典型角色包括：

- Orchestrator
- WebSurfer
- FileSurfer
- Coder
- ComputerTerminal

Orchestrator 使用 task ledger 和 progress ledger 持续规划、检查进度和重新分配任务。它保留专业 Agent，但不像 MetaGPT 那样预先固定完整软件工程流水线，适合网页、文件、代码和终端混合的开放式任务。

### 8.7 MAST：从新架构转向失败诊断

[Why Do Multi-Agent LLM Systems Fail?](../papers/04-multi-agent-optimization/2503.13657-why-multi-agent-fail.pdf) 不提出新的通用编排器，而是分析 MetaGPT、ChatDev、AG2 等系统的 1,642 条执行轨迹，建立 Multi-Agent System Failure Taxonomy 与 MAST-Data。

六个代表性系统在各自 benchmark 上的失败率为 `41%–86.7%`。由于系统使用的任务和模型不同，这些失败率不能用于直接排名，但足以否定“成熟 Multi-Agent 框架默认可靠”的假设。

MAST 将观察到的失败分成三类：

| 失败类别 | 占比 | 典型失败模式 |
|---|---:|---|
| System Design Issues | `44.2%` | 违反任务要求 `11.8%`、步骤重复 `15.7%`、丢失历史 `2.8%`、不知道何时结束 `12.4%` |
| Inter-Agent Misalignment | `32.3%` | 不澄清 `6.8%`、任务偏航 `7.4%`、忽略他人输入 `1.9%`、Reasoning-Action 不一致 `13.2%` |
| Task Verification | `23.5%` | 过早终止 `6.2%`、无或不完整验证 `8.2%`、错误验证 `9.1%` |

这些数据给出三条架构层面的反方论点：

1. **失败不只是底层模型不够强**：最大类别是系统设计，角色、Prompt、状态和终止逻辑本身就能制造失败。ChatDev 在保持用户 Prompt 和 GPT-4o 不变时，仅改善角色和决策权设计就把任务成功率提高 `9.4%`。
2. **标准化通信不等于有效协作**：Agent 即使使用同一框架和自然语言通信，仍会隐藏信息、忽略输入或基于错误假设继续执行，说明格式协议不能替代对他人信息需求的建模。
3. **有 Verifier 不等于验证充分**：MetaGPT 和 ChatDev 虽然有显式检查，仍会通过只验证编译或格式的浅层检查而遗漏运行时错误。论文的多层验证干预在 ChatDev ProgramDev 上带来 `15.6%` 成功率提升，说明验证必须覆盖中间阶段和真实执行。

它代表一项重要转向：不再只问怎样增加 Agent，而是系统分析角色、通信、验证和终止为什么失败。MAST 更适合作为新系统的评测、诊断和可观测性基础；对应的上线准入条件见[增加 Agent 前必须满足的准入门槛](#6-增加-agent-前必须满足的准入门槛)。

### 8.8 Scaling Agent Systems：先决定是否应该使用 Multi-Agent

[Towards a Science of Scaling Agent Systems](../../../CS2680/readings/papers/05-multi-agent-architecture/scaling-agent-systems.pdf) 对比 Single-Agent、Independent、Centralized、Decentralized 和 Hybrid 五种架构。

这篇论文的核心问题是：**在什么任务和模型条件下，Multi-Agent 协作相对于一个强 Single-Agent 基线确实有价值？** 作者不把“更多 Agent”当成默认增益，而是把架构、模型能力、任务结构和协调成本放到同一个可测量框架中。

#### 8.8.1 研究设计与核心贡献

- **受控评测**：在 6 个 Agentic benchmark、3 个 LLM 家族、5 种架构（SAS + 四种 MAS）上评估 260 个配置。统一 Prompt、工具接口和总推理预算，尽量把差异归因于协调结构，而不是实现细节。
- **Agentic 任务定义**：任务必须同时具有顺序依赖、部分可观测性和根据反馈调整策略的需求。静态的一次性问答不能直接外推到 Multi-Agent 系统。
- **量化协调指标**：测量协调开销、消息密度、工作冗余、协调效率和 trace-level error amplification，而不仅看最终准确率。
- **Scaling principle**：用混合效应回归把模型能力、工具数量、Single-Agent 基线、Agent 数量和协调指标联系起来。模型在六个 benchmark 上的交叉验证 `R²=0.373`；使用任务实测能力指标 ACI 时为 `R²=0.413`。
- **架构选择预测**：在留出的配置上，模型能够以 87% 的准确率选出表现最好的架构，说明“相对架构偏好”比绝对跨域成绩更可预测。

论文的贡献不是又提出一个运行时框架，而是把“是否使用 Multi-Agent、选什么拓扑”从经验判断推进到测量和预测问题。

#### 8.8.2 五种架构在论文中的含义

| 架构 | 通信与控制 | 论文中隔离的因素 | 典型风险 |
|---|---|---|---|
| SAS | 单一推理循环 | 统一上下文、零协调开销 | 分解和交叉验证能力有限 |
| Independent | 多个 Agent 独立运行，最后简单聚合 | 纯并行/ensemble 效果 | 没有交叉验证，错误容易重复和传播 |
| Centralized | Orchestrator 分派、监控和聚合 | 层级控制与验证瓶颈 | 编排器瓶颈和高消息开销 |
| Decentralized | Agent 之间点对点交流或 debate | 同行信息融合 | 通信复杂、状态分裂、终止困难 |
| Hybrid | 中央编排 + 有限 peer communication | 层级与横向交流的组合 | 结构最复杂，开销可能最高 |

这里的 `Independent` 更接近“并行集成”，不等同于笔记前文的自由协作；`Centralized` 与 AutoGen/Manager-Worker 以及部分 MetaGPT 流程较接近，但论文的定义重点是控制拓扑，而不是角色名称。

#### 8.8.3 关键实验结果

总体上，MAS 相对 SAS 的平均改进接近 0（六个 benchmark 汇总约 `-0.3%`），但不同任务的区间极大，约从 `-70.0%` 到 `+80.8%`：

| 任务类型 | 最佳/典型结果 | 解释 |
|---|---:|---|
| Finance Agent | Centralized `+80.8%`，Decentralized `+74.5%` | 收入、成本、市场和监管信息天然可并行分析，最后需要综合 |
| BrowseComp-Plus | Decentralized `+9.2%` | 高熵网页搜索适合多路探索 |
| Workbench | Decentralized 约 `+5.6%` | 有一定并行空间，但工具和协调成本会抵消收益 |
| PlanCraft | Independent `-70.0%`，Centralized `-50.3%` | 顺序约束任务被人为拆开，协调消息替代了必要推理 |
| SWE-bench Verified | MAS 约 `-2.1%` 至 `-14.9%` | Single-Agent 基线已经较强，额外协调收益有限 |
| Terminal-Bench | Independent 约 `+1.7%`，Centralized `-19.2%` | 工具较少时，复杂编排不一定值得 |

论文给出三个具有工程意义的规律：

1. **能力饱和效应**：当 SAS 基线准确率已经超过约 45% 时，继续增加 Agent 往往收益递减甚至变成负收益。
2. **工具-协调权衡**：工具越多、工具链越复杂，通信、状态同步和上下文分片的成本越容易超过并行收益。
3. **验证拓扑影响错误放大**：trace-level error amplification 约为 SAS `1.0`、Centralized `4.4`、Hybrid `5.1`、Decentralized `7.8`、Independent `17.2`。中央验证瓶颈可以在聚合前拦截错误，但不能消除所有问题。

相应的协调开销也很大：相对 SAS，Independent、Decentralized、Centralized、Hybrid 的实验开销约为 `58%`、`263%`、`285%` 和 `515%`。因此不能只报告成功率，必须同时报告 Token、延迟、调用数和成本。

#### 8.8.4 对 AutoGen 和 MetaGPT 的直接启示

- **AutoGen** 的动态对话并不自动带来收益。对于顺序性强、状态必须持续一致的任务，动态路由可能只是增加消息和上下文损失。
- **MetaGPT** 的 SOP 适合阶段清晰、交付物可验证的任务，但固定角色和阶段也可能把本来不需要拆分的任务过度组织化。
- 真正的选择依据不是“开放式任务用 AutoGen、软件工程用 MetaGPT”这一标签，而是：子任务是否可并行、信息是否可独立获取、是否有全局状态、是否需要集中验证。
- MAST 关注失败模式；本论文进一步回答“哪些任务会因某种拓扑而失败”，两者应组合使用：先用 Scaling 指导架构选择，再用 MAST 诊断运行轨迹。

#### 8.8.5 可落地的架构选择流程

```text
先运行强 Single-Agent 基线
        ↓
测量任务的顺序依赖、可分解性、工具数量和部分可观测性
        ↓
估算协调开销、消息密度、冗余和验证需求
        ↓
选择 SAS / Centralized / Decentralized / Hybrid
        ↓
用相同预算做对照实验
        ↓
同时检查成功率、成本、延迟、错误放大和失败模式
```

一个实用的初始规则是：

- **SAS**：任务短、严格顺序、共享状态强、SAS 已经较强。
- **Centralized**：子任务相对独立，需要统一综合、进度管理或最终验证。
- **Decentralized**：需要多个独立视角探索高熵空间，且通信可以控制。
- **Hybrid**：确实同时需要中央约束和局部协商，但应先证明额外复杂度值得。
- **Independent**：只适合低耦合 ensemble 或候选生成，不能把它当作可靠协作系统。

#### 8.8.6 论文边界

论文的 87% 架构选择准确率是对其测试配置和任务范围的交叉验证结果，不是对所有生产任务的普适保证。六个 benchmark、固定工具接口和有限的五种拓扑仍然不能覆盖真实系统中的权限、记忆、人工审批和长时程故障。更稳妥的做法是把它当作架构选择的先验和实验设计指南，而不是脱离本地数据的自动决策器。

### 8.9 Multi-Agent Computer Use：面向长程 GUI 任务的层级编排

[Multi-Agent Computer Use](../../../CMU-11-768/readings/papers/05-planning/multi-agent-computer-use.pdf) 将 Manager 与一组同构 Computer-Use Worker 组合起来，用动态任务分解和并行执行处理长程 GUI 任务。

它的重点不是创建更多固定专家，而是让较强 Manager 持续维护全局计划、根据屏幕状态委派子任务，并让 Worker 并行完成局部操作。它说明 Manager-Worker 架构正在从通用对话和软件生成扩展到真实、部分可观测的交互环境。

### 8.10 研究演进对照

| 工作 | 编排由谁定义 | 相比 AutoGen / MetaGPT 的新增点 |
|---|---|---|
| AutoGen | 开发者定义 Agent 与对话模式 | 通用 Multi-Agent 对话运行时 |
| MetaGPT | 开发者定义 SOP、角色和交付物 | 结构化软件工程流水线 |
| DyLAN | 算法按任务选择 Agent | 动态团队与动态通信结构 |
| GPTSwarm | 优化器调整图 | Agent 与消息拓扑可优化 |
| AFlow | 搜索器生成工作流 | 自动搜索节点、分支、循环与验证 |
| MaAS | Supernet 按 Query 选择子图 | Query 级架构搜索 |
| Evolving Orchestration | 演化算法修改编排程序 | 端到端演化任务分解和协调逻辑 |
| Magentic-One | Orchestrator 运行时规划 | Ledger 驱动的通用 Manager-Worker |
| MAST | 不生成架构 | 失败分类、诊断和评测基础 |
| Scaling Agent Systems | 预测模型选择架构 | 判断是否使用 MAS 以及选择何种拓扑 |

推荐阅读顺序：

1. DyLAN：理解从固定团队到动态团队。
2. GPTSwarm：理解如何把协作表示成可优化图。
3. AFlow：理解完整 Agent 工作流搜索。
4. MaAS：理解 Query 级架构搜索。
5. Evolving Orchestration：理解编排程序的自动演化。
6. MAST：理解这些系统为什么失败。
7. Scaling Agent Systems：判断什么时候根本不应该使用 Multi-Agent。

整条演进路线可以压缩为：

```text
AutoGen：手工定义对话和 Agent
MetaGPT：手工定义 SOP 和角色
DyLAN：动态选择 Agent
GPTSwarm：优化通信图
AFlow：搜索工作流
MaAS：按 Query 搜索架构
Evolving Orchestration：演化编排程序
MAST / Scaling：诊断失败并决定是否使用 Multi-Agent
```

## 9. Agent 工作流优化：MIPRO 与 GEPA

MIPRO 和 GEPA 都不局限于 Multi-Agent。它们优化的是由多个 LLM 调用、工具、检索器或 Agent 组成的 Compound AI System，并且都保持底层模型权重不变。二者的关键差异是：MIPRO 把 Prompt 优化视为结构化黑盒搜索，GEPA 则把执行轨迹转化为可以反思和继承的语言经验。

### 9.1 MIPRO：联合搜索指令与 Few-shot 示例

[Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs](../papers/04-multi-agent-optimization/2406.11695-mipro.pdf) 研究多阶段 LM 程序只有端到端评分、没有模块级标签和梯度时，如何优化每个模块的 Prompt。

论文将问题分成两个部分：

1. **Proposal**：生成一个规模较小但质量较高的候选集合。
2. **Credit assignment**：判断哪些模块的指令与示例组合带来了最终分数。

#### 9.1.1 Bootstrapped Demonstrations

MIPRO 先运行训练样本，把成功执行轨迹中的中间输入、输出和推理过程收集为各模块的候选 Few-shot 示例。这些示例不只传递输出格式，还会编码成功的推理行为和模块协作方式。

#### 9.1.2 Grounded Instruction Proposal

Proposal LM 在生成候选指令时可以看到：

- 数据集摘要；
- 程序及当前模块的上下文；
- 候选 Demonstrations；
- 历史指令及其分数；
- Prompt 编写建议。

这种 Grounding 让候选指令与实际任务和程序结构绑定，而不是进行脱离上下文的通用改写。

#### 9.1.3 贝叶斯信用分配

MIPRO 将每个模块的指令候选和 Demonstration 集视为离散超参数，使用 TPE 类贝叶斯代理模型搜索完整程序配置：

```text
为每个模块生成候选指令和示例
        ↓
采样一个完整程序配置
        ↓
在 minibatch 上执行并获得端到端分数
        ↓
更新贝叶斯代理模型
        ↓
优先评估更有潜力的组合
        ↓
在完整训练集上验证领先配置
```

这让 MIPRO 可以在没有模块级监督的情况下联合优化多个模块，也不要求访问模型梯度或 token log probability。

#### 9.1.4 MIPRO++

MIPRO++ 进一步把“如何生成候选指令”也变成优化对象，例如是否向 Proposal LM 提供数据集摘要、Demonstrations、历史结果和哪类 Prompt tip。它从优化 Prompt 扩展为优化 Prompt 的生成策略。

#### 9.1.5 实验结论

- Bootstrapped Demonstrations 单独优化时，通常比只优化指令更有效。
- Few-shot 示例的作用不只是展示格式，还会传递成功的推理行为。
- 当任务包含少量示例无法完整表达的条件规则时，指令优化更重要。
- 联合优化指令和 Demonstrations 的 MIPRO，在七个实验设置中的五个表现最好。
- Grounding 整体有帮助，但最有效的上下文取决于具体任务。
- 相比基线，部分设置的准确率提升最高约 13 个点。

#### 9.1.6 局限

- 搜索上限受预生成候选池质量约束，没有好的候选就搜索不到好的配置。
- 贝叶斯代理模型可以学习哪种组合有效，但不会真正理解一次轨迹为什么失败。
- 论文使用固定优化预算，没有系统比较极低和极高预算下的搜索行为。
- Proposal LM、Task LM 基本固定，跨模型稳定性仍需验证。
- 面对复杂隐含规则，仍较依赖人工编写的 Seed Prompt。

### 9.2 GEPA：从执行轨迹中反思并演化 Prompt

[GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning](../papers/04-multi-agent-optimization/2507.19457-gepa.pdf) 的核心主张是：一次 Agent rollout 不应只被压缩成标量奖励。执行轨迹、工具结果、编译错误和 Evaluator 的文字解释包含更丰富的诊断信号，可以直接用来改进 Prompt。

```text
完整执行轨迹
+ 模块输入输出
+ 工具调用和环境反馈
+ 数值分数与文字评价
        ↓
Reflection LM 诊断成功或失败原因
        ↓
定向改写某个模块的 Prompt
        ↓
执行验证并保留有效候选
```

#### 9.2.1 Reflective Prompt Mutation

GEPA 在 minibatch 上运行候选系统，收集当前 Prompt、输入输出、推理、工具调用、分数以及文字反馈。Reflection LM 根据这些信息执行隐式模块级信用分配，判断哪个模块应承担责任，并只改写目标模块的 Prompt。

适合转化为语言反馈的信号包括：

- 编译器和单元测试错误；
- 未满足的格式或业务规则；
- 多跳检索中失败的具体步骤；
- 工具调用参数和返回错误；
- 性能分析结果；
- 人类评分及其解释。

#### 9.2.2 Genetic Prompt Evolution

新候选从已有候选演化而来，会继承祖先 Prompt 中已经积累的策略和经验。GEPA 还提供可选的 System-aware Merge，把不同候选中表现较好的模块组合成新系统。

这与每轮独立生成 Prompt 不同：优化过程中形成了可以继承的 Prompt 谱系。

#### 9.2.3 Instance-wise Pareto Selection

GEPA 不只选择总体平均分最高的候选，而是为每个训练实例保留表现最好的候选，并从实例级 Pareto 前沿中采样：

```text
候选 A：擅长实例 1、3
候选 B：擅长实例 2、5
候选 C：总体平均分最高
        ↓
同时保留不同的有效策略
        ↓
继续反思、变异或合并
```

这种设计避免一个局部优势策略因为总体平均分不高而被过早淘汰，有利于保持探索多样性并减少局部最优。

#### 9.2.4 实验结论

论文在 HotpotQA、IFBench、HoVer、PUPA、AIME-2025 和 LiveBench-Math 等任务上报告：

- 相比使用 24,000 次 rollout 的 GRPO，GEPA 最高取得约 20% 的性能优势，并最多减少约 35 倍 rollout。
- 部分设置达到同等验证性能时，样本效率最高约为 GRPO 的 78 倍。
- GPT-4.1 Mini 上，GEPA+Merge 的 Aggregate Improvement 为 `+13.33`，MIPROv2 为 `+5.64`。
- GEPA 产生的优化 Prompt 最多比 MIPROv2 短约 9.2 倍。
- 用 Qwen3 8B 优化的 Prompt 迁移到 GPT-4.1 Mini 后仍有明显收益，体现一定的跨模型泛化。
- 方法还被扩展到 CUDA/NPU Kernel 优化和对抗 Prompt 搜索。

“Outperform Reinforcement Learning”是论文在特定任务、模型和 rollout 预算下的实验结论，不能外推为 GEPA 在所有训练问题上都可以取代 RL。

#### 9.2.5 局限

- 高度依赖 Evaluator 能否产生具体、有信息量的文字反馈。
- Reflection LM 必须能够正确理解轨迹并完成模块级归因，错误反思会产生无效修改。
- 学习信号所需 rollout 较少，但候选验证和 Pareto 维护仍有计算成本。
- 如果环境只有模糊的最终分数，没有中间轨迹和错误解释，GEPA 的相对优势会下降。
- 多模块系统会扩大候选空间，并增加全系统评测成本。

### 9.3 MIPRO 与 GEPA 对照

| 维度 | MIPRO | GEPA |
|---|---|---|
| 核心定位 | 结构化黑盒搜索 | 基于轨迹反思的进化搜索 |
| 优化对象 | 指令与 Few-shot Demonstrations | 一个或多个模块的 Prompt |
| 学习信号 | 端到端数值分数 | 分数、完整轨迹和文字反馈 |
| 信用分配 | 贝叶斯代理模型估计配置价值 | Reflection LM 诊断模块责任 |
| 搜索方式 | TPE / 贝叶斯优化 | 反思变异、Merge、Pareto 选择 |
| 候选产生 | 先生成候选池，再搜索组合 | 根据新轨迹持续产生候选 |
| Few-shot 优化 | 核心能力 | 不是主要创新点 |
| 优势 | 稳定搜索离散的模块配置 | 从失败原因中学习，样本效率高 |
| 主要风险 | 受候选池质量限制 | 受反馈和 Reflection LM 质量限制 |

二者的工作流差异可以压缩为：

```text
MIPRO
候选指令/示例 → 组合 → 执行评分 → 贝叶斯搜索更优组合

GEPA
执行系统 → 阅读轨迹和反馈 → 解释失败 → 定向改写 → 保留多样化赢家
```

最简洁的理解是：

> MIPRO 把 Prompt 优化主要看作结构化超参数搜索；GEPA 把它变成基于自然语言经验的学习过程。

### 9.4 工程选型与组合方案

优先选择 MIPRO 的条件：

- 主要优化指令、Few-shot 示例及其模块组合；
- 系统只有稳定的端到端指标；
- 单次执行成本可控；
- 可以预先构造高质量候选池。

优先选择 GEPA 的条件：

- 系统能保留完整执行轨迹；
- 工具、测试器或规则引擎能返回明确错误；
- 需要优化多个 Agent 或工具模块的责任边界；
- rollout 预算有限，但有较强 Reflection LM。

生产系统可以组合两者：

```text
GEPA：根据失败轨迹发现新策略并生成候选 Prompt
  ↓
MIPRO：联合搜索候选指令、Few-shot 示例和模块配置
  ↓
独立验证集：按效果、成本、延迟和稳定性选择最终系统
```

无论选择哪一种，都应保留强 Single-Agent 基线，并同时测量准确率、Token、调用次数、延迟、错误放大和跨分布稳定性。Prompt 优化不能替代工作流中的确定性校验、权限边界与失败恢复机制。

如果问题还没有确定应当优化 Prompt、模型权重还是单次推理计算，先使用 Week 2 的[“改 Prompt / 改权重 / 加推理预算”选择矩阵](w2-llms-for-builders.md#改-prompt--改权重--加推理预算选择矩阵)，再进入 MIPRO、GEPA 或 RLVR 等具体方法。

## 10. CS2680 两讲对照：Multi-Agent 系统设计与使用落地

材料：[`5_agent_design_2.pdf`](../../../CS2680/slides/5_agent_design_2.pdf) · [`3_agent_use_2.pdf`](../../../CS2680/slides/3_agent_use_2.pdf)

两份课件讨论同一个 Multi-Agent 主题，但处在不同抽象层：

> `5_agent_design_2` 设计 Multi-Agent 系统的结构、任务边界与通信协议；`3_agent_use_2` 把 Agent 能力落实到开发者的日常工作流、上下文管理和产品工具中。

### 10.1 `5_agent_design_2`：系统结构与协议层

这一讲从系统架构师视角回答“多个 Agent 应该怎样组成一个可靠系统”。其分析框架包含三张图：

- **Control graph**：由单一 Supervisor、层级 Supervisor、无中心网络还是动态拓扑负责协调。
- **Task graph**：任务由 Planner 预先拆分、通过竞价分配，还是根据运行时发现动态产生。
- **Communication graph**：Agent 通过点对点消息、广播、发布订阅还是共享工作区交换信息。

课件比较 Supervisor-Worker、Hierarchical、Pipeline/DAG、Blackboard、Committee、Market、Swarm 和 Dynamic Topology 八种架构，并用下面的成本模型约束任务粒度：

```text
T_multi ≈ T_planning + T_critical_path + T_communication + T_merge
```

只有节省的串行工作超过规划、通信和整合成本时，并行才有实际收益。它还系统讨论任务重叠、范围遗漏、隐藏依赖、输出无法合并、全局上下文丢失和 Straggler 等分解失败。

在协议层，该讲主张“自然语言承载内容，结构化字段承载协调”，让 runtime 根据 `DELEGATE`、`REPORT`、`HANDOFF`、`CANCEL`、`ERROR`、`COMPLETE` 等明确语义进行路由、重试和终止，而不是让另一个 LLM 猜测消息意图。A2A 对应 Agent 到 Agent 的长时任务协议，MCP 对应 Agent 到工具或服务的能力接口。

核心结论是：Multi-Agent 本质上继承了分布式系统问题，包括部分失败、消息重复、并发状态、一致性、幂等、重试和可观测性；增加 LLM 后还会出现摘要丢失、上下文污染、过期事实、冲突信念和责任不清。Dense mesh 不应成为默认拓扑。

### 10.2 `3_agent_use_2`：工作流与产品工具层

这一讲从 Agent 使用者和工程师视角回答“怎样把 Agent 能力变成可重复、可并行、可持续的工作方式”。

Superpowers 案例说明，相同模型和工具仅通过不同流程约束，就能从“收到需求后直接写代码”变成：

```text
澄清需求 → 批准设计 → 编写计划 → TDD 实现 → Review 与验证 → 集成分支
```

Skill 表达可复用步骤和检查点，Hook 保证规则在会话开始及 compaction 后重新进入上下文，Plugin 负责安装和分发。Caveman 案例进一步说明上下文优化应同时处理模型输入和输出：Proxy 压缩日志、diff 和工具结果，Skill 控制回答风格，MCP 提供原文恢复与统计。压缩不能只丢弃信息，必须保留可检索的原始内容。

该讲把 Agent 扩展分成三个轴：

- **Parallel agents**：通过独立 worktree 并行处理互不干扰的任务，主要提升吞吐和墙钟时间。
- **Subagents**：把自包含任务放入新上下文，限制工具、权限和模型，只向主 Agent 返回摘要。
- **Long-running agent**：让任务跨越更多步骤持续执行，以可验证目标或周期触发器控制运行。

Agent Team 适合成员确实需要互相讨论、共享任务列表和直接交换信息的工作；Subagent 更适合结果回传型任务，成本更低。`/goal` 以可验证终态停止，`/loop` 按计划重复直到用户停止，两者不能混为一类终止机制。

该讲最后把 Agent 工程概括为不确定性管理：自然语言有语义歧义，检索会漂移，生成具有概率性，工具和环境会失败。因此应预先声明假设、约束和验收条件，把提案与执行分离，显式管理上下文与来源，并用便宜且频繁的验证构造可靠外围系统。

### 10.3 核心区别

| 维度 | `3_agent_use_2` | `5_agent_design_2` |
|---|---|---|
| 核心问题 | 人怎样有效使用一个或多个 Agent | 多个 Agent 怎样构成可靠系统 |
| 主要视角 | 使用者、工程师、工作流设计者 | 架构师、编排器和分布式系统设计者 |
| 抽象层 | 产品工具与操作流程 | 拓扑、任务图、通信协议和运行时 |
| 主要对象 | Skill、Hook、Plugin、Proxy、worktree、Subagent、Team、`/goal`、`/loop` | Supervisor、DAG、Blackboard、Committee、Market、Swarm、A2A、MCP |
| 关键决策 | 任务留在主上下文，还是交给 Subagent、Team 或长期任务 | 选择集中、分层、去中心化或动态拓扑 |
| 上下文策略 | 按需加载、隔离噪声、压缩并保留原文恢复 | 控制跨边界信息损失、共享状态与 provenance |
| 主要成本 | Token、人工协调、分支整合、使用复杂度 | 通信、同步、状态一致性、错误传播和故障定位 |
| 验证重点 | 验收条件、测试、Review、可验证终点 | 局部验证、幂等重试、终止协议、故障隔离和 Trace |
| 最终目标 | 提升个人或团队的 Agent 使用效率 | 使 Multi-Agent 系统可扩展、可控、可审计 |

### 10.4 两讲如何组合使用

两者不是互相替代，而是从架构到落地的上下游关系：

```text
1. 建立强 Single-Agent 基线，判断是否真的需要 Multi-Agent
2. 用任务依赖选择控制图、任务图和通信图
3. 明确每个 Agent 的输入、输出、权限、完成条件和失败边界
4. 用结构化控制字段实现委派、回报、取消、错误和终止
5. 将结构映射到具体产品机制：Skill、Subagent、Team、worktree 或 workflow
6. 用 Hook、状态存储和上下文压缩维持长程约束
7. 用测试、Verifier、Trace 和预算同时验证质量、成本与可靠性
```

例如，一个代码库安全审查可以在设计层采用 Supervisor-Worker：主 Agent 拆分依赖扫描、权限检查和代码审查；在使用层则把三个任务实现为只读 Subagent，分别使用独立上下文并返回结构化 findings。只有需要互相挑战结论时才升级为 Agent Team；如果任务只是固定扫描流水线，则优先使用确定性 DAG，而不是开放式多 Agent 对话。

综合两讲后，工程判断可以压缩为一句话：

> 先用 `5_agent_design_2` 决定是否拆分、怎样连接和怎样控制失败，再用 `3_agent_use_2` 选择 Skill、Subagent、Team、worktree 和长期运行机制把设计落实；不要先看到工具功能，再反向制造一个并不需要的 Multi-Agent 架构。

## 11. Anthropic Multi-Agent Research：从原型到生产

材料：[How we built our multi-agent research system](../../../CS2680/readings/blogs/anthropic-multi-agent-research-system.md)

这篇文章是 Anthropic 在 2025 年发布的工程实践报告，介绍 Claude Research 的系统架构、Prompt 和工具设计、评测方法以及生产可靠性。它不是提出新算法的同行评审论文，主要贡献是给出一套经过实际产品验证的开放式研究 Agent 方法。

### 11.1 系统架构

系统采用 Orchestrator-Worker 架构：

```text
用户问题
  ↓
LeadResearcher
  ├── 判断复杂度、规划研究路径
  ├── 把计划写入外部 Memory
  ├── 划分互补的研究方向
  └── 并行创建 Subagents
          ├── 独立搜索
          ├── 评估来源和工具结果
          ├── 根据发现调整下一次搜索
          └── 返回压缩后的证据与结论
  ↓
LeadResearcher 汇总并检查信息缺口
  ├── 证据不足：补充 Subagent 或调整策略
  └── 证据充分：生成研究报告
  ↓
CitationAgent 定位具体来源和引用位置
  ↓
带引用的最终答案
```

LeadResearcher 同时承担 Planner、资源调度器、聚合器和停止判断器的角色。Subagent 则是独立的信息过滤器，用各自的上下文窗口追踪不同方向，并把大规模原始信息压缩成 Lead Agent 可以处理的证据。

计划保存到外部 Memory 是必要的：长程研究可能超过上下文限制并触发压缩，如果计划只存在于对话历史中，后续步骤就可能失去目标和覆盖范围。

### 11.2 相对静态 RAG 的区别

传统 RAG 通常执行一次相似性检索，再根据返回片段生成答案：

```text
Query → Retrieve chunks → Generate
```

Research 系统则执行动态、多步、路径依赖的检索：

```text
初始搜索
  → 识别新实体和线索
  → 修改查询与研究方向
  → 并行追踪不同线索
  → 评价来源质量
  → 补齐证据缺口
  → 综合并校验引用
```

它适合无法预先写出完整搜索路径的问题。关键收益不是简单检索更多文档，而是让搜索策略随着中间证据变化。

### 11.3 Multi-Agent 为什么有效，以及实际成本

文章把研究任务视为信息压缩：多个 Subagent 分别探索大语料的一部分，独立完成筛选和压缩，Lead Agent 只接收高价值信息。这种结构提供更多上下文窗口、并行检索能力、搜索路径隔离以及更高的总 Test-time Compute。

Anthropic 报告的内部结果包括：

| 结果 | 报告数值 | 含义 |
|---|---:|---|
| `Opus 4 Lead + Sonnet 4 Subagents` 相对单个 Opus 4 | `+90.2%` | 广度优先、可独立拆分的内部 Research eval 获益明显 |
| Token 对 BrowseComp 性能方差的解释比例 | `80%` | 很多收益来自更多推理和搜索预算 |
| Token、工具调用数和模型选择合计解释比例 | `95%` | 架构效果与计算量和工具使用紧密相关 |
| 普通 Agent 相对聊天的 Token 消耗 | 约 `4×` | Agent loop 本身已显著增大成本 |
| Multi-Agent 相对聊天的 Token 消耗 | 约 `15×` | 只有高价值任务才可能经济可行 |

这些结果也构成一个重要反方结论：Multi-Agent 的提升不能全部解释为“协作智能”，相当一部分来自并行扩大 Token 和工具调用预算。正确评测应与 Equal-compute Single-Agent、Best-of-N 或更强模型进行对照。

适合该架构的任务：

- 多个研究方向可以独立推进；
- 搜索路径需要根据新证据动态调整；
- 总信息量超过单一上下文；
- 需要访问多个复杂工具或数据源；
- 任务价值足以覆盖高 Token 和调用成本。

不适合的任务：

- 简单事实查询；
- 严格顺序或共享状态很强的流程；
- 每个 Agent 都需要完整共享上下文；
- 子任务之间存在大量实时依赖；
- 强 Single-Agent 已经能够低成本可靠完成。

### 11.4 委派与搜索 Prompt

文章总结的关键 Prompt 原则不是给 Agent 更多角色描述，而是建立明确的协作契约。

每个 Subagent 的任务至少要包含：

- 清晰目标；
- 范围和排除项；
- 应使用的工具与来源；
- 预期输出格式；
- 完成标准。

模糊的“研究半导体短缺”会导致时间范围错位、重复搜索和覆盖缺口。Lead Agent 还需要根据问题复杂度分配资源。Anthropic 使用的经验规则是：简单事实查询使用 1 个 Agent 和 3–10 次工具调用；直接比较使用 2–4 个 Subagent、每个 10–15 次调用；复杂研究可以使用 10 个以上职责明确的 Subagent。这里的数字是其系统中的启发式，不是跨模型、跨任务的通用最优配置。

搜索策略采用“先宽后窄”：先用短而宽的查询了解信息版图，再识别实体、权威来源和证据缺口，最后深入验证具体结论。这比一开始构造过长、过窄的查询更不容易漏掉未知方向。

### 11.5 工具设计与双层并行

文章将工具接口视为 Agent 的用户界面。工具应具有明确且互不重叠的用途，描述应告诉 Agent 何时使用、返回什么以及限制是什么。例如只存在于 Slack 的内部信息不能通过公共 Web Search 获得。

Anthropic 还使用 Tool-testing Agent 反复调用有问题的 MCP 工具，根据失败轨迹改写工具描述；文章报告这使后续 Agent 的任务完成时间降低约 `40%`。

系统使用两层并行：

1. Lead Agent 同时启动约 3–5 个 Subagent；
2. 每个 Subagent 同时调用 3 个以上搜索工具。

文章报告，复杂查询的研究时间最多减少约 `90%`。但这一收益依赖子任务可分离且边界不重叠；否则并行只会产生重复搜索、上下文压力和额外成本。

### 11.6 评测体系

Multi-Agent Research 可能沿不同有效路径得到正确答案，因此评测不应要求唯一轨迹。Anthropic 使用的 Judge rubric 包括：

- 事实准确性；
- 引用与结论是否匹配；
- 问题覆盖完整性；
- 来源质量；
- 工具使用效率。

团队先从约 20 个代表性问题开始快速迭代，再逐步扩大评测。对于开放式研究输出，一个统一的 LLM Judge 输出 `0.0–1.0` 分数和 Pass/Fail，在其测试中比多个分散 Judge 更稳定、更接近人工判断。

自动评测仍不能替代人工测试。人工发现早期系统偏向 SEO 内容农场，而忽视学术论文和原始来源，随后通过来源质量启发式修正。对于会修改环境状态的 Agent，应重点验证最终状态，并在关键状态变化处建立 checkpoint，而不是要求每次都走相同路径。

### 11.7 生产可靠性

#### 可恢复执行

长程研究不能在一个工具失败后从头开始。系统组合使用持久状态、周期 checkpoint、确定性重试，并将工具错误返回给模型，让 Agent 可以从最近有效状态继续或调整策略。

#### 完整 Trace

需要记录 Lead Agent 的计划及修改、Subagent 生命周期、搜索查询、工具选择、错误、聚合关系、Token、延迟和终止原因。只看最终答案无法判断失败来自错误查询、低质量来源还是工具异常。

#### Rainbow Deployment

Agent 是由 Prompt、工具、状态和运行逻辑组成的长时系统。部署新版本时，旧版本 Agent 可能仍在运行，因此 Anthropic 让新旧版本并行，逐步迁移流量，避免中途改变正在执行的 Agent。

#### 外部 Artifact 降低传话失真

大结果不必全部经过 Lead Agent 的对话历史：

```text
Subagent → 写入 report.json / notes.md / artifact
         → 向 Lead Agent 返回路径、摘要和证据索引
         → Lead Agent 按需读取原始工件
```

这能够减少复制 Token，并避免 Subagent 输出经过多层摘要后丢失细节，特别适合代码、报告、结构化数据和可视化。

### 11.8 当前限制与可迁移结论

Anthropic 当时采用同步批次：Lead Agent 启动一组 Subagent 后等待全部完成。它简化了协调，但会被最慢的 Subagent 阻塞，Lead 无法在执行中调整 Worker，Subagent 之间也不能直接协作。异步系统可以进一步增加并行性，同时也引入状态一致性、错误传播、结果排序和终止检测等分布式系统问题。

这篇工程报告最值得迁移的结论是：

> Multi-Agent Research 的价值来自可并行的问题结构、独立上下文和足够的计算预算；生产可靠性来自明确的委派契约、外部记忆、持久工件、检查点、Trace、引用验证和确定性保护，而不是依赖 Agent 自己维持秩序。

文中的 `90.2%`、`40%` 和 `90%` 等数字均来自 Anthropic 的内部系统或评测。它们说明这些机制在其实现中的工程效果，但不能直接外推到其他模型、任务集和成本结构。
