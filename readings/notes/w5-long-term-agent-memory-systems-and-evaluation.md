# Week 5：长期 Agent Memory 系统与评测对照

> 整理日期：2026-10-18  
> 关联课程：[Lecture 7 - Agent Memory Architectures](../../slides/lecture07.pdf)  
> 本笔记覆盖： [MemoryOS](../papers/03-building-agents/2506.06326-memoryos.pdf)、[Reflexion](../papers/03-building-agents/2303.11366-reflexion.pdf)、[A-MEM](../papers/03-building-agents/2502.12110-a-mem.pdf)、[PersonaMem](../papers/03-building-agents/2504.14225-personamem.pdf)、[LongMemEval-V2](../papers/03-building-agents/2605.12493-longmemeval-v2.pdf)、[MemoryArena](../papers/03-building-agents/2602.16313-memoryarena.pdf)。

## 1. 总结先行

这六篇论文并不是在解决同一个问题，而是覆盖了 Agent memory 的六个互补层面：

```text
Reflexion       让 Agent 从失败中形成可执行的语言经验
MemoryOS        管理近期对话、主题历史和长期 persona 的生命周期
A-MEM           让记忆以笔记、链接和演化的知识网络组织
PersonaMem      测试模型是否真正理解动态用户画像和偏好变化
LongMemEval-V2  测试 Web Agent 是否学会环境经验、工作流和陷阱
MemoryArena     测试记忆是否真正改善跨 session 的后续行动
```

最重要的演进关系是：

```text
记住内容
  -> 组织记忆
  -> 更新记忆
  -> 理解用户 / 环境状态
  -> 让后续行动变得更好
```

因此，一个完整的生产 Agent memory 不能只做向量检索，还需要同时处理：

- 记忆写入和抽取；
- 时间、版本和新旧偏好冲突；
- 事实、轨迹、流程和失败经验的不同粒度；
- 跨 session 状态恢复；
- 记忆对行动的实际影响；
- 延迟、成本、权限、隐私和可解释性。

## 2. 六篇论文的定位

| 论文 | 类型 | 主要对象 | 核心问题 | 主要产物 |
|---|---|---|---|---|
| Reflexion | Agent 方法 | 任务失败经验 | 如何不更新权重也能从失败中学习？ | verbal reflection + episodic memory |
| MemoryOS | Memory 架构 | 对话、用户和 Agent persona | 如何管理不同生命周期的长期记忆？ | STM / MTM / LPM 三层架构 |
| A-MEM | Memory 架构 | 交互记忆网络 | 如何让记忆自动建链并演化？ | atomic notes + links + evolution |
| PersonaMem | Benchmark | 用户画像与偏好 | 模型能否跟踪用户状态变化并个性化？ | 动态 persona、多 session 评测集 |
| LongMemEval-V2 | Benchmark + baseline | Web Agent 环境经验 | Agent 是否学会界面、工作流和 gotchas？ | 轨迹 memory context gathering |
| MemoryArena | End-to-end benchmark | 多 session 任务状态 | 记忆是否真正改善后续行动和最终任务？ | Memory-Agent-Environment loop |

## 3. Reflexion：把失败转化为语言经验

论文：[Reflexion: Language Agents with Verbal Reinforcement Learning](../papers/03-building-agents/2303.11366-reflexion.pdf)

### 核心工作

Reflexion 提出一种不更新模型参数的“语言强化学习”方法：

```text
Actor 生成轨迹
  -> Evaluator 判断成功 / 失败
  -> Self-Reflection 生成错误归因和改进建议
  -> 将 reflection 写入 episodic memory
  -> 下一次 trial 读取经验并重新行动
```

它把稀疏的二值或标量反馈转换成可执行的自然语言反馈。例如，环境只返回失败，reflection 可以进一步指出“先找 mug 再找 lamp 的顺序错误，下次应先定位 lamp”。

### 主要贡献

1. **Verbal Reinforcement Learning**：用自然语言经验代替梯度更新，等价于在上下文中进行轻量级 policy improvement。
2. **Actor / Evaluator / Self-Reflection 解耦**：Evaluator 可以是环境规则、启发式、编译器、单元测试或 LLM。
3. **跨 trial 的情节记忆**：短期记忆保存当前 trajectory，长期记忆保存最近的经验反思。
4. **覆盖多类任务**：AlfWorld 决策、HotPotQA 推理、HumanEval / MBPP / Leetcode 代码生成。
5. **提出 LeetcodeHardGym**：包含 40 道高难度题、19 种语言，用于测试代码 Agent 的执行、反馈和修正闭环。

### 主要结果和局限

- AlfWorld 相比 ReAct 基线报告约 22% 的绝对提升；
- HotPotQA 相比普通 CoT / ReAct 有约 20% 的提升；
- HumanEval Python 达到约 91% Pass@1；
- 反思质量高度依赖 Evaluator 和测试质量；
- 只能保留少量近期经验，记忆结构仍是简单滑动窗口；
- 在需要大量新颖探索的 WebShop 任务中容易陷入局部最优。

### 工程启示

Reflexion 最适合保存“如何避免再次失败”的 procedural / episodic memory，而不是长期用户画像。它说明：

> 失败日志只有在被归因、压缩为动作建议，并在下一轮被检索使用时，才真正构成有用记忆。

## 4. MemoryOS：操作系统式的分层记忆

论文：[Memory OS of AI Agent](../papers/03-building-agents/2506.06326-memoryos.pdf)

### 核心架构

MemoryOS 将记忆管理拆为四个模块：

```text
Storage -> Updating -> Retrieval -> Generation
```

并使用三层存储：

| 层 | 保存内容 | 更新策略 |
|---|---|---|
| STM | 当前对话页面和最近上下文 | 固定长度 FIFO |
| MTM | 按主题组织的 dialogue pages | segment + page，按热度保留 |
| LPM | 用户和 Agent 的长期 persona、事实和 traits | 高热度主题迁移，固定容量 FIFO |

### 主要贡献

1. **三层 memory hierarchy**：把“近期上下文”“主题历史”和“稳定 persona”分开管理。
2. **Segmented paging**：先按主题 segment 检索，再检索具体 page，避免在全部原始对话上平铺搜索。
3. **Heat-based update / eviction**：热度由访问次数、交互长度和时间衰减共同决定，热门 segment 可进入长期个人记忆。
4. **Persona module**：同时维护 User Profile、User KB、User Traits、Agent Profile 和 Agent Traits。
5. **统一 retrieval prompt**：将 STM、MTM、LPM 的结果组装为最终响应上下文。

### 实验结论

在 GVD 和 LoCoMo 上，作者报告 MemoryOS 优于 TiM、MemoryBank、MemGPT 和 A-MEM 等对比方法；在 GPT-4o-mini 的 LoCoMo 结果中，作者报告 F1 和 BLEU-1 平均提升约 49.11% 和 46.18%。

消融结果显示：

```text
MTM 的贡献最大 -> LPM 次之 -> dialogue chain 相对较小
```

### 局限

- STM / MTM / LPM 的容量、阈值和 top-k 主要是实验设定；
- segment 摘要和 persona 抽取依赖 LLM，可能产生错误传播；
- 没有充分处理事实冲突、用户删除、权限和 provenance；
- 更像 memory middleware，而不是完整操作系统。

### 工程启示

MemoryOS 适合需要长期对话连续性和用户画像的个人 Agent。它的核心原则是：

> 不同生命周期的记忆必须有不同的存储粒度、迁移规则、淘汰策略和访问路径。

## 5. A-MEM：会自动建链和演化的记忆网络

论文：[A-MEM: Agentic Memory for LLM Agents](../papers/03-building-agents/2502.12110-a-mem.pdf)

### 核心机制

A-MEM 借鉴 Zettelkasten，将每次交互转换为 atomic memory note：

```text
note = content + timestamp + keywords + tags
       + contextual description + embedding + links
```

新 note 加入时：

1. 用 embedding 找到相似历史记忆；
2. 让 LLM 判断潜在关系并生成 links；
3. 让相关旧记忆重新生成上下文描述、关键词和标签；
4. 用 query embedding 检索相关节点，并可沿关联网络获得相邻记忆。

### 主要贡献

- 从固定 schema 的“存储 / 检索”转向动态的“写入 / 建链 / 演化”；
- 允许一个记忆同时属于多个关联集合；
- 通过 memory evolution 形成跨事件、跨会话的高阶模式；
- 在 LoCoMo 和 DialSim 上跨六种基础模型评估；
- 公开 benchmark evaluation 和 production-ready memory 代码。

### 主要结果

以 GPT-4o-mini 为例，A-MEM 在 LoCoMo 的 Multi-hop、Temporal、Single-hop 和 Adversarial 类别分别报告约 27.02、45.85、44.65、50.03 的 F1。DialSim 上 A-MEM F1 为 3.45，高于 LoCoMo 的 2.55 和 MemGPT 的 1.18。

消融显示：

- 去掉 Link Generation 和 Memory Evolution，性能显著下降；
- 只保留 Link Generation 已有明显收益；
- 完整 A-MEM 最好，说明“链接”和“演化”互补。

### 局限

- 所谓动态结构仍建立在固定 note 字段、固定 prompt 和 top-k 流程上；
- 旧记忆被更新可能造成事实漂移、冲突和 provenance 丢失；
- 写入阶段需要多次 LLM 调用，写入延迟和成本较高；
- 主要验证文本对话，没有完整覆盖多模态和权限治理。

### 工程启示

A-MEM 适合需要跨事件、多跳关联和知识网络的 memory。它强调：

> Memory 的价值不仅是保存更多内容，还在于随着新经验到来重新组织旧知识。

## 6. PersonaMem：动态用户画像评测

论文：[Know Me, Respond to Me: Benchmarking LLMs for Dynamic User Profiling and Personalized Responses at Scale](../papers/03-building-agents/2504.14225-personamem.pdf)

### 定位

PersonaMem **不是 memory architecture**，而是一个评测动态用户画像和个性化响应的 benchmark。

它区分：

- 静态用户属性：年龄、职业、身份等；
- 动态用户属性：偏好、生活事件、个性和状态变化。

### 七类评测能力

1. 回忆用户分享的事实；
2. 推荐用户尚未提到的新想法；
3. 识别最新偏好；
4. 跟踪完整偏好变化；
5. 回忆偏好变化的原因；
6. 给出符合当前偏好的推荐；
7. 将用户特征迁移到新的任务场景。

### 数据与评测设计

- 20 个 personas；
- 180 多条 interaction histories；
- 10、20、60 个 session；
- 约 32K、128K 和 1M token 上下文；
- 15 个真实任务主题；
- 约 6,000 个 first-person in-situ query / response pairs。

每道题给出四个候选回答，其中错误选项通常是过时偏好、不相关事实或没有把最新状态用于当前任务的回答。

### 主要发现

- 前沿模型整体准确率约 50% 左右；
- 静态事实回忆和偏好变化识别约 60%–70%；
- 将最新偏好真正应用到新回答通常只有 30%–50%；
- “lost in the middle” 会削弱模型对中间历史的利用；
- 推理模型不必然优于普通模型；
- RAG 和 Mem0 能改善结果，但并未彻底解决偏好变化原因和跨场景迁移。

### 工程启示

用户 memory 不能只保存“用户曾经说过什么”，还要保存：

```text
偏好何时变化、为什么变化、当前是否仍有效、适用于什么场景
```

## 7. LongMemEval-V2：Web Agent 环境经验评测

论文：[LongMemEval-V2: Evaluating Long-Term Agent Memory Toward Experienced Colleagues](../papers/03-building-agents/2605.12493-longmemeval-v2.pdf)

### 定位

LongMemEval-V2 不主要评估用户 persona，而是评估 Agent 是否从大量 Web Agent 轨迹中学会环境经验，成为一个“熟悉该系统的同事”。

### 五类环境经验

1. **Static State Recall**：页面布局、按钮、字段和界面差异；
2. **Dynamic State Tracking**：动作如何改变环境状态；
3. **Workflow Knowledge**：完成常见任务的步骤；
4. **Environment Gotchas**：环境专属坑和失败模式；
5. **Premise Awareness**：识别其他环境的假设在当前环境中是否成立。

### 数据与评测协议

- 451 个人工整理问题；
- 最多约 500 条 Agent trajectories；
- Small：约 100 条轨迹、25.6M tokens；
- Medium：约 500 条轨迹、114.8M tokens；
- 包含 WebArena、WorkArena、WorkArena++ 的 Web 操作轨迹；
- 使用 `Insert(trajectory)` 和 `Query(question)` 的 context gathering 接口；
- memory 返回压缩证据，由固定 reader 回答。

### Baseline：AgentRunbook

#### AgentRunbook-R

维护三个 memory pools：

- raw state slices：局部 UI 和动作证据；
- state transition events：动作导致的状态变化；
- procedure / hint notes：流程、导航模式和 gotchas。

#### AgentRunbook-C

把轨迹保存为文件，通过 coding agent 在 sandbox 中搜索、阅读、筛选和组装证据，并提供：

- workflow document；
- query-time manifests；
- trajectory inspection helper scripts。

### 主要结果

正文 Small / Medium 结果显示：

| 方法 | Small accuracy | Medium accuracy |
|---|---:|---:|
| Query → slice RAG | 42.8% | 38.1% |
| Slice + notes | 51.0% | 45.9% |
| AgentRunbook-R | 58.6% | 57.0% |
| Codex baseline | 69.9% | 68.7% |
| AgentRunbook-C | **74.9%** | **70.1%** |

AgentRunbook-C 准确率最高，但查询延迟通常在 100 秒以上；论文摘要以另一种汇总口径概括为 72.5%，高于最强 RAG baseline 的 48.5% 和普通 coding agent 的 69.3%。

### 工程启示

Web / GUI Agent 的 memory 不能只有向量相似度。需要同时保存：

```text
低层 UI 证据 + 状态转移 + 高层流程 + 失败陷阱
```

## 8. MemoryArena：记忆是否真的改善行动

论文：[MemoryArena: Benchmarking Agent Memory in Interdependent Multi-Session Agentic Tasks](../papers/03-building-agents/2602.16313-memoryarena.pdf)

### 定位

MemoryArena 是端到端 Agent memory benchmark。它把记忆放回真正的多 session 执行过程，而不是只在最后问一个 recall 问题。

```text
Session 1: Agent 行动 -> 环境反馈 -> memory update
Session 2: 检索 memory -> 继续行动 -> 新反馈
...
最终：完成整个有依赖的任务
```

### 四类任务环境

| 环境 | 依赖关系 |
|---|---|
| Bundled Web Shopping | 后续商品必须兼容此前购买的商品 |
| Group Travel Planning | 后续旅行者依赖之前的行程和偏好 |
| Progressive Web Search | 每个搜索子问题增加新的约束 |
| Formal Reasoning | 后续数学 / 物理结论依赖此前的定义和引理 |

数据规模约为 701 个任务、4,850 个子任务，平均每个任务 57 个动作步骤，轨迹通常超过 40K tokens。

### 评测指标

- **Task Success Rate (SR)**：整个任务完成的比例；
- **Task Progress Score (PS)**：完成子任务的比例；
- **Soft Progress Score (sPS)**：按约束满足程度提供部分得分；
- **SR@k**：跨 session 依赖深度为 k 时的成功率；
- 执行延迟。

### 主要发现

- 在 LoCoMo 等 recall benchmark 上接近饱和的 Agent，在 MemoryArena 上仍表现很差；
- Long-context、memory systems 和 RAG 的平均完整成功率都很低；
- Group Travel Planning 几乎所有方法的完整成功率接近零；
- 所有方法的 `SR@k` 都随依赖深度增加而下降；
- 外部 memory 不总是优于原始长上下文；
- RAG 在需要精确恢复中间结果时有时比复杂摘要型 memory 更稳健；
- 当前瓶颈分为“没有记住”和“记住但不会用”。

### POMDP 解释

MemoryArena 将多 session 任务看作部分可观测决策过程：Agent 看不到完整的隐藏任务状态，memory 应该保存能够恢复当前 belief state 的充分信息。

因此，它测试的不是单纯的检索，而是：

> memory 是否能帮助 Agent 维护和更新对任务状态的估计，并将其转化为正确行动。

## 9. 横向对比表

| 维度 | Reflexion | MemoryOS | A-MEM | PersonaMem | LongMemEval-V2 | MemoryArena |
|---|---|---|---|---|---|---|
| 类型 | Agent 方法 | Memory 架构 | Memory 架构 | Benchmark | Benchmark + baseline | End-to-end benchmark |
| 记忆对象 | 失败经验、反思 | 对话、主题、persona | 交互 note 和关联网络 | 用户 persona | Web 环境经验 | 跨 session 任务状态 |
| 主要粒度 | trial / trajectory | STM / segment / persona | atomic note / link | 用户事件和偏好 | state / event / workflow | 隐藏状态、约束和中间结果 |
| 写入触发 | trial 结束、Evaluator 反馈 | FIFO 溢出、热度阈值 | 新 note 加入 | 数据生成阶段 | trajectory Insert | 每个子任务完成后 |
| 更新机制 | 生成 verbal reflection | 摘要、迁移、淘汰、persona 更新 | link generation + memory evolution | 画像随时间改变 | RAG pool 或文件记忆 | Update 后影响下一 session |
| 检索机制 | 将 reflection 注入下一 trial | STM + MTM segment/page + LPM | embedding top-k + linked memories | full context / RAG / Mem0 | 多池检索或 coding agent | memory-conditioned action |
| 是否有环境动作 | 有 | 通常没有 | 通常没有 | 没有 | 有历史轨迹，但主评测是 QA | 有，并直接影响后续动作 |
| 是否有环境反馈闭环 | 有 | 弱 | 弱 | 无 | 间接 | 强 |
| 主要评估 | 下一次 trial 是否改进 | 长对话一致性与个性化 | 长期 QA F1 / BLEU | 动态个性化准确率 | 环境经验 QA accuracy | 完整任务 SR / PS |
| 长期持久性 | 任务级、短窗口 | 强，含 LPM | 强，网络持续演化 | 用户画像级 | 环境经验级 | 任务 / 环境状态级 |
| 主要优势 | 轻量、可解释、能从失败学习 | 生命周期清晰、persona 连续 | 跨记忆建链、多跳关联 | 诊断动态个性化缺陷 | 大规模、长轨迹、环境知识 | 最接近真实 Agent 执行闭环 |
| 主要局限 | 依赖评估器，易陷入局部最优 | LLM 摘要和阈值依赖 | 事实漂移、写入成本高 | 合成数据、选择题偏差 | 读取证据不等于改善行动 | 成功率低、归因困难、构造昂贵 |

## 10. 按 memory 类型的统一对照

| Memory 类型 | 代表论文 | 典型内容 | 最适合解决的问题 |
|---|---|---|---|
| Working memory | MemoryOS STM | 当前上下文、最近观察 | 保持当前对话连续性 |
| Episodic memory | Reflexion | 过去失败和反思 | 下一次 trial 如何改进 |
| Semantic memory | A-MEM、MemoryOS LPM | 事实、用户偏好、实体关系 | 长期知识和个性化回答 |
| Procedural memory | Reflexion、LongMemEval-V2、MemoryArena | workflow、技能、失败规则 | 重复任务、环境操作和状态恢复 |
| Environment state memory | MemoryArena | 约束、中间结果、belief state | 跨 session 决策和长链规划 |

## 11. 统一的生产架构建议

结合六篇论文，可以得到一套较完整的 Agent memory 架构：

```text
                    当前任务 / 当前 observation
                               |
                         Working Memory
                               |
             +-----------------+-----------------+
             |                 |                 |
       Episodic Store     Semantic Store     Procedural Store
       原始轨迹 / 失败      用户 / 项目事实      workflow / skill / gotcha
             |                 |                 |
             +-------- Hybrid Retrieval --------+
                               |
                    State / Belief Reconstruction
                               |
                         Agent Action
                               |
                    Environment Feedback
                               |
             +-----------------+-----------------+
             |                 |                 |
          update          reflection         conflict / expiry
```

### 写入策略

- 原始轨迹不可变保存，便于审计和回放；
- 从轨迹中抽取事实、状态变化、流程和失败模式；
- 对用户偏好记录时间、原因、适用场景、置信度和有效期；
- 对 workflow 和 skill 保存版本、成功率和验证结果；
- 重要记忆保留来源，避免演化过程覆盖原始证据。

### 检索策略

不要只做一种 top-k embedding retrieval，应按问题类型路由：

| 查询类型 | 首选 memory |
|---|---|
| 当前对话延续 | STM / working memory |
| 用户偏好和事实 | semantic / persona memory |
| 如何完成任务 | procedural / workflow memory |
| 过去为何失败 | episodic reflection / gotcha |
| 之前做了什么 | raw trajectory / state log |
| 后续约束依赖前面结果 | state / belief memory |

### 评测策略

生产系统不应只测 recall accuracy，至少要同时测：

1. 记忆检索准确率；
2. 新旧状态跟踪；
3. 记忆冲突处理；
4. 约束满足率；
5. 跨 session action success；
6. 最终任务完成率；
7. 依赖深度下的性能衰减；
8. 查询延迟、token 成本和写入成本。

## 12. 最终结论

六篇论文共同说明：

1. **Memory 不是一个向量数据库。** 它至少包括 working、episodic、semantic、procedural 和 state memory。
2. **写入比检索更难。** 系统必须决定保存原始证据、摘要、状态、流程还是失败经验。
3. **摘要不等于状态。** 对话摘要可能无法恢复后续行动需要的精确约束和中间结果。
4. **记住不等于会用。** MemoryArena 证明，memory 已经返回相关信息，Agent 仍可能无法将其转化为正确行动。
5. **用户 memory 与环境 memory 要分开。** PersonaMem 关注用户状态，LongMemEval-V2 和 MemoryArena 关注环境 / 任务状态。
6. **失败经验必须结构化。** Reflexion 和 LongMemEval-V2 都表明，失败原因、状态转移和 gotcha 往往比成功摘要更有价值。
7. **最终评价应回到行动。** LongMemEval-V2 测试环境经验的可检索性，MemoryArena 进一步测试这些经验是否真正改善跨 session 行动。

可以用下面这条标准判断一个 Agent memory 是否成熟：

> 它不仅能回答“过去发生过什么”，还能够说明“当前状态是什么、之前为什么失败、下一步应该怎么做，以及这个判断的证据来自哪里”。

## 13. 面向线上 IoT / IOV 对话的 Memory 方案

这里的 IOV 指车联网 / 智能座舱场景。IoT 与 IOV 的共同特点是：对话、设备状态、遥测、命令执行结果和自动化规则会同时产生，而且数据的时效性和权限边界不同。因此不应把所有内容直接转成向量，也不应把“当前状态”当成普通聊天记忆。

### 13.1 设计目标和边界

Memory 服务负责四件事：

1. 保存可复用的用户、设备、车辆、家庭 / 车队和任务上下文；
2. 在对话或动作执行前返回带时间和来源的上下文；
3. 把设备反馈和 Agent 结果转化为状态、事件、偏好、流程或失败经验；
4. 支持过期、撤回、删除、导出、审计和租户隔离。

Memory 服务**不负责**替代以下确定性系统：

- 车辆安全控制、门锁、制动、动力和高权限车控；
- IoT 设备的最终授权、联锁和规则引擎；
- 实时遥测的原始时序分析；
- 账单、告警、OTA 和合规审计的权威数据源。

LLM 可以使用 Memory 做解释、推荐、规划和对话个性化，但命令执行必须经过权限、策略和设备能力校验。

### 13.2 推荐的六层存储

```text
L0  Session Context       秒级 / 当前请求，断电即失
L1  Operational State     当前设备 / 车辆状态，强时效、可覆盖
L2  Event & Episode Log    不可变事件和交互轨迹，可回放
L3  Semantic Profile      用户、设备、车辆、家庭和项目事实
L4  Procedure & Policy     workflow、自动化规则、权限和失败经验
L5  Archive & Audit        原始数据、删除凭证和合规审计留存
```

| 层 | 保存内容 | 推荐存储 | 一致性 / 生命周期 | 是否进入向量检索 |
|---|---|---|---|---|
| L0 Session | 当前对话、最近 observation、当前计划、工具结果 | 进程内缓存 / Redis | 强时效；分钟级 TTL | 可选，只服务当前 session |
| L1 State | 车辆位置、剩余电量、车门、设备在线状态、当前模式 | KV / 状态表 | 版本号 + 事件时间；以最新有效状态为准 | 否，走结构化过滤 |
| L2 Event | 对话 turn、遥测摘要、命令、执行结果、异常、反馈 | Append-only log + 时序库 / 对象存储 | 不可变；按租户和设备分区 | 仅摘要或事件索引进入 |
| L3 Semantic | 用户偏好、车辆配置、设备归属、常用地点、项目事实 | 关系库 + 向量索引 / 图索引 | 带 `valid_from/to`、置信度和来源 | 是，但必须带 scope 和时间过滤 |
| L4 Procedure | 回家模式、充电流程、驾驶习惯、技能、gotcha、权限策略 | 版本化文档 / 规则库 / 图 | 审批后生效；版本和成功率可回滚 | 只检索已发布版本 |
| L5 Archive | 加密原始对话、原始 telemetry、审计和删除记录 | 对象存储 / WORM | 按合规策略保留；不可用于普通回答 | 否 |

关键原则：

- **状态优先于相似度**：`车门是否锁定`、`设备是否在线` 必须读 L1，不从历史对话猜。
- **事件优先于摘要做审计**：命令、授权、执行结果保留 L2 原始链路；摘要只能作为加速索引。
- **偏好必须有时间和范围**：例如“喜欢安静”要绑定用户、车辆、场景和有效期。
- **流程必须可验证**：只有经过成功执行、人工确认或规则校验的 procedure 才能被 Agent 复用。

### 13.3 IoT / IOV 的作用域模型

每条记忆都必须带完整 scope，至少包括：

```json
{
  "tenant_id": "t_001",
  "user_id": "u_123",
  "household_id": "home_08",
  "vehicle_id": "vin_xxx",
  "device_id": "thermostat_07",
  "trip_id": "trip_20261019_01",
  "session_id": "s_abc"
}
```

实际部署不一定每层都有全部字段，但必须明确继承关系和可见性：

```text
tenant > fleet / household > vehicle / device > user > trip > session
```

推荐的可见性类型：

| visibility | 示例 | 默认规则 |
|---|---|---|
| `private_user` | 用户音乐偏好、健康偏好 | 只对用户本人和获授权 Agent 可见 |
| `shared_household` | 家庭灯光自动化、共享充电策略 | 家庭成员可见，访客不可见 |
| `vehicle_shared` | 当前车辆设置、充电历史摘要 | 车辆授权用户可见 |
| `device_scope` | 传感器归属房间、能力描述 | 设备控制域可见 |
| `fleet_policy` | 车队安全规则、办公楼设备 SOP | 租户 / 车队权限可见 |
| `audit_only` | 授权、删除、命令执行记录 | 仅审计角色可读 |

同一句对话可能拆成多条不同可见性的记忆。例如“我回家后把客厅灯打开，但不要打开车库灯”应拆为用户偏好、家庭自动化规则和一次性指令，不能作为一条共享长文本保存。

## 14. 在线处理流水线

### 14.1 写入路径

```text
Gateway
  -> AuthN / AuthZ / tenant isolation
  -> PII / secret redaction
  -> Canonical event normalization
  -> Deterministic state update (L1)
  -> Async extraction (L3 / L4)
  -> Conflict + dedup + provenance check
  -> Indexing (keyword / vector / graph)
  -> Audit + metrics
```

#### Step 1：统一事件模型

对话、设备遥测、工具调用和执行反馈统一成事件，但保留各自 payload 类型：

```json
{
  "event_id": "evt_01J...",
  "event_type": "dialogue.turn | telemetry | command.result | feedback",
  "occurred_at": "2026-10-19T09:30:00Z",
  "ingested_at": "2026-10-19T09:30:01Z",
  "scope": {"tenant_id": "t_001", "user_id": "u_123", "vehicle_id": "vin_xxx"},
  "source": {"kind": "voice_assistant", "id": "seat_01"},
  "payload": {},
  "idempotency_key": "voice-seat-01-000381",
  "trace_id": "trace_abc"
}
```

#### Step 2：先更新确定性状态

设备在线、车门、充电状态、当前驾驶人、温度和模式等直接写入 L1。更新必须检查：

- `event_time` 是否晚于当前版本；
- `state_version` 是否连续；
- 设备是否属于当前 scope；
- 是否为可信来源；
- 是否存在离线 / 重连和乱序事件。

如果数据过期，应返回 `stale_at` 和 `observed_at`，不能把旧状态包装成当前事实。

#### Step 3：异步抽取语义和流程

在线请求只等待 L0 / L1 和已发布 L3 / L4。对话结束后由异步 worker 抽取：

- 用户事实和偏好；
- 偏好变化及其原因；
- 设备 / 车辆关系；
- 成功流程和失败 gotcha；
- 可复用的约束和自动化候选。

每条抽取结果必须保留 `source_event_ids`，并先进入 `candidate` 状态。涉及控制、隐私或跨用户共享的记忆必须人工或规则审批后成为 `active`。

#### Step 4：冲突、过期和撤回

同一属性不能简单覆盖，应保存版本链：

```text
喜欢快充站 A (2026-08, confidence=0.62)
    -> 改为优先快充站 B (2026-10, confidence=0.88, reason=距离更近)
```

冲突处理优先级建议为：

```text
用户显式纠正 > 最近的高可信事件 > 设备事实 > LLM 推断 > 旧摘要
```

删除和撤回必须同时处理：

1. 立即从在线检索索引中隐藏；
2. 标记所有派生摘要、embedding 和链接为待删除；
3. 异步清理 L2、L3、L4 的派生数据；
4. 在 L5 写入不可包含原文的删除审计凭证。

### 14.2 读取路径

```text
User query / Agent action
  -> scope + authorization filter
  -> classify: state / fact / procedure / episode / explanation
  -> read L1 first
  -> hybrid retrieve L2-L4
  -> freshness / confidence / conflict filtering
  -> budgeted context assembly
  -> return evidence + citations + freshness
```

返回给 Agent 的不是一段无法区分来源的拼接文本，而应分成：

- `current_state`：可直接用于约束和动作校验；
- `memories`：事实、偏好、事件或流程；
- `warnings`：过期、冲突、权限不足和设备离线；
- `citations`：来源事件、时间、版本和置信度；
- `actions`：需要确认或禁止执行的建议动作。

## 15. 对外 API 设计

建议以一个无状态的 `Memory Service` 对外提供 REST / gRPC API，同时提供事件总线接口。REST 示例使用 `/v1` 版本，所有写请求要求 `Idempotency-Key`，所有响应返回 `trace_id`。

### 15.1 事件写入

`POST /v1/memory/events`

用途：写入对话 turn、遥测摘要、命令请求、命令结果和用户反馈。写入成功只代表事件已接收；异步抽取状态通过 `processing_status` 返回。

请求：

```json
{
  "event_type": "dialogue.turn",
  "occurred_at": "2026-10-19T09:30:00Z",
  "scope": {
    "tenant_id": "t_001",
    "user_id": "u_123",
    "vehicle_id": "vin_xxx",
    "session_id": "s_abc"
  },
  "payload": {
    "role": "user",
    "text": "我最近更在意充电速度，优先推荐快充站。"
  },
  "source": {"kind": "voice_assistant", "id": "seat_01"},
  "retention_class": "conversation"
}
```

响应：

```json
{
  "event_id": "evt_01J...",
  "accepted": true,
  "processing_status": "queued",
  "state_version": "vehicle:vin_xxx:1842",
  "trace_id": "trace_abc"
}
```

### 15.2 当前状态读取

`POST /v1/memory/state:read`

用途：读取 IoT / IOV 的当前状态。该接口不调用向量检索，必须返回新鲜度和版本。

请求：

```json
{
  "scope": {"tenant_id": "t_001", "vehicle_id": "vin_xxx"},
  "fields": ["doors", "charging", "location", "drive_mode"],
  "max_age_ms": 5000
}
```

响应：

```json
{
  "state": {
    "doors": {"value": "locked", "observed_at": "2026-10-19T09:29:58Z"},
    "charging": {"value": "fast", "battery_pct": 72, "observed_at": "2026-10-19T09:29:59Z"}
  },
  "fresh": true,
  "state_version": "vehicle:vin_xxx:1842",
  "warnings": [],
  "trace_id": "trace_abc"
}
```

### 15.3 记忆检索 / 上下文组装

`POST /v1/memory/query`

用途：在 Agent 生成回复或规划动作前，按类型和 scope 获取有限预算的证据。

请求：

```json
{
  "scope": {
    "tenant_id": "t_001",
    "user_id": "u_123",
    "vehicle_id": "vin_xxx"
  },
  "query": "推荐今天回家路上的充电站，优先快充且不要绕路",
  "memory_types": ["semantic", "episodic", "procedural", "state"],
  "as_of": "2026-10-19T09:30:00Z",
  "max_age_ms": 600000,
  "top_k": 8,
  "token_budget": 1800,
  "include_citations": true
}
```

响应：

```json
{
  "current_state": [
    {"key": "charging.preference", "value": "fast", "confidence": 0.88}
  ],
  "memories": [
    {
      "memory_id": "mem_72",
      "type": "semantic",
      "content": "用户最近优先选择快充站，原因是通勤时间缩短。",
      "valid_from": "2026-10-18T10:00:00Z",
      "confidence": 0.88,
      "source_event_ids": ["evt_01J..."],
      "visibility": "private_user"
    }
  ],
  "warnings": ["route preference is user-scoped; do not apply to other drivers"],
  "citations": [{"event_id": "evt_01J...", "occurred_at": "2026-10-18T10:00:00Z"}],
  "trace_id": "trace_abc"
}
```

### 15.4 记忆反馈和动作结果

`POST /v1/memory/feedback`

用途：接收用户纠正、Agent 对记忆的使用结果和设备执行结果。它是 Reflexion 式经验更新和 MemoryArena 式闭环的入口。

```json
{
  "scope": {"tenant_id": "t_001", "user_id": "u_123", "vehicle_id": "vin_xxx"},
  "memory_ids": ["mem_72"],
  "feedback_type": "user_correction | action_success | action_failure | stale_state",
  "result": {"text": "这次不要推荐快充站，我时间充裕", "success": false},
  "source_event_ids": ["evt_01K..."],
  "occurred_at": "2026-10-19T18:10:00Z"
}
```

### 15.5 记忆管理和隐私控制

推荐提供：

```text
GET    /v1/memory/items/{memory_id}
POST   /v1/memory/items/{memory_id}:confirm
POST   /v1/memory/items/{memory_id}:retract
DELETE /v1/memory/items/{memory_id}
POST   /v1/memory:forget
POST   /v1/memory:export
GET    /v1/memory/audit?trace_id=...
```

`POST /v1/memory:forget` 示例：

```json
{
  "scope": {"tenant_id": "t_001", "user_id": "u_123"},
  "selectors": {
    "memory_types": ["semantic", "episodic"],
    "topics": ["location", "health"],
    "before": "2026-01-01T00:00:00Z"
  },
  "reason": "user_request"
}
```

响应应区分：

- `hidden_at`：已从在线检索中隐藏；
- `purge_job_id`：派生索引和归档清理任务；
- `audit_receipt`：不含原文的审计凭证。

### 15.6 Agent 动作前的安全检查 API

对于 IOV 和高权限 IoT，建议额外提供：

`POST /v1/memory/action-context`

该接口不直接执行动作，而是返回动作前置条件、风险和所需确认：

```json
{
  "scope": {"tenant_id": "t_001", "user_id": "u_123", "vehicle_id": "vin_xxx"},
  "proposed_action": {"type": "unlock_vehicle", "target": "vin_xxx"},
  "purpose": "用户说钥匙在车内"
}
```

响应：

```json
{
  "decision": "needs_confirmation",
  "preconditions": ["vehicle_online", "user_near_vehicle"],
  "required_scopes": ["vehicle.unlock"],
  "memory_evidence": [],
  "expires_at": "2026-10-19T09:31:00Z",
  "trace_id": "trace_abc"
}
```

真正的 `unlock` 仍由车控 / IoT command service 执行，Memory Service 只提供上下文和安全前置条件。

## 16. API 契约的工程约束

### 一致性和幂等

- 所有事件写入支持 `Idempotency-Key`，重复上报不重复生成 memory；
- L1 使用单调 `state_version` 和 `observed_at`，拒绝旧事件覆盖新状态；
- L2 事件 append-only，修正通过新事件表达，不原地修改历史；
- L3 / L4 更新返回 `memory_version`，支持乐观并发控制；
- 查询返回 `as_of`、`observed_at`、`freshness` 和 `source_event_ids`。

### 延迟建议（初版 SLO）

这些是产品设计目标，不是论文结论：

| 路径 | 目标 |
|---|---:|
| L1 state read | p95 < 50 ms |
| 已索引 memory query | p95 < 300 ms |
| event ingest ACK | p95 < 100 ms |
| 异步抽取到可检索 | 1–10 s，按数据类型分级 |
| 复杂 workflow / episode 查询 | 允许异步，返回 job / stream |

如果查询不能在预算内完成，应返回已确认的状态和 `partial=true`，不能用模型猜测填空。

### 安全和隐私

- OAuth2 / mTLS 认证，ABAC 按 tenant、user、vehicle、device 和 action scope 授权；
- 对话、位置、健康、驾驶行为和设备控制日志分级加密；
- 默认最小化收集，原始音频和完整位置轨迹使用独立 retention class；
- embedding 与派生摘要同样视为用户数据，删除请求必须覆盖它们；
- 每次读取和动作前置检查生成 audit event；
- LLM 只接收完成权限过滤和脱敏后的上下文；
- 记忆召回结果必须显示来源、时间、置信度和是否过期。

## 17. 分阶段落地路线

### Phase 1：可用且可控的 MVP

- L0 session cache + L1 current state + L2 immutable event log；
- 只抽取少量用户偏好和设备关系到 L3；
- `events`、`state:read`、`query`、`feedback` 四个 API；
- 先做用户 / 车辆 / 设备 scope 和删除能力；
- 对高权限动作只提供 `action-context`，不让 memory 直接执行。

### Phase 2：经验和流程

- 从成功 / 失败轨迹抽取 L4 workflow、gotcha 和 Reflexion 式经验；
- 增加事件、关键词、embedding 的混合检索；
- 为设备、车辆和家庭建立关系图；
- 引入版本、置信度、有效期和冲突队列；
- 用 PersonaMem 类问题测试动态偏好，用 LongMemEval-V2 类问题测试环境经验。

### Phase 3：跨 session 行动闭环

- 用 MemoryArena 风格的 interdependent tasks 测量记忆是否改善后续动作；
- 记录 `memory_used -> action -> environment_feedback` 链路；
- 联合优化 memory query、状态重建和 Agent planning；
- 对高价值车辆 / IoT workflow 做离线 consolidation 和回归测试；
- 建立延迟、成本、准确率、误执行率和用户纠正率的联合看板。

## 18. 针对 IoT / IOV 的验收指标

至少建立以下离线和线上指标：

| 指标 | 说明 |
|---|---|
| State freshness accuracy | 返回状态是否在允许新鲜度内 |
| Preference update accuracy | 新偏好是否覆盖旧偏好，且保留变化原因 |
| Cross-device isolation | 不同用户、车辆和设备之间是否串记忆 |
| Workflow success@k | 第 k 次复用流程的成功率 |
| Gotcha avoidance rate | 历史失败是否减少重复失败 |
| Cross-session constraint satisfaction | 跨 session 约束满足比例 |
| Memory-use rate | 返回的 memory 是否真的进入正确动作决策 |
| User correction rate | 用户纠正错误记忆的比例 |
| Stale-action prevention | 过期状态导致的错误动作拦截率 |
| Delete SLA | 用户删除后从在线索引和派生存储清理的时间 |

最终验收不能只问“能否回忆这句对话”，而应设置如下链路：

```text
用户表达偏好 / 设备反馈
  -> memory 写入和版本更新
  -> 下一次 session 检索
  -> Agent 生成建议或动作
  -> 设备 / 车辆反馈
  -> 反馈反哺 memory
```

这正是把 PersonaMem 的动态用户画像、LongMemEval-V2 的环境经验和 MemoryArena 的行动闭环放进同一个线上系统。
