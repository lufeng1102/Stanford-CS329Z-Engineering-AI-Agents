# Week 4：Agent Memory Architectures

> 课件：[lecture07.pdf](../../slides/lecture07.pdf)
> 主题：Agent Memory Architectures
> 讲者：Diyi Yang、Michael Ryan、John Yang
> 页数：103
> 采集：2026-10-17

## 1. 这讲解决什么问题

长运行、跨会话的 Agent 如果没有记忆，会出现三类问题：

- **Loss of procedure**：每次都要重新教它如何完成任务；
- **Loss of knowledge**：事实、规则和用户偏好无法跨会话保留；
- **Loss of progress**：长对话中丢失已经完成的工作、早期目标和用户指令。

记忆的收益对应为个性化、从经验学习和跨会话 statefulness。课件的主线不是“给模型接一个向量数据库”，而是比较不同的记忆类型、存储介质、触发机制、架构模式和评测方法。

## 2. Agent Memory 的四种类型

课件采用 CoALA（Sumers et al., 2024）的分类：

| 类型 | 保存什么 | 在 Agent 中的典型形式 |
|---|---|---|
| **Working memory** | 当前正在观察、推理和执行的状态 | context window、目标、用户输入、observation、当前 reasoning |
| **Episodic memory** | 过去发生过的行为序列和交互轨迹 | 原始对话、工具调用日志、完整 trajectory |
| **Semantic memory** | 关于世界、用户和任务的事实 | 用户偏好、项目事实、实体关系、一般知识 |
| **Procedural memory** | 完成任务所需的规则、技能和做法 | skill files、可执行代码、成功 workflow、工具使用规范 |

另一个重要区分是：

- **Parametric memory**：写在模型参数中，通常通过预训练或微调获得；
- **Context memory**：在推理时动态加入上下文，由 context manager 负责检索和组织。

Context memory 可以承载 semantic、procedural 和 episodic 信息，但它本身不会自动变成模型参数。

## 3. 设计记忆系统的三个问题

所有记忆架构都可以先问三个问题：

```text
What：保存 / 取回什么？事实、技能、对话进度还是轨迹？
When：何时写入 / 取回？工具调用、事件触发还是后台 worker？
How：如何存储 / 检索？文件系统、数据库还是知识图谱？
```

### 3.1 文件系统

每个记忆是一个文件，目录天然提供层级结构，Agent 可以使用 `ls`、`grep`、文件读写和 shell 工具管理自己的记忆。

- 优点：透明、可检查、可编辑、适合保存长文本和技能文件；
- 缺点：需要自行设计命名、索引、摘要、权限和并发更新；
- 适用：procedural memory、项目状态、可读写的工作资料。

### 3.2 数据库

可以用向量数据库进行语义检索，用 SQLite 等数据库检索元数据，用 BM25 完成精确关键词查询。

- 优点：检索效率和元数据过滤较好；
- 缺点：相似度不等于事实相关性，写入和更新策略需要单独设计；
- 适用：大规模 episodic / semantic memory 和多租户存储。

### 3.3 知识图谱

把实体、属性和关系显式表示出来，适合回答跨实体、多跳和时间关系问题。课件用 Zep / temporal knowledge graph 作为示例。

- 优点：关系结构明确，支持图遍历和时间推理；
- 缺点：实体对齐、关系抽取、更新和图维护成本较高；
- 适用：组织关系、人物关系、事件演化和可解释的结构化记忆。

## 4. 四种 Agent Memory 架构模式

### 4.1 从经验学习程序性记忆

这类系统不只是保存事实，而是把成功轨迹归纳成可以复用的技能或 workflow。

#### Voyager

Voyager 在 Minecraft 中使用：

- 自动 curriculum 探索环境；
- 可持续增长的 skill library；
- 将技能保存为可执行代码；
- 根据环境反馈、执行错误和自验证反复改进代码。

技能具有时间扩展性、可解释性和可组合性，可以缓解 catastrophic forgetting。

#### Agent Workflow Memory（AWM）

AWM 从过去的 web navigation 轨迹中诱导可复用 workflow，再选择性地把相关 workflow 提供给后续任务。它可以：

- 离线从训练示例中学习 workflow；
- 在线从测试任务中即时诱导 workflow；
- 在 Mind2Web 和 WebArena 中降低成功任务所需步骤。

#### 局限

固定 skill 或 workflow 在动态环境中可能失效。环境、工具接口和任务规则变化时，历史程序性记忆需要版本化、验证、失效检测和重新学习。

### 4.2 分层记忆

#### MemGPT

MemGPT 的核心思想是让 LLM 通过工具管理自己的记忆：

```text
System instructions：只读的控制规则
Working context：上下文内可写的核心事实 / persona
FIFO queue：近期消息，满后逐出
Recall storage：可分页检索的历史对话
Archival storage：可读写的长期文本 / 向量知识库
```

系统把 context window 类比为 RAM，把外部存储类比为磁盘。模型通过函数调用决定何时写入 working / archival，以及何时检索 recall / archival；queue manager 负责自动记账、memory pressure 告警和强制逐出。

关键边界：MemGPT 的原始历史被保存到 recall，可以在以后分页读回；这与没有回读路径的单纯 compaction 不同。

#### MemoryOS

MemoryOS 将对话记忆组织为短期、中期、长期和 persona memory 等层级，重点是让不同时间尺度的记忆拥有不同的更新和检索策略。

### 4.3 反思式记忆巩固

这类系统先从原始经历中生成高层总结，再把总结作为之后的记忆使用。

- **Reflexion**：把语言反馈写成 verbal reinforcement，让 Agent 根据失败和反馈调整后续行为；
- **Generative Agents**：从 observation 生成 reflection，再用于规划、对话和社会行为；
- 核心价值：从“发生了什么”上升到“这说明什么”，形成关于用户、任务、关系和策略的抽象认识。

反思不是无损压缩。错误的总结可能被当作事实再次检索，因此需要来源、置信度、时间和可撤销更新机制。

### 4.4 记忆维护

长期记忆不能只追加，还要在后台进行整理、冲突解决、更新和删除。

#### Sleep-Time Compute

把记忆整理从主交互链路中移到 Agent 空闲时间：

```text
原始交互 / 轨迹
      ↓
sleep-time agent 异步整理
      ↓
摘要、事实、技能和索引
      ↓
下一次交互直接使用整理结果
```

它可以降低 test-time latency，但需要处理后台更新与前台读取之间的并发和版本问题。

#### A-Mem

A-Mem 的思路是专门构建一个负责记忆管理的 Agent，让它决定如何组织、链接和维护其他 Agent 的记忆。

#### Mem0

Mem0 以生产化长期记忆为目标，从新对话中抽取事实并执行：

```text
ADD / UPDATE / DELETE / NOOP
```

它比原始对话日志更接近一个结构化事实库，也可以使用图结构表示实体和关系。关键风险是抽取、合并和删除判断本身可能出错。

## 5. 记忆评测：四个好 benchmark 的标准

课件提出记忆 benchmark 应满足：

1. **Realistic**：memory haystack 和 query 都要接近真实场景；
2. **Long-context**：真正测试长期、多会话或大规模轨迹，而不是短上下文；
3. **Challenging**：有干扰项、长时间跨度或多跳关系，能区分系统优劣；
4. **Verifiable**：有 ground truth 或可验证约束，能知道系统何时失败。

### 5.1 LoCoMo

LoCoMo 使用长的模拟多会话对话，覆盖单跳、时间、多跳和开放域问题。它证明了两个问题：

- 检索到正确记忆后，模型仍可能无法正确使用；
- 长对话的 memory 评测不能只看 retrieval hit，还要评估最终答案和推理。

### 5.2 PersonaMem

PersonaMem 关注用户偏好随时间变化的个性化记忆，支持接近百万 token 的对话。课件指出它更接近 user-agent 对话，但多选题形式仍不完全等同真实 Agent 使用记忆的方式。

### 5.3 LongMemEval-v2

LongMemEval-v2 把 WebArena Agent 轨迹作为 memory haystack，人工构造只由少数轨迹支持的问题，并加入大量无关轨迹干扰。它把评测对象从“聊天历史”推进到“工具调用和环境操作历史”。课件展示的结果还提示：在某些设置下，简单的 filesystem memory 可能超过检索式 memory，但模型能力差异会混入比较。

### 5.4 MemoryArena

MemoryArena 让 Agent 在多个真实任务环境中逐步完成带约束的子任务，结果可由环境约束验证。它比多选题更接近真实工作流，但失败不一定都能归因于 memory；规划、工具使用和执行能力也会共同影响结果。

## 6. 开放问题

### 6.1 记住什么、忘记什么

创建记忆时通常不知道未来相关性：

- 保留全部信息会增加存储、检索和上下文成本；
- 过早删除可能丢失未来需要的证据或未完成承诺；
- 重要性评分、时间衰减和用户显式控制都不能完全解决未来相关性未知的问题。

### 6.2 信任、隐私和用户控制

记忆会成为攻击面：恶意内容可能污染 procedural memory，诱导 Agent 以后执行危险行为。用户记忆还涉及敏感个人信息，因此需要：

- provenance 和来源追踪；
- 记忆查看、编辑和删除接口；
- 按用户、组织和工具划分的访问权限；
- 对写入记忆的内容做注入检测和安全验证。

### 6.3 正确使用记忆

模型可能过度使用上下文中的信息，造成 over-personalization。更好的检索只能缓解一部分问题，还需要训练模型学会忽略不相关记忆，并允许用户控制个性化程度。

## 7. 与前面记忆笔记的连接

本讲的四种架构可以和 [Letta Agent Memory](w4-letta-agent-memory.md) 的分层上下文观点对应：

| 课件模式 | Letta / 相关系统中的对应 |
|---|---|
| 程序性记忆 | skill files、Voyager skill library、AWM workflow |
| 分层记忆 | MemGPT / Letta 的 working、recall、archival |
| 反思式巩固 | Generative Agents reflection、Reflexion |
| 记忆维护 | Sleep-Time Compute、A-Mem、Mem0 |

四者并非互斥。生产 Agent 往往需要同时具备：文件或数据库保存原始轨迹，反思器生成语义记忆，workflow / skill 库保存程序性记忆，后台维护器负责更新和删除。

## 8. 本地材料与下载脚本

相关材料的批量采集脚本：[_fetch_l7_memory_refs.sh](../../_fetch_l7_memory_refs.sh)。它会：

- 下载课件点名的论文到 `readings/papers/03-building-agents/`；
- 下载 Letta、LangChain、Zep 和 Agent Skills 网页到 `readings/blogs/l7/`；
- 下载或检测官方 HW1 starter 到 `readings/assignments/hw1-harness/`；
- 先写入临时 staging 目录，校验 PDF 头后再移动到上述目标目录；
- 已存在的非空文件不会覆盖。

已有的核心材料：

- [MemGPT](../papers/03-building-agents/2310.08560-memgpt.pdf)
- [Mem0](../papers/03-building-agents/2504.19413-mem0.pdf)
- [Generative Agents](../papers/03-building-agents/2304.03442-generative-agents.pdf)
- [CoALA](../papers/general/2309.02427-cognitive-architectures-for-language-agents.pdf)
- [HW1 Building an Agentic Harness](../assignments/hw1-harness/)

## 补充阅读：记忆使用与过度个性化

[OP-Bench：记忆何时不该被使用](w4-op-bench-memory-over-personalization.md)（2026-10-24 补）分析不相关引用、迎合与重复三类失败。核心是把“需要记忆时能否准确使用”和“不需要时能否克制”一起评测；检索相关不代表当前回答应该使用。详见 [论文](../papers/03-building-agents/2601.13722-memory-use.pdf)。

## 9. 一句话总结

Lecture 7 的核心不是“给 Agent 加一个记忆库”，而是把记忆看成一个完整的运行时设计问题：**选择保存什么、何时写入和检索、如何在不同存储层组织、如何反思巩固、如何维护和评测，并且如何在隐私与安全边界内正确使用。**
