# Week 4：ReAct 与五种 Workflow

## 1. ReAct 论文信息

- 论文：[ReAct: Synergizing Reasoning and Acting in Language Models](../papers/03-building-agents/2210.03629-react.pdf)
- 作者：Shunyu Yao 等
- 发表：ICLR 2023；arXiv:2210.03629
- 核心问题：Chain-of-Thought 只在模型内部推理，容易产生幻觉和错误传播；Act-only 只生成动作，又缺少任务分解、状态跟踪和异常恢复。论文要解决的是：如何让语言模型在与外部环境交互时，同时进行可解释的语言推理。

## 2. 核心贡献

### 2.1 把 reasoning 和 acting 放进同一个闭环

ReAct 把模型的输出空间从动作集合 `A` 扩展为：

```text
A_hat = A ∪ L
```

其中 `A` 是会改变环境的动作，`L` 是不会直接改变环境的语言 thought / reasoning trace。一个 thought 不产生环境 observation，但会写入上下文，帮助后续步骤；一个 action 会作用于 Wikipedia、游戏或网页环境，并返回 observation。

```text
任务 / 当前上下文
        ↓
模型生成 Thought（分解目标、提出计划、解释观察、修正计划）
        ↓
模型生成 Action（Search / Lookup / Go / Take / Click ...）
        ↓
外部环境执行 Action
        ↓
Observation（事实、状态变化、错误或空结果）
        └────────────── 回到模型，更新上下文并继续
```

重要点不只是“让模型先思考再调用工具”，而是允许 thought 和 action 在轨迹中**交错出现**。模型可以根据任务决定下一步更需要推理还是行动：

- thought：拆解目标、维护子目标、抽取 observation 中的关键信息、处理异常、改写搜索词；
- action：获取外部事实、改变环境状态、验证假设；
- observation：给下一轮推理提供可检查的外部反馈。

### 2.2 用外部反馈抑制幻觉和错误传播

CoT 的推理主要依赖模型内部知识，事实一旦错了，后续步骤可能沿着错误继续推导。ReAct 通过 action 访问外部知识或环境，使模型能：

1. 先根据当前目标决定要查什么；
2. 读取 observation，而不是凭记忆补全事实；
3. 根据 observation 修正计划或重新搜索；
4. 最后再生成答案或完成环境任务。

因此它形成了“reason to act + act to reason”的双向关系：推理决定行动，行动结果又改变推理。

### 2.3 用少量 in-context trajectory 泛化到不同任务

论文没有为每个任务设计一个复杂规划器，而是给冻结的 PaLM-540B 少量带有 `Thought / Action / Observation` 的示例轨迹，让模型模仿这种交错格式。不同任务只需替换动作空间和示例：

- HotpotQA / FEVER：密集 thought，交替搜索和事实合成；
- ALFWorld / WebShop：稀疏 thought，重点是目标分解、状态跟踪和关键决策。

这说明 ReAct 是一个 prompt-level scaffold / paradigm，不是新模型架构，也不是必须重新训练的控制器。

### 2.4 在四类任务上验证 reasoning 与 acting 的互补性

论文评估了知识密集型问答、事实核验和两个交互决策环境：

| 任务 | ReAct 使用的环境 | 主要结论 |
|---|---|---|
| HotpotQA | Wikipedia API：`search`、`lookup`、`finish` | ReAct 比 Act-only 好，但单独 ReAct 的 EM（27.4）略低于 CoT（29.4）；与 CoT self-consistency 组合后达到 35.1 |
| FEVER | Wikipedia API | ReAct accuracy 60.9，高于 CoT 的 56.3；外部检索对支持 / 反驳 claim 很重要 |
| ALFWorld | 文本家居环境 | ReAct 最佳 trial 成功率 71%，高于 Act-only 45%、BUTLER 37%；相对 Act 提升 26 个百分点 |
| WebShop | 商品搜索与选择环境 | ReAct 得分 66.6、成功率 40.0%，相对此前最佳 IL+RL 成功率 28.7% 提升约 10 个百分点 |

论文还报告：在 HotpotQA 上，ReAct 的正确轨迹更 grounded；CoT 的主要失败是 hallucination（人工分析中 56% 的失败），而 ReAct 的典型失败转为 reasoning error（47%）和无信息搜索结果（23%）。这体现了 ReAct 的 trade-off：减少事实幻觉，但把风险转移到搜索策略、循环和恢复能力。

### 2.5 提供可解释、可诊断、可干预的轨迹

轨迹显式区分：哪些内容来自模型内部 thought，哪些内容来自环境 observation，哪些 action 改变了环境。人可以检查模型为什么搜索、为什么改变计划，也可以在执行中编辑 thought 来纠正行为。这比只有最终答案的黑盒调用更适合调试和安全控制。

## 3. ReAct 的完整逻辑

```text
输入任务 q
  ↓
初始化上下文 c0 = q
  ↓
循环 t = 1 ... T
  ├─ LLM 读取 ct
  ├─ 输出 Thought 或 Action
  ├─ 若 Thought：写入 ct，不调用环境
  ├─ 若 Action：校验参数并执行环境动作
  │             得到 Observation ot
  │             把 (Action, Observation) 写入 ct
  ├─ 若 Finish(answer)：返回答案
  └─ 若异常 / 空结果：模型根据 observation 重试、改写计划或终止
  ↓
超过步数上限：停止并返回失败 / 请求人工介入
```

论文中的 prompt 让模型决定 thought 和 action 的出现时机，但生产 harness 仍应在外部强制：动作 schema、权限、超时、最大步数、重复调用检测、工具异常和人工审批。

## 4. ReAct 的基线与边界

| 方法 | 有 reasoning | 有外部 action / observation | 主要问题 |
|---|---:|---:|---|
| Standard | 否 | 否 | 直接回答，无法显式分解任务 |
| CoT | 是 | 否 | 推理静态且不接地，可能幻觉和错误传播 |
| Act-only | 否 | 是 | 能行动但不会稳定分解目标、跟踪状态或综合结果 |
| ReAct | 是 | 是 | 更 grounded、可解释，但可能搜索失败、重复循环或推理僵化 |
| ReAct + CoT-SC | 是 | 是 | 在内部知识和外部证据之间切换；论文中整体效果最好，但调用成本更高 |

ReAct 的限制：复杂动作空间需要更多示例，容易超过上下文长度；greedy decoding 可能产生重复 thought / action；搜索返回无用结果时恢复困难；它本身不提供长期记忆、上下文压缩、权限策略或持久状态存储。

## 5. 五种可组合 Workflow 的流程

以下五种是“代码控制流程、LLM 负责局部任务”的 workflow patterns。它们和 ReAct 的区别是：workflow 的下一步通常由程序预先定义；ReAct 则让模型根据当前轨迹决定下一步 thought 或 action。

### 5.1 Prompt Chaining（提示链 / 顺序流水线）

适合：任务能拆成稳定的串行阶段，上一阶段输出是下一阶段输入。

```text
用户请求
   ↓
步骤 1：抽取 / 分类 / 规划
   ↓ 结构化中间结果
步骤 2：检索 / 生成草稿 / 工具调用
   ↓
步骤 3：改写 / 校验 / 格式化
   ↓
最终答案
```

典型例子：`问题分类 → 检索文档 → 生成答案 → 引用校验`。

- 控制权：代码固定顺序；LLM 只完成每个阶段。
- 优点：易测试、易缓存、易定位失败阶段。
- 缺点：无法自然跳过不必要步骤，也难以应对未知分支。
- 和 ReAct 的区别：prompt chaining 预先写死 `1 → 2 → 3`；ReAct 可在中途根据 observation 改写搜索或改变动作。

### 5.2 Routing（路由 / 分类后分流）

适合：不同输入类型需要不同 prompt、模型、工具或处理策略。

```text
用户请求
   ↓
路由器（规则 / 分类器 / LLM）
   ├─ 类型 A → 专用 prompt / 模型 / 工具链 A ─┐
   ├─ 类型 B → 专用 prompt / 模型 / 工具链 B ─┤
   └─ 类型 C → 专用 prompt / 模型 / 工具链 C ─┘
                                      ↓
                                   统一输出
```

典型例子：`邮件优先级 → urgent / normal / ignore`，或把代码问题、政策问题、闲聊问题分给不同处理器。

- 控制权：路由器决定走哪条分支。
- 优点：每条分支可以专门优化，减少无关上下文和成本。
- 缺点：路由错误会把请求送到错误系统；分支数量增多后维护困难。
- 和 ReAct 的区别：routing 通常一次分流后沿固定路径执行；ReAct 可以在执行后再次观察并重新选择动作。

### 5.3 Parallelization（并行化）

适合：多个子任务相互独立，或同一个任务需要多个视角 / 多次采样。

```text
                    ┌─ 子任务 / 视角 1 ─┐
用户请求 ──拆分─────┼─ 子任务 / 视角 2 ──┼── 聚合 / 投票 / 选择 ──最终答案
                    └─ 子任务 / 视角 3 ─┘
```

两个常见变体：

- **分区并行**：把不同文档、字段或子问题分别处理，再聚合；
- **投票并行**：对同一问题独立采样多个答案，再用多数投票或 judge 选择。

- 控制权：代码决定分支和聚合规则。
- 优点：降低单条链路失败影响，也能利用并发降低 wall-clock latency。
- 缺点：token / API 成本增加；聚合器可能无法识别共同错误。
- 和 ReAct 的区别：parallelization 预先展开多个独立路径；ReAct 通常沿一个带环境反馈的轨迹逐步推进。

### 5.4 Orchestrator-Workers（编排器—工作者）

适合：子任务数量和结构无法完全预先写死，需要一个模型动态拆解，再由专用 worker 执行。

```text
用户请求
   ↓
Orchestrator：分析目标、拆解任务、分配子任务
   ├─ Worker A：检索 / 代码 / 数据处理
   ├─ Worker B：检索 / 代码 / 数据处理
   └─ Worker C：检索 / 代码 / 数据处理
          ↓ 结果 / 状态 / 错误
Orchestrator：整合结果、补缺、决定是否再派任务
   ↓
最终答案
```

- 控制权：编排器动态决定任务分解和 worker 分配；worker 通常只负责局部执行。
- 优点：适合开放式研究、长文档、多文件、多工具任务。
- 缺点：编排器可能过度拆分或遗漏依赖；需要定义 worker 契约、超时和结果合并协议。
- 和 ReAct 的区别：两者都允许动态决策，但 orchestrator-workers 的基本单位是“派发独立子任务并汇总”；ReAct 的基本单位是单轨迹中的 `thought → action → observation`，强调逐步接地和状态更新。

### 5.5 Evaluator-Optimizer（评估器—优化器）

适合：输出可以被明确检查，并且生成结果能根据反馈迭代改善。

```text
输入任务
   ↓
Optimizer：生成候选答案 / 代码 / 计划
   ↓
Evaluator：规则、测试、检索证据或 LLM judge 评分
   ├─ 通过 → 输出候选
   └─ 不通过 + 反馈 → 返回 Optimizer 修订
                         ↑
                    达到分数 / 次数 / 预算上限
```

- 控制权：代码固定评估接口和停止条件；optimizer 根据反馈改写。
- 优点：把“生成质量”变成可测量的闭环，适合代码、结构化输出和有 verifier 的任务。
- 缺点：评估器偏差会被优化器利用；没有可靠 scorer 时，迭代只会增加成本。
- 和 ReAct 的区别：evaluator-optimizer 的反馈通常是对完整候选的评分 / critique；ReAct 的 observation 是行动后来自环境的局部事实或状态反馈。

## 6. 五种 Workflow 与 ReAct 的组合方式

它们不是互斥选项，一个 agent 可以把 workflow 作为外层，把 ReAct 作为某个 worker 的内部策略：

```text
Routing（判断任务类型）
   ↓
Prompt Chaining（固定准备阶段）
   ↓
Orchestrator-Workers（拆分多个资料 / 文件任务）
   ├─ Worker 内部：ReAct thought → action → observation
   └─ Worker 内部：工具调用或普通 LLM pipeline
   ↓
Parallelization（多个候选 / 视角并行）
   ↓
Evaluator-Optimizer（评分、修订、停止）
   ↓
最终答案
```

选择原则：

| 现象 | 优先模式 |
|---|---|
| 阶段固定且可测试 | Prompt chaining |
| 输入类型差异大 | Routing |
| 子任务独立或需要多样性 | Parallelization |
| 子任务数量未知、需要动态分解 | Orchestrator-workers |
| 有可靠测试 / scorer，结果可迭代 | Evaluator-optimizer |
| 下一步依赖环境 observation，且需要实时调整计划 | ReAct agent loop |

## 7. 对 HW1 的直接映射

- `priority`：单步 LLM pipeline，接近 routing / classification，不需要 ReAct。
- `daily_digest`：prompt chaining（先逐封分类，再按日期聚合摘要）。
- `bm25`：确定性检索组件，不是 LLM workflow。
- `email_qa`：prompt chaining（BM25 检索 → 多跳读取 → 回答），如果允许模型自行选择下一次检索，则开始接近 ReAct。
- Cardinal Agent：Problem 7 的 `agent_loop` 应实现最小 ReAct：模型输出 thought 或 tool call，harness 执行工具并把 observation 放回上下文。
- `compaction` / `memory`：是 ReAct loop 的状态管理扩展，不应误称为五种 workflow 之一。

## 8. Memory：状态放在哪里

### 8.1 这一节回答什么

§5–6 的 workflow 决定**下一步谁决定**；memory 决定**什么能活过这一步**。两者正交 —— 一个 ReAct loop 可以完全没有 memory（ReAct 论文本身就不提供），也可以接任何一种 memory。本节把四种方案按**同一组问题**排开：状态存在哪、谁触发写、谁触发读、会不会改写已有内容、能活多久、怎么坏。

### 8.2 MemGPT 精读

- 论文：[MemGPT: Towards LLMs as Operating Systems](../papers/03-building-agents/2310.08560-memgpt.pdf)
- 作者：Charles Packer、Sarah Wooders、Kevin Lin、Vivian Fang、Shishir G. Patil、Ion Stoica、Joseph E. Gonzalez（UC Berkeley）
- 发表：ICML 2024；arXiv:2310.08560v2（2024-02）
- 中心论断：不去做更长的 context window，而是用**固定窗口**的模型「假装」无限 context —— *virtual context management*，直接类比 OS 虚拟内存分页：context window 当**物理内存**，外部存储当**磁盘**，靠换入换出维持幻觉。

论文自己在 §4 把贡献点得最准，值得原样记住：

> Our main contribution is a hierarchical tiered memory that uses a long-context LLM as the implementation of main memory.

#### 8.2.1 贡献一：把 context window 当主存，建起分层 memory

§2.1–2.3 / Figure 3。这张表是整节的地基：

| 层 | 是什么 | 谁写 | 谁读 | 是否常驻 context |
|---|---|---|---|---|
| **System instructions** | 控制流说明 + 各层用途 + 函数 schema | — | — | **只读、静态、常驻** |
| **Working context** | 固定大小无结构文本块（用户关键事实、偏好、persona） | **只能经函数调用** | — | **常驻**，模型可改 |
| **FIFO queue** | **滚动流水，五类内容**（§2.1 原文列举）：<br>① agent ↔ user 的消息<br>② 系统消息（如 memory pressure 告警）<br>③ **函数调用的输入**（= 模型发出的 call 本身）<br>④ **函数调用的输出**（执行结果，含 runtime error）<br>⑤ 队首一条**含递归摘要的系统消息**（被逐出消息的摘要） | **Queue manager**（不是模型） | — | 常驻但**会被逐出** |
| **Recall storage** | 消息数据库（历史对话） | Queue manager | 经函数调用 | 不在 context，**永久保留** |
| **Archival storage** | 任意长度文本对象 | 经函数调用 | 经函数调用 | 不在 context，**永久保留** |

论文的一句措辞值得抄进笔记：**"anything in main context is considered in-context"** —— 一个字节要能影响推理，就**必须**先被搬进 main context。这句话同时定义了「换入」为什么是必需的：不在 main context 里的东西，模型**根本看不见**，只能主动去取。

> Queue 的五类里，③④ 那两条要留意：**函数调用的请求和它的结果都进 queue** —— 一次 memory 操作在上下文里留下的是**两条**，不是只有结果。HW1 P11 那条「a tool result appears verbatim in the model call that follows it」就是从这种配对关系来的（连带那条推论：结果因此**只能从下一次调用起**才允许被压缩）。

**分层的判据不是容量，是写入权限**（Figure 3 自己标的就是这个）：

| 组件 | 论文的权限标注 |
|---|---|
| System instructions | **Read-Only (static)** |
| Working context | Read-Write，**Write via Functions** |
| FIFO queue | Read-Write，**Write via Queue Manager** |
| Recall storage | **Read via Functions**，Write via Queue Manager |
| Archival storage | **Read via Functions，Write via Functions** |

于是**模型的写面只有两个**：working context 和 archival storage，且都只能经函数调用。它**不能直写 queue**，也**完全不能写 recall** —— 这两处只有 queue manager 能写。这个不对称是整套设计里最本质、也最少被提到的一点：**模型能"决定记住什么"，但"发生过什么"的账本不在它手里。**

#### 8.2.2 贡献二：self-directed —— 换入换出由模型自己发起

这是和 RAG 最本质的分野。原文：

> Memory edits and retrieval are **entirely self-directed**: MemGPT autonomously updates and searches through its own memory based on the current context.

做法是把 memory 操作**做成 function call**，再把 function schema 连自然语言说明一起写进 system instructions。于是**检索的发起者从 harness / 启发式变成了模型自己** —— RAG 是系统在每轮开始前检索好塞给你；MemGPT 是模型在推理中途决定「我得去查一下」。

两个正文例子要各记一笔，因为是**两种不同的操作**：

- **Figure 2**：`recall_storage.search("six flags")` —— 召回。
- **Figure 4**：`working_context.replace("Boyfriend named James", "Ex-boyfriend named James")` —— **改写已有记忆**。这条既是能力也是风险源（见 8.2.6）。

**「何时触发」要分两层说，不能只答"模型自己决定"：**

1. **读的时机由模型自定**，论文点名的情形有三个：要引用之前对话里的事（Figure 2）、要从语料里找证据（Figure 6 的 `archival_storage.search("nobel physics")`）、以及一次不够要连着查（Figure 6b 的 `archival_storage.search("nobel physics", page=2)`；nested KV 里则是连续 search 不同的 key）。
2. **但"能不能继续找"由分页机制塑形**：论文明确说检索结果**分页返回**，目的是"prevent retrieval calls from overflowing the context window"。模型看到的是第 1 页，要下一页必须**再调一次** —— 于是「要不要继续找」被变成一个**显式决策点**，而不是一次调用里自动搜完。
3. **写的动机则来自外部**：memory pressure 告警（8.2.3）提醒模型"该往外搬了"，搬什么仍由模型定。

> **一个必须说清的边界**：*self-directed* 是**被预先教过之后**的自主，不是涌现出来的。论文把行为塑造完全压在 system instructions 上 —— 那套指导语含两部分：(1) memory 层级及各层用途的详细描述，(2) 带自然语言说明的函数 schema。也就是说，模型"知道"要自主管理记忆，是因为**人先把它写进了 prompt**。这一条对 HW1 直接有用：P12 的 `remember` / `recall` 想被真正调用，靠的也是 tool description 写得好，不是模型自觉。

#### 8.2.3 贡献三：queue manager 的「先警告、后强制」

§2.2 是工程上最可直接借用的部分，两档阈值（论文给的示例值）：

- **warning token count（~70% 窗口）**：插入系统消息告警（*memory pressure*），给模型**机会**主动把 queue 里的重要信息搬去 working context 或 archival storage。
- **flush token count（100%）**：逐出（例如 50%），并用「已有的递归摘要 + 刚被逐出的消息」生成**新的递归摘要**。被逐出者立刻不在 context 里，但**永久留在 recall storage，可经函数读回**。

关键设计不是「满了就丢」，而是**把换出让渡成模型的选择题**，harness 只在模型不作为时兜底。注意这里的摘要机制**就是 compaction**（见 8.3），区别在于 MemGPT 同时保留了可读回的原文。

#### 8.2.4 贡献四：function chaining + 事件驱动控制流

§2.4。事件是 LLM 推理的触发器，四类：用户消息、系统消息（容量告警）、用户交互（登录、文档上传完）、**定时事件（可无人干预地自己跑）**。

跨轮的关键是函数可带 `request_heartbeat=true`：带了就在函数执行完后**立刻把控制权交回 processor**（而不是还给用户），于是能连着调好几个函数；不带（yield）就停下等下一个外部事件。**多跳检索在机制上就靠这个接起来** —— 没有它，「无限 context」只能做单次召回。

#### 8.2.5 贡献五：两个对话任务 + 一个多跳检索任务

论文自己的数法要分清：§3 开头说 *"introduce **two new dialogue tasks**"* —— 指 **DMR** 和 **conversation opener**；nested KV 是 §3.2.2 **另外**提的（*"We also propose a new nested key-value retrieval task"*）。所以是 3 个，不是 2 个。

- **DMR（Deep Memory Retrieval）**：在 MSC（Multi-Session Chat）上加 session 6 问一对 Q-A，测**一致性**。
- **Conversation opener task**：拿生成的开场白和**人类写的**比，测 **engagement**。
- **Nested KV retrieval**：在已有合成 KV 任务上加嵌套（0–4 层，30 种排列），测**多跳跨源 collating**。
- 公开发布：增强版 MSC、nested KV 数据集、**20M 篇 Wikipedia 文章的 embeddings**。

#### 8.2.6 实验证据

| 任务 | 固定 context 基线 | + MemGPT |
|---|---|---|
| **DMR 准确率**（ROUGE-L） | GPT-4 **32.1%**（0.296）· GPT-4 Turbo 35.3%（0.359）· GPT-3.5 38.7%（0.394） | **92.5%**（0.814）· **93.4%**（0.827）· 66.9%（0.629） |
| **Opener SIM-1**（人类 0.800） | — | GPT-4 **0.868** |
| **Opener SIM-H**（人类 1.000） | — | GPT-4 0.773（论文措辞「偶尔超过人类」） |
| **Doc QA** | 被 retriever 上限锁死：gold 文档没被检索进前 K 就**永远看不到** | 能反复分页查询，**性能不随文档数下降** |
| **Nested KV** | GPT-3.5 **1 层就归零**；GPT-4 / GPT-4 Turbo 3 层归零 | GPT-4 版**不受嵌套层数影响** |

两个反直觉点要单独标：

1. **DMR 基线里 GPT-3.5（38.7%）高于 GPT-4（32.1%）** —— 不是能力排序。基线的设定是「能看到过去五轮对话的**有损摘要**」，而 MemGPT 能看到**完整历史**但必须靠分页查询取回。所以这组数字同时说明了两件事：有损摘要会压掉答案，而完整历史只有配上检索才有用。
2. **Doc QA 上 MemGPT + GPT-3.5 明显退化**，论文归因于 function calling 能力不足 —— 整套系统的上限**受底层模型工具调用能力约束**，不是架构本身保证的。

#### 8.2.7 边界与失败模式

- **谁发起**：模型自己（8.2.2），但能力**受底层模型 function calling 限制**（GPT-3.5 上退化）。
- **何时换**：两档 token 阈值 + memory pressure 告警（8.2.3），**不是外部固定截断**。
- **换了什么**：queue 逐出者进 recall（永久）；working context / archival 的写入由模型决定。
- **一致性问题从哪来**：working context 是**可写块**，模型能改写历史（Figure 4 的「男朋友→前男友」）。这既是长期记忆的能力来源，也是**幻觉/错误固化进持久记忆**的入口。
- **两个已承认的弱点**：检索质量仍受 embedding 相似度限制（论文观察 gold 文档**常不在前十几条**）；何时停止分页由模型自行判断，实测**会没穷尽 retriever 结果就停**。

#### 8.2.8 换入换出路径图（10/14 产出）

先立一条判据，否则整张图会读错：**MemGPT 的「换出」和「写入记忆」不是同一件事。** 论文里真正**离开** main context 的动作只有一个 —— queue 的强制逐出，而它**不产生新数据**；模型主动做的那些（写 working context、写 archival、读回）**都是新建数据**。

```text
换出 / 写入（产生新数据，或从窗口里消失）

  ①  queue ──自动·每条即写──▶  recall storage        Queue Manager 干，模型不参与
  ②  queue ──告警后·模型决定─▶  working context       函数 append / replace，主存内部
  ③  queue ──告警后·模型决定─▶  archival storage      函数写入，长文本下放到磁盘
  ④  queue ──100% 强制·原地──▶ （无去向）              Queue Manager 干；新递归摘要回队首

换入（不搬进 main context 就等于不存在）

  ⑤  recall   ──模型调 search──▶  queue 队尾          Queue Manager 负责追加
  ⑥  archival ──模型调 search──▶  上下文              函数直接返回，可分页
```

**照 Figure 3 的箭头读**（已逐页核对原图，非抽字猜测）：橙 = Function Executor → Working Context；紫/青 = Queue Manager → FIFO Queue；蓝粗 = Queue Manager → Recall；绿双头 = Archival ↔ Function Executor。**没有一根箭头是模型直连 queue 或 recall 的。**

| # | 路径 | 谁发起 | 谁执行 | 触发条件 | 论文里的原样 |
|---|---|---|---|---|---|
| ① | FIFO queue → recall | **Queue Manager**（自动） | Queue Manager | 每条新消息到达即写，无阈值 | "writes both the incoming message and the generated LLM output to recall storage" |
| ② | FIFO queue → working context | **模型** | Function Executor | memory pressure 告警（~70%）之后 | Figure 1：`working_context.append("Birthday is February 7")` |
| ③ | FIFO queue → archival | **模型** | Function Executor | 同一次告警，模型自己选去哪 | §2.2："to working context **or** archival storage" |
| ④ | 原地逐出 + 摘要滚动 | **Queue Manager**（强制） | Queue Manager | flush token count 100% | 逐出约 50%；"generates a new recursive summary using the existing recursive summary and evicted messages" |
| ⑤ | recall → queue 队尾 | **模型** | Queue Manager | 模型调 `recall_storage.search(...)` | Figure 2：`recall_storage.search('six flags')` |
| ⑥ | archival → 上下文 | **模型** | Function Executor | 模型调 `archival_storage.search(...)` | Figure 6：`archival_storage.search("nobel physics", page=2)` |

三处容易画错：

1. **④ 的关键：逐出的消息不需要"搬"。** recall 里那份是 ① 早就写好的，flush 只是**从窗口里拿掉**，外加用「旧摘要 ⊕ 被逐出消息」生成一条新摘要放回 index 0。所以一次 flush 的净产出只有一件东西 —— **新递归摘要**。这也解释了 MemGPT 为什么敢一次砍掉 50%：它没有丢数据，只是不放在窗口里了。②③ 是**模型抢救**（有告警才有动机），④ 是**harness 强制** —— 模型什么都不做，逐出照样发生。
2. **② 是主存内部横向移动，不是换出。** working context 本身就在 main context 里，这一步是把**易失流水蒸馏成常驻事实**，动的是"可写块"，不是层级；③ 才是真的往下走一层。
3. **⑤ 和 ⑥ 的落点不同。** archival 的结果走通用函数返回路径（成为 queue 里的一对「调用输入 / 调用输出」）；recall 的结果则由 Queue Manager **专门"重新插入"到队尾** —— 论文为它单写了一句 "the queue manager appends them to the back of the queue to reinsert them into the LLM's context window"。

> **分页是结果自带的分页，不是检索器的事。** Figure 2 的返回块直接写着 `Showing 3 of 3 results (page 1/1)` —— 模型看到的是第几页/共几页，要下一页**必须再调一次**，于是「要不要继续找」成为显式决策点（也是论文自认的弱点：实测会没穷尽就停）。
>
> **一处已核实的原文措辞瑕疵**：§2.2 写 "the evicted messages are no longer in-context **and immediately viewable** to the LLM, however they are stored indefinitely in recall storage"。三个独立来源（pdftotext 两种模式 + ar5iv 的 HTML 渲染）字形一致，所以是论文自己笔误 —— 按后半句 `however` 读，原意只能是**不再可见**。引用时以 `however` 那句为准。

这条路径图也是 8.4 里 HW1 P12 那条的机制基础：**「recall 永远要能工作」不是风格偏好，而是 ⑤ 是 prompt 里没有那个事实时唯一的路**。

#### 8.2.9 四个组件：谁管什么（10/15 补）

8.2.1 讲的是**层级**（哪些层、什么权限），8.2.3 / 8.2.4 分别讲了 QM 的阈值和 function chaining。这一节换一个切法，只看 Figure 3 下半部分的四个方框 —— 它们在图上分属**上下文的两端**：Queue Manager 贴着 FIFO queue 与 Recall，Function Executor 贴着 Working Context 与 Archival。判据仍是那一条：**这一步是谁发起的。**

**Queue Manager（系统的自动侧）**

1. **管两处的东西**："The queue manager manages messages in **recall storage and the FIFO queue**." —— 它是这两处**唯一的写者**。
2. **收消息 → 入队 → 拼 prompt → 触发推理**："When a new message is received by the system, the queue manager appends the incoming messages to the FIFO queue, concatenates the prompt tokens and **triggers the LLM inference**."
3. **自动记账**：把「收到的那条消息」和「模型刚生成的输出」**一对**都写进 recall —— "writes **both** the incoming message and the generated LLM output to recall storage"，不问模型。
4. **回填**：recall 的消息被函数取回时，"the queue manager appends them to **the back of the queue** to reinsert them into the LLM's context window."
5. **容量控制**：~70% 插 memory pressure 告警、100% 逐出（例 50%）并生成新递归摘要（细节见 8.2.3）。
6. **逐出者不丢**："stored **indefinitely** in recall storage and readable via MemGPT function calls."

一句话：QM 做的一切 —— 记账、回填、告警、逐出 —— **都不需要模型同意**，模型唯一能做的是**在告警窗口里抢救**。

**Function Executor（模型的侧）**

1. **处理 completion tokens** —— 标题原文就是 "Function executor (handling of completion tokens)"。
2. **解析 + 校验 + 执行**："This output string is **parsed** by MemGPT to ensure correctness, and **if the parser validates the function arguments the function is executed**." 校验不过就不执行。
3. **把结果（含错误）喂回**："The results, including any **runtime errors** that occur (e.g. trying to add to main context when it is already at maximum capacity), are then **fed back to the processor**."
4. **模型改写记忆的唯一通道**：模型的写面（working context、archival）都是 "Write via Functions"，没有函数调用就**对持久记忆无能为力**。
5. **控制流开关**：带 `request_heartbeat=true` → 输出加进 main context 且**立即把控制权交回 processor**；不带（yield）→ **不跑 processor，直到下一个外部事件**（见 8.2.4）。
6. **闭环的价值**："This feedback loop enables the system to **learn from its actions and adjust its behavior** accordingly."

**两者的关系**

| | Queue Manager | Function Executor |
|---|---|---|
| 管哪一侧 | **prompt tokens 侧**（入口 / 容量） | **completion tokens 侧**（出口 / 动作） |
| 谁来触发 | **系统自动**：每条消息、每个阈值 | **模型**：模型不产出函数调用就无事可做 |
| 能写哪里 | **FIFO queue + recall storage** | **working context + archival storage**（结果另落进 queue） |
| 阈值 | 70% 告警 / 100% 逐出，**唯一掌握「何时清窗」的角色** | 无阈值；只按 heartbeat 决定「接着跑还是停」 |
| 和模型的关系 | 模型**看不见 QM**，只看得到它插的告警和它维护的 queue | 模型**唯一的手** |

1. **一条流水线的两头**：QM 拼好 prompt → 触发推理 → 输出进 Output Buffer → **FE 解析执行**。QM 发车，FE 落站。
2. **写面严格不重叠**：Figure 3 里 "Write via Queue Manager" 只标在 queue 和 recall 上，"Write via Functions" 只标在 working context 和 archival 上，**没有任何一个框能被两者同时写**。这是整套设计里最干净的一条约束。
3. **§2.3 的「数据移动由函数调用完成」与 §2.2 的 QM 自动记账不矛盾**，因为分工正是：**自动的搬（消息 → recall、recall → 队尾）归 QM；模型决定的搬（读写 working context / archival）归 FE**。「谁发起」这把刀能把两条机制切干净。

**Recall Storage 与 Archival Storage**

| | Recall Storage | Archival Storage |
|---|---|---|
| 是什么 | **消息数据库**（the MemGPT message database） | "a read/write database storing **arbitrary length text objects**" |
| 存什么 | **逐字对话流水**：用户消息 + 模型输出，带日期 | 模型主动写入的任意文本；doc QA 里是**整个 20M Wikipedia 文档集** |
| 谁写 | **只有 Queue Manager** | **模型**（经函数） |
| 谁读 | 模型（经函数） | 模型（经函数） |
| 检索方式 | 论文**只给了 Figure 2 的返回样例**（带日期列表 + `page 1/1`），**没写机制** | 论文写明了：向量检索（ada-002 余弦相似度），PostgreSQL + pgvector + **HNSW**，subsecond，**分页返回** |
| 生命周期 | 永久（stored indefinitely） | 永久 |
| 角色 | **被动账本**：发生过什么 | **主动仓库**：我决定要长期记住什么 |

1. **同属 external context，是姊妹不是上下级。** 论文的一级二分是 main context ↔ external context，而 Figure 3 的 caption 直接把 external context 定义成 "the archival and recall storage databases" —— 两个库并排，没有谁在谁之上。
2. **区别不在「层级」，在两件事：存什么 + 谁能写。** recall 存**系统自动记下的对话**、模型只能读；archival 存**模型主动挑的文本**、模型能读能写。一个是被动**记录**，一个是主动**决策**。
3. **recall 是唯一不可改的库**（只增），而 working context 是**可改写块**（Figure 4 把 "Boyfriend" 改成 "Ex-boyfriend"）、archival 模型也能写。**推论（我的判断，非论文原话）**：Figure 4 那次 replace 之后，working context 说「前男友」，而 recall 里那条原始消息 "fun my bf james baked me a birthday cake" **仍是旧版本** —— 同一个 agent 同时持有两份互相矛盾的事实。8.2.7 记的「一致性问题的入口」，根因就在这里：**账本不可改，而可写块可改**。
4. **两者的「检索质量」不在一个成熟度上。** archival 有明确索引（HNSW），且论文自认的弱点是 gold 文档**常不在前十几条**；recall 的检索机制论文**没交代**，只说可经函数读回 —— 所以「recall 检索准不准」在论文里**没有依据**，别替它假设成向量检索。

> **对 HW1 P12 的接口提示**：handout 把记忆做成**工具**（`remember(fact)` / `recall(query)`），等于选了 **FE 式** —— 由**模型自己**决定何时写入。而 Mem0 那一侧（8.3）是 **QM 式**：harness 在每对新消息到达后自动抽取出库，模型不参与。**两种都合规，区别只在「谁发起写」**，所以这是本题里一个可以自己选、但要说得出理由的设计决策位。

### 8.3 四路对照（本周完成标准 2）

#### 机制

| | 状态在哪 | 谁触发写 | 谁触发读 / 换入 | 是否改写已有内容 | 持久性 |
|---|---|---|---|---|---|
| **compaction** | 只剩 context 里的摘要；原文按 transcript 留在外部，但**模型看不到** | harness（token 预算到顶） | **没有读回路径** | **是，且不可逆** —— 用摘要替换原文 | 摘要随 session 消失；被压掉的原文不可召回 |
| **MemGPT** | main context 三层（system instructions 只读 / working context 可写 / FIFO queue）+ recall + archival | **模型自己**（function call）。唯一例外：queue 逐出由 queue manager 做，且**先插告警** | 模型自己（分页查询） | **可以** —— working context 是读写块，能 replace 已有事实 | recall / archival **跨 session 永久**；main context 随窗口走 |
| **RLM** | 长输入作为 **REPL 变量**（symbolic handle），根窗口只放 metadata + 问题 | **无「写入记忆」这一步** —— 是**外置**，不是摘要 | 模型**写代码**去切片 / 递归调用子 LM | 不改输入本身，改的是**访问路径** | 持久 REPL + 文件系统；跨 session 记忆不是它的命题 |
| **Mem0** | 外部记忆库：自然语言事实条目；图版是实体-关系三元组 | **harness 的后台 pipeline**（每对新消息触发 extraction + update phase），模型**不参与**写入决策 | 检索（相似度检索 + 图） | **是，而且是主动对账** —— ADD / UPDATE / DELETE / NOOP，由 LLM update resolver 判定，矛盾的旧记忆被标为 obsolete | 外部库持久（图版用 Neo4j） |

#### 失败模式与本周用途

| | 主要失败模式 | 本周用途 |
|---|---|---|
| **compaction** | **重复压缩漂移** `ŝ_{k+1} = C(ŝ_k ⊕ R_k)`（11-768 L03 p50）；赌「早期细节可忘」，而 RLM 拒赌这个前提 | **HW1 Problem 11**（8 分；deterministic 用 4,000 token 预算，`sim_eval` 用 16,000） |
| **MemGPT** | 受底层模型 function calling 能力限制；检索仍受 embedding 相似度限制；停止分页由模型自判，**会没穷尽就停** | **HW1 Problem 12** 的最小化形状（见 8.4）；`recall` 就是它的分页查询 |
| **RLM** | 靠生成代码的执行反馈迭代，代码写错要靠执行错误恢复；不解决「跨会话记住用户」 | 对照项，**不实现**。别把 RLM 当 memory（见 8.5） |
| **Mem0** | 写入质量取决于抽取/对账那一次 LLM 判断（误删、误并）；图版更重、要额外存储 | 周五扫读。生产落地视角：LOCOMO 上比全 context 方案 **p95 延迟低 91%、token 省 >90%** |

> **分界一句话**：compaction 和 Mem0 都**改**已有状态（一个压掉、一个对账删改），MemGPT **不改、只是搬**，RLM **不搬、只换访问方式**。四者里只有 MemGPT 和 RLM 把「读什么」的决定权交给模型本人；compaction 由预算触发，Mem0 由消息到达触发。

### 8.4 和 HW1 的映射

- **Problem 11（compaction）** 的规定动作：`count_message_tokens(messages) <= config.context_budget` 对**每一次**模型调用都成立；预算要破了就把对话的**较短版本**发给模型。**「Compaction changes only what you send to the model」** —— transcript 仍保留每个事件，且当前用户消息必须在每次调用里。摘要**必须由 `config.aux_lm` 产出**。两条硬要求：预算永远成立；**用户声明的约束在被压掉后仍可用**。腾挪顺序参考：先丢旧 tool results，不够再付费写摘要。
- **Problem 12（memory）** 的规定动作：`remember(fact)` / `recall(query)` 两个工具 + 磁盘上的 store。**可以整体加载进 prompt 拿满分** —— handout 明确说「Loading the whole store into the prompt at the start of every session is an acceptable policy and gets full credit」，但那正是 MemGPT **反对**的那一端（Letta 路线才是「小块常驻 prompt + 工具检索」）。**所以这是一个可以自己选的设计决策位**：省事的做法和 MemGPT 的做法都合规，但要能说出为什么。
- **`recall` 永远要能工作**：handout 的理由是「它是 prompt 里没有那个事实时**唯一**的路径」—— 这和 MemGPT 的换入逻辑同构。
- **Problem 7 的 `agent_loop` 与 memory 的关系**：compaction / memory 是 ReAct loop 的**状态管理扩展**，不是第六种 workflow（§7 已记）。三者的接口位置：loop 决定**何时**；compaction 决定**丢什么**；memory 决定**留什么**。

### 8.5 三处容易混

1. **「memory」不能一锅称。** 本节的四种东西状态位置完全不同：compaction 的状态在**摘要里**；MemGPT 在**分层存储 + 分页**；RLM 在**REPL 变量**；Mem0 在**外部库**。凡是把 RLM 或普通 RAG 叫「长期记忆」的说法，都在混这两件事。
2. **MemGPT 的 queue 逐出 ≠ compaction。** 机制上确实是摘要（同一件事），但 MemGPT 把被逐出的原文**留在了 recall storage 且可读回**，compaction 没有读回路径。这是「分页」和「丢弃」的分界，也是 8.3 里 `是否改写已有内容` 那一列真正想说的。
3. **MemGPT 名字里的「OS」是类比**，不是真的进程调度 —— 别顺着读到调度器 / 页表 / TLB 上去。

## 9. HW1 决策日志：Priority 与 BM25

记录日期：2026-10-14。对应实现位于 `cs329z_hw1/pipelines/priority.py`、`cs329z_hw1/pipelines/bm25.py`，`adapters.py` 只保留薄封装。

### 9.1 Problem 1：Priority prompt 与输出边界

- **一次调用、两条消息**：system prompt 固定分类规则和输出协议；user message 只放邮件的 date / from / to / subject / body。稳定 system prefix 也便于 provider prompt cache 复用。
- **判定轴不是措辞，而是「收件人责任 × 时间压力」**：只有既要求收件人行动（或报告其负责的 live problem），又要求当天、下一个工作日或两工作日内处理，才是 `urgent`。无近期截止的定向工作 / 私人邮件是 `normal`；广告、群发和无需行动的自动通知是 `ignore`。
- **输出提示选择两行文本**：`CATEGORY: ...` + `REASON: ...`。课程 LM 只有普通 chat completion，没有 structured-output API；因此 prompt 负责提高格式遵从率，Python parser 负责最终契约。
- **宽进严出**：解析器依次接受 JSON 字段、`CATEGORY:` / `LABEL:` / `PRIORITY:` 字段和普通文本中的独立 label；对外只可能返回 `urgent | normal | ignore | unknown`，并保证 `reason` 非空。回复完全没有 label 时返回 `unknown`，不根据邮件自行补猜。
- **失败策略**：模型异常或截断不重试，避免违反“一次 LLM 调用”；若异常携带完整 partial text 则仍尝试解析，否则回退 `unknown`。已知边界是回复同时罗列多个类别时取第一个；deterministic tests 只要求契约稳定，真实准确率仍需 live test 验证。

### 9.2 Problem 3：BM25 索引与排序选择

- **索引选择**：单遍构建倒排表 `term -> [(doc_id, tf)]`，并保存每篇文档长度、文档总数 `N` 和 `avgdl`。空文档仍计入 `N` 和平均长度，`doc_id` 始终等于输入列表位置。
- **分词选择**：文档和 query 都只用课程提供的 `tokenize()`；query 经 `set` 去重，所以重复 query term 只计一次。
- **计分选择**：严格使用 handout 的 `k1=1.5`、`b=0.75` 与正值 Lucene IDF：`ln((N-n_t+0.5)/(n_t+0.5)+1)`。一个文档的总分是各匹配 query term 贡献之和。
- **候选边界**：查询只遍历 query term 的 postings；没有任何共同 term 的文档不会进入 `scores`，因此未知词、空 query 和空语料均返回空列表。这是稀有词查询能避开全库扫描的关键。
- **排序选择**：主键为 BM25 score 降序，次键为 `doc_id` 升序，保证 tie 可复现。候选数不超过 `k` 时全排序；否则用 `heapq.nsmallest(k, key=(-score, doc_id))` 选 top-k，避免对全部候选做完整排序。
- **已知检索边界**：这是词法检索，精确实体、项目名和错误码占优，但同义改写、拼写变化和只存在语义关联的邮件可能漏召回；后续 `email_qa` 应通过多跳改写 query 缓解，不能在 BM25 内偷偷加入 LLM 或稠密检索。

### 9.3 测试证据

命令：`uv run pytest tests/test_priority.py tests/test_bm25.py`（受限环境使用 `UV_CACHE_DIR=/private/tmp/cs329z-uv-cache`）。结果：**43 passed，1 deselected**；deselected 项是 Priority live test。

BM25 完整 deterministic 结果：**18 passed**；26,278 封邮件索引构建 **1.8 s**（限制 15 s），17 个 query 平均 **4.8 ms**（限制 20 ms），mean recall@10 **1.000**（要求至少 0.90）。这些数字是本机单次运行结果，不作为跨机器固定基准。

## 10. 一句话结论

ReAct 的贡献不是发明一种新的模型，而是证明了一个简单的 prompt / scaffold：让同一个 LLM 在**语言推理、外部行动、环境观察**之间循环，可以比单独 CoT 或 Act-only 更 grounded、更可解释，并在多种任务上取得更好的 few-shot 效果。五种 workflow 则是更偏工程控制流的组合模式；当下一步可预先编码时用 workflow，当下一步必须依赖环境反馈和动态计划时才需要 ReAct。
