# L8/L9 讲义对应论文分析

## L8：Multi-Agent Systems

> 讲义来源：[lecture08.pdf](../../slides/lecture08.pdf)，共 92 页。主线是：**多 Agent 的收益必须超过通信、协调、验证和集成成本**。以下把讲义中的架构、基础设施、失败模式和论文放在同一条工程判断链上；论文中的实验数字仍以各自版本为准。

### 讲义主线：先判断是否需要多 Agent

多 Agent 的合理动机包括：子任务可以并行推进；上下文或工具权限需要隔离；角色专门化能解决已测量的瓶颈；或者需要独立探索、交叉检查和不同模型能力。以下情况优先保留强 Single-Agent baseline：步骤高度依赖、状态大量重叠、任务是严格顺序流程，或一个 Agent 已经满足质量、成本和延迟目标。

因此，多 Agent 不是“多写几个角色 Prompt”。它至少同时包含四个设计变量：控制拓扑、通信协议、共享状态和验证位置。讲义第 10–14 页给出的工程原则是：先建立强单 Agent 基线，再为明确目的增加 Agent，并测量净收益。

### 四种编排拓扑

| 拓扑 | 控制方式 | 主要优势 | 主要风险 |
|---|---|---|---|
| Independent | 各 Agent 独立运行，最后聚合 | 并行和 ensemble 成本较低 | 没有中间协作，错误可能重复 |
| Centralized / Orchestrator | 中央 Agent 分派、监控和整合 | 控制清晰，便于统一验证 | 编排器瓶颈和消息开销 |
| Decentralized / Swarm | Agent 之间直接通信或生成子 Agent | 适合大规模探索和发现 | 通信复杂、状态分裂、终止困难 |
| Hybrid | 中央编排加有限 peer communication | 兼顾全局控制和局部协作 | 规则、权限和状态管理最复杂 |

讲义同时区分 **communication** 和 **coordination**：前者回答“谁通过什么格式和通道交换什么信息”，后者回答“谁拥有任务、依赖关系如何满足、冲突如何解决、何时停止”。增加消息通道本身不能解决任务归属和错误传播。

### 通信与协调基础设施

- **Conversation programming**：AutoGen 通过顺序、嵌套、group chat、hierarchical chat 和动态 speaker selection 组织消息流。
- **Handoff 与 agent-as-tool**：handoff 转移控制权；agent-as-tool 保留调用方控制权，只请求一个受限结果或 artifact。
- **Message board 与 A2A**：message board 让 Agent 通过共享空间协作；A2A 则进一步标准化 agent discovery、agent card、任务状态、消息和 artifact 返回。
- **Task ledger**：记录目标、计划、依赖、当前进度、未解决问题和阻塞原因，并据此决定下一步或恢复执行。
- **Shared memory**：保存全系统可检索的经验和轨迹，而不是简单共享完整聊天记录。
- **Worktree isolation**：每个 Agent 使用独立 checkout／branch，完成后受控合并和测试，减少互相覆盖。
- **Coordination patterns**：role division、resource division 和 negotiation 分别处理任务归属、共享资源冲突和计划收敛。

### 失败模式与系统级评测

讲义结合 MAST 和 CooperBench 把失败归纳为三层：

1. **System design**：违反任务规格、重复步骤、丢失历史、不知道何时结束。
2. **Inter-agent misalignment**：不澄清、任务偏航、忽略他人输入、推理与行动不一致。
3. **Task verification**：过早终止、没有验证、验证过浅或验证错误。

还需要单独观察协调成本、信息丢失、冲突修改、共同偏见、缺乏真正多样性和不兼容目标。评测不能只报告单个 worker 的局部得分，应同时记录最终任务成功率、token／时间成本、协调失败率、重试次数、合并冲突、验证覆盖和最终 artifact 的正确性。

### 重点论文阅读顺序

| 优先级 | 论文 | 阅读重点 |
|---|---|---|
| P0 | [AutoGen](../papers/04-multi-agent-optimization/2308.08155-autogen.pdf) | Conversation programming、group chat、层级／嵌套通信和动态发言者选择；理解通信如何成为编排机制。 |
| P0 | [Towards a Science of Scaling Agent Systems](../papers/04-multi-agent-optimization/2512.08296-scaling-agent-systems.pdf) | 用受控实验比较 Single-Agent、Independent、Centralized、Decentralized、Hybrid；核心是任务结构、模型能力和协调成本的匹配。当前本地 PDF 是 v3，应以该版本为准。 |
| P0 | [Why Do Multi-Agent LLM Systems Fail?](../papers/04-multi-agent-optimization/2503.13657-why-multi-agent-fail.pdf) | MAST taxonomy 和 MAST-Data；把失败从“模型不够强”转化为系统设计、Agent 间失配和验证问题。 |
| P1 | [DyLAN](../papers/04-multi-agent-optimization/2310.02170-dynamic-agent-network.pdf) | 根据历史贡献选择 Agent、运行时缩小团队和提前停止；不能把论文中的一致性停止规则直接当成正确性保证。 |
| P1 | [Magentic-One](../papers/04-multi-agent-optimization/2411.04468-magentic-one.pdf) | Orchestrator、task ledger、progress ledger 和专职 worker 的实际系统设计。 |
| P1 | [G-Memory](../papers/04-multi-agent-optimization/2506.07398-g-memory.pdf) | Insight Graph、Query Graph、Interaction Graph，说明多 Agent memory 应该可检索、可维护、可回写。 |
| P1 | [CooperBench](../papers/04-multi-agent-optimization/2601.13295-cooperbench.pdf) | 协作 coding 的评测，以及 role division、resource division、negotiation 和 coordination tax。 |

### 未来趋势

以下方向来自讲义末尾、Scaling 论文的限制和当前系统实践，属于研究趋势，不是已经验证的部署结论：

1. **任务条件化的架构选择**：根据可分解性、工具数量、共享状态和验证需求，动态选择 Single-Agent、集中式或局部 swarm。
2. **稀疏通信与动态团队**：通过 task-conditioned routing、局部通信、early exit 和动态缩队控制 token、延迟和错误传播。
3. **专门化 coordinator**：用小型或蒸馏后的 coordinator 负责分派、状态检查和终止，把昂贵模型留给真正需要推理的 worker。
4. **协议化协作**：A2A、agent card、typed message、结构化 artifact 和能力声明逐步替代无约束的自由文本群聊。
5. **验证成为中心组件**：从“让 Agent 互相聊天”转向中间状态检查、工具结果验证、回归测试、证据链和 trace 级诊断。
6. **异构团队与认知多样性**：组合不同模型、领域微调、工具权限和推理策略，研究差异何时带来鲁棒性，何时只带来协调噪声。
7. **结构化共享记忆**：task ledger、经验图、失败轨迹和可复用 artifact 成为长期协作的基础设施。
8. **长时程、多模态和真实环境评测**：从文本 benchmark 扩展到 embodied agents、机器人、多用户协作、医疗分诊和长期反馈闭环。

### 对当前项目的落地边界

对当前 DyLAN 标注设计，L8 的直接启发是：保留固定质量门禁、独立测试集、成本记录和 `pending_human` 兜底；动态选择 Agent 只能发生在白名单合法路径内。路由器不能修改标签规范、跳过高风险复核，或把多数票／一致性直接当成真值。

对 HW2 最小评测，应以 Single-Agent baseline 为起点；如果比较多 Agent，必须把协调开销、通信轨迹、验证结果、失败归因和最终 artifact 一并保存。当前只借鉴评测契约和错误分类，不启动完整 swarm 平台或自动架构搜索。

### Magentic-One

[Fourney et al., Magentic-One](../papers/04-multi-agent-optimization/2411.04468-magentic-one.pdf) 把多 agent 系统组织成一个 Orchestrator 加多个专职 agent：Orchestrator 维护 task ledger，负责规划、分派、检查进度和动态修订；WebSurfer、Coder、ComputerTerminal 等 worker 通过各自工具完成局部任务。它对应讲义里的 orchestrator architecture，也说明多 agent 的价值来自角色专门化和状态管理，而不是简单增加 agent 数量。

### G-Memory

[G-Memory](../papers/04-multi-agent-optimization/2506.07398-g-memory.pdf) 将多 agent 经验拆成三种图：Insight Graph（可泛化经验）、Query Graph（任务及其关系）和 Interaction Graph（具体交互轨迹）。查询时先取相关经验，再在任务结束后写回和反思。它把“共享记忆”从共享聊天记录提升为可检索、可归纳、可维护的结构，适合和 L7 的记忆架构及 L8 的 coordination infrastructure 对读。

### CooperBench 与协调的代价

[CooperBench](../papers/04-multi-agent-optimization/2601.13295-cooperbench.pdf) 是讲义中用于讨论协作 coding 的 benchmark，覆盖 600 个任务、12 个库和 4 种语言。讲义强调的结果是：在部分协作任务上，单 agent 同时完成两个子任务优于协调两个 agent。原因包括通信开销、状态同步、冲突合并和错误传播；因此 multi-agent 需要通过 role division、resource division、negotiation、worktree isolation 等机制降低 coordination tax。

### L8 的工程结论

多 agent 的设计问题可以写成三个选择：谁负责规划、哪些状态必须共享、哪些执行必须隔离。评测时应同时测任务成功率、token/时间成本、协调失败率和合并后的最终正确性；只看单个 worker 的局部表现会掩盖系统级失败。

## L9：Optimization

L9 的主线不是某个单一优化器，而是按成本和可变性选择优化层级：先优化上下文和 few-shot 示例，再考虑权重训练，最后才使用昂贵的 RL 或 agent 自改进。讲义中的关键论文包括：OPRO（[2309.03409](https://arxiv.org/abs/2309.03409)）让 LLM 根据历史指令和评分提出新指令；TextGrad（[2406.07496](https://arxiv.org/abs/2406.07496)）用自然语言反馈沿计算图反向改进 prompt；MIPROv2 和 GEPA 已在课程目录中，本讲将它们放在“生成候选—执行评测—保留改进”的统一框架下。

权重优化部分用 FireAct（[2310.05915](https://arxiv.org/abs/2310.05915)）说明：用强教师的 agent rollout 做 SFT，可以把工具调用和推理模式蒸馏进较小模型；RL 则要求任务结果可验证，并承担更高的显存、采样和训练成本。讲义还用 GRPO（[2402.03300](https://arxiv.org/abs/2402.03300)）和 DeepSeek-R1 的训练分析（[2501.12948](https://arxiv.org/abs/2501.12948)）说明 group-relative reward、KL 约束和 sequence-level reward 的工程权衡。

最后的 self-improvement 部分用 Darwin Gödel Machine（[2505.22954](https://arxiv.org/abs/2505.22954)）和 Meta-Harness（[2603.28052](https://arxiv.org/abs/2603.28052)）把优化对象从 prompt/weights 扩大到整个 harness。关键风险是自改写会累积复杂度，因此必须保留父版本、回到历史高分节点探索，并用独立 benchmark 验证每次修改。

