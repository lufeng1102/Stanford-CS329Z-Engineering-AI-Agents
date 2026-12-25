# Week 2 · LLMs for Builders

> 课：Mon Sep 28 · LLMs for Builders  
> Slides：[lecture02.pdf](../../slides/lecture02.pdf)（176 页；2026-09-29 从当时的 Drive 落下，10/2 起官网改挂 Stanford 直链；内容未变）  
> 阅读：Schluntz & Zhang [Building Effective Agents](../blogs/w2-anthropic-building-effective-agents.md)（主）；Rajasekaran et al. [Effective Context Engineering](../blogs/w2-anthropic-effective-context-engineering.md)（补充，周二）  
> 笔记：2026-09-28 五种 workflow；2026-09-29 context 怎么裁、压、不丢；同日对照 L2 slides（**粗看完**）。  
> 对照：Week 1 [w1-foundations-landscape.md](w1-foundations-landscape.md) 已把 Workflow vs Agent 钉死——控制逻辑写在代码里，还是让 LLM 自己开工具。Long-horizon 那条挑战这页给工程手段。

课表这周是 LLMs for Builders。Slides 现走 Stanford 直链，`static/slides/` 与旧 Drive 均已废；本地文件和新 host 逐字节相同。两篇 Anthropic 仍是阅读主材料；slides 把同一把尺子接到训练 / 推理设计决策上。上一篇说 **先找最简单能用的，复杂度只在需要时加**；这一篇说 **有效不是塞更多，是找最小高信号 token 集合**。

---

## 先分清：workflow 不是 agent

Anthropic 把两者都叫 **agentic systems**，但架构上切开：

| | Workflow | Agent |
|---|---|---|
| 谁决定下一步 | 预写死的代码路径 | LLM 动态决定过程和工具 |
| 适合 | 任务能拆清、要可预测 | 步数事先不知道、要灵活 |
| 代价 | 延迟/成本换准确 | 延迟/成本换覆盖面；必须信它的决策 |
| 实现 | 几行 API 调用就能拼 | 也只是「LLM + 工具 + 环境反馈」的循环 |

很多应用 **单次 LLM 调用 + 检索 + in-context 例子就够**。不要默认上 agent。框架（Agent SDK、Strands、Rivet、Vellum）能省样板，但会挡住 prompt / response，调试变难，也诱人加复杂度。课上 HW1 精神一致：**不用框架、只用 chat completion。**

积木是 **augmented LLM**：检索、工具、记忆。后面五种 workflow 都假定每次调用已经能用这些增强。MCP 是工具接口的一种做法，不是第五种模式。

五种模式是 **从简单到复杂的 workflow**，还没走到自主 agent。Agent 是第六档：LLM 在环境反馈里自己转圈，适合步数无法硬编码的开放问题。

Week 1 slides 说 Week 4 会收成「五种可组合 workflow」。Anthropic 这篇已经把那张表写出来了。Ng 的 Reflection / Tool Use / Planning / Multi-agent 是能力零件；这里是 **怎么把零件焊成固定路径**。

---

## 1. 提示词链（Prompt Chaining）

任务拆成**固定顺序**的步骤。前一步输出是后一步输入。中间可加程序化 **gate**（校验没过就停，不要把垃圾传下去）。

**何时用**：任务能干净地切成固定子任务。用延迟换准确——每一步对模型都更简单。

**例子**

- 先写营销文案，再翻译。
- 先写提纲 → 检查提纲是否达标 → 再按提纲成文。

**和 Week 1 的关系**：这是最像「控制逻辑写在 Python 里」的模式。gate 就是 BAIR 说的「系统能过滤、能核事实」。

**别做成**：把本该一次完成的短任务硬拆成五跳，只为「看起来像 pipeline」。

---

## 2. 路由（Routing）

先把输入**分类**，再送到专门的下游流程或不同模型。分类可以用 LLM，也可以用传统分类器——只要分类够准。

**何时用**：输入有清楚的类别，各类最好分开优化。没有路由时，为 A 类调优会伤 B 类。

**例子**

- 客服：一般问题 / 退款 / 技术支持，走不同 prompt 和工具。
- 简单、常见的走小模型（Haiku），难的、少见的走强模型（Sonnet）。为的是 **performance / 成本**，不是为了「多模型好看」。

**和后面课程的关系**：这就是 `cost-per-verified-outcome` 的第一刀——不是再降 $/M，是把简单题分走。The Batch 的 Jev、Devin Fusion 是这条线的生产版。HW1 的邮件档案也可以先路由：日程 / 附件 / 闲聊不要同一条 RAG。

**别做成**：分类本身比下游还贵、还错。路由失败，后面全错。

---

## 3. 并行化（Parallelization）

同一任务上同时跑多个 LLM，结果用代码汇总。两种：

### 分段（Sectioning）

切成**互不影响**的子任务一起跑。

- 一边生成内容，一边做安全审查。审查不要塞进同一轮生成——专注意愿更干净。
- 自动评测：每次调用只评一个维度。

### 投票（Voting）

同一任务跑多次，要多样性，再投票 / 设阈值。

- 几份不同 prompt 查同一段代码有没有漏洞。
- 内容是否不当：多 prompt、不同阈值，权衡假阳/假阴。

**何时用**：子任务真能并行（换速度），或需要多视角才有信心（换准确）。复杂任务里，让每次调用只盯一件事，通常比一次塞所有约束更好。

**和 Week 1 的关系**：投票 ≈ Self-Consistency / CoT@32。分段 ≈ 系统层的 guardrail，不是模型对齐。

**别做成**：子任务其实互相依赖还硬并行；或投票三次只是同一 prompt 的温度噪声，没有真多样性。

---

## 4. 编排器–工作者（Orchestrator–Workers）

中央 LLM **动态**拆任务，分给多个 worker，再汇总。拓扑上像并行，关键差别：**子任务不是预先固定的**，由编排器看这一次输入才决定。

**何时用**：事先不知道要改几个文件、要搜几个源。编码里「这次要动哪些文件」取决于任务本身。

**例子**

- 一次改多个文件的 coding agent。
- 多源搜集再综合的搜索。

**和 Week 1 / Ng 的关系**：这是 Multi-agent / Magentic-One orchestrator 的 workflow 版。控制权已经部分交给 LLM（谁拆、拆成什么），但汇总和停止仍可写在代码里。再往前一步、连「要不要拆」都让模型在环境里自己转，就变成 agent。

**别做成**：子任务其实固定（永远三步：检索、写、查）却上编排器——那是链，不必动态拆。也不要和「多个平等 agent 互辩」混：这里有明确的中央编排。

---

## 5. 评估器–优化器（Evaluator–Optimizer）

一个模型生成，另一个模型按标准给反馈，**循环迭代**。

**何时用**：有明确评估标准，且迭代能测得出变好。两个信号：

1. 人把反馈说清楚之后，输出确实会改进；
2. LLM 也能给出这种反馈。

像人写完再改稿。

**例子**

- 文学翻译：第一稿抓不住的细微处，评估器能指出。
- 深度搜索：评估器决定还要不要再搜一轮。

**和 Week 1 / Ng 的关系**：这是 Reflection / Reflexion 的 workflow 版。失败轨迹变成下一轮的 hint。和投票不同：投票是并行多样；这里是串行改进。

**别做成**：没有可操作的评估标准，两个模型互相吹或互相否。循环必须有停止条件（最大轮数、分数阈值），否则是烧 token 的死循环。

---

## 一张表：怎么选

从简单往复杂走。能用左边的，不用右边的。

| 模式 | 步骤事先知道？ | 谁拆任务 | 主要换什么 | 典型钉 |
|---|---|---|---|---|
| 单次 LLM + 检索 | 一步 | 人 | — | 多数应用的起点 |
| Prompt chaining | 是，固定顺序 | 代码 | 延迟 → 准确 | 文案再翻译；提纲过门再成文 |
| Routing | 是，按类 | 分类器 / LLM | 成本 / 专精 | 简单→Haiku，难→Sonnet |
| Parallel · 分段 | 是，彼此独立 | 代码 | 速度；注意力 | 生成 ∥ 安全审查 |
| Parallel · 投票 | 是，同一题多次 | 代码 | 信心 | 漏洞审查、不当内容 |
| Orchestrator–workers | **否** | 中央 LLM | 覆盖未知子任务 | 跨文件改代码 |
| Evaluator–optimizer | 循环次数未知 | 评估 LLM | 可测的质量 | 翻译、深搜 |
| Agent loop | 完全开放 | 执行 LLM 自己 | 灵活；要信任 | SWE-agent；HW1 后半 |

手写代码：[../assignments/w2-workflows/](../assignments/w2-workflows/)（`python3 run_all.py`）。不是官网 HW1。

HW1 精神（即使不交）：邮件档案 **RAG → 工具 → 记忆**，不用框架。建议落地顺序：

1. 先写死一条 chain：检索 → 生成（周三起的最小 RAG）。
2. 需要分流再加 routing（日程 vs 附件）。
3. 生成和校验能分开再并行。
4. 文件集合事先不知道，再上 orchestrator。
5. 有明确「好答案」标准，再加 evaluator。
6. 最后才把控制权交给 agent loop。

---

## 和 Week 1 三层挑战怎么接

| Week 1 层 | 五种模式在哪出力 |
|---|---|
| Decomposition（系统） | 五种都是分解。差别只是「分解写在代码还是写在 LLM」。 |
| Data | 路由和评估器需要类别 / 标准；没有数据飞轮时先用程序化 gate。 |
| Evaluation | 投票和 evaluator 本身就是评测回路。没有 metric 就不要上第 5 种。 |

Compound 赢的四条（改系统比继续训、能动态、能控制、成本目标差很远）在这里都有对应：routing 管成本，gate / 审查管控制，orchestrator 管动态，chain 管「同样模型多一步就够」。

---

## Context Engineering：有效 = 最小高信号 token 集合

> Rajasekaran / Dixon / Ryan / Hadfield，Anthropic Engineering，2025。原文：[Effective Context Engineering for AI Agents](../blogs/w2-anthropic-effective-context-engineering.md)。

上一篇把「何时上 agent」钉死。这篇把 **agent 已经在转圈之后，每一轮喂什么** 钉死。

**Prompt engineering** 管怎么写系统提示。**Context engineering** 管每一轮 inference 窗口里那一堆 token 怎么配：系统指令、工具、MCP、外部数据、消息历史——agent 每转一圈都会再长出一批「可能相关」的东西，必须周期性精炼。Karpathy 的说法：从不断膨胀的可能信息宇宙里，选出要放进有限窗口的那一份。

Effective 不是塞满窗口。定义就一句：

> 找准能最大化目标输出概率的 **最小高信号 token 集合**（the smallest possible set of high-signal tokens that maximize the likelihood of a desired outcome）。

---

### 为什么必须裁：注意力预算和 context rot

Transformer 每个 token 都 attend 其他所有 token，n 个 token 就是 n² 对关系。窗口越大，成对关系被摊得越薄。训练分布里短序列更常见，长程依赖的参数也更少。位置编码插值能撑更长，但位置理解会退化。结果不是硬悬崖，是 **性能梯度**：长窗口还能干，检索精度和长程推理会掉。

Chroma 的 needle-in-a-haystack 把它叫 **context rot**：token 越多，从窗口里准确召回越差。模型像人的工作记忆，有一份 **注意力预算**——每个新 token 都在花这份预算。所以 context 是有限资源，边际回报递减。等更大窗口不能当策略：再大也有污染和相关性问题，至少在要最强 agent 表现的时候是这样。

这就是 Week 1 挑战表里那条 **Long-horizon：context 膨胀、漂移** 的机制。HAL 的 capability–reliability gap 有一半从这里来：会做，但窗口脏了就不稳。

---

### 解剖：系统提示、工具、示例都要「恰到好处」

三个组件共用同一把尺子：informative, yet tight。Minimal ≠ 短，是刚好够规定行为。

**1. 系统提示：Right altitude（恰到好处的高度）**

两个失败极端：

| 极端 | 样子 | 为什么坏 |
|---|---|---|
| 过低 | 把 if-else / 伪代码硬编码进 prompt | 脆、难维护 |
| 过高 | 笼统高维指导，假装模型和你共享语境 | 没有可执行信号 |

Goldilocks：具体到能指导行为，松到模型能用启发式自己走。做法：先用最强模型测最小 prompt，再按失败模式加指令和例子。结构用 XML 或 Markdown 切开（`<instructions>`、`## Tool guidance`、`## Output description`）。格式本身随着模型变强越来越不重要，分区还是有用。

**2. 工具：契约清晰、返回值 token 友好**

工具是 agent 向外拿 context 的接口。失败模式：工具集臃肿、功能重叠——人工程师都说不清这一步该调哪个，agent 只会更差，还浪费 token。要求：

- 每个工具职责单一、自包含、对错误鲁棒；
- 参数描述清楚，顺着模型擅长的方向写；
- **返回值高信息密度**，不要把原始 JSON / 日志整段抛回。

最小可行工具集也更好维护、更好在长对话里修剪。工具设计专文：[Writing tools for AI agents](https://www.anthropic.com/engineering/writing-tools-for-agents)。HW1 / Week 3 Tool Use 直接用这条：schema 写不清，后面全是错工具调用。

**3. 示例：canonical，不要边角料清单**

Few-shot 仍然强建议。不要把所有 edge case 塞进 prompt 当规则表。精选 **多样、典型** 的例子——对 LLM，例子是「一图胜千言」。

---

### 检索：从预加载改成按需（Just-in-time）

字段正在从「推理前用 embedding 把相关材料全捞进来」转到 **just-in-time**：agent 只拿轻量标识符（路径、查询句柄、URL），运行时用工具把真正有用的拉进窗口。

这像人：不背全书，靠文件系统、收件箱、书签按需取。Claude Code 对大数据库就是这样——写定向查询、存结果，用 `head` / `tail` 分析，从不把整表装进 context。

标识符自带元数据，本身就是信号：`tests/test_utils.py` 和 `src/core_logic/test_utils.py` 不是同一个东西。目录、命名、时间戳帮人和 agent 判断何时用。

**渐进式披露（progressive disclosure）**：每次交互长出下一层——文件大小暗示复杂度，命名暗示用途，时间戳当相关性代理。Agent 一层层拼理解，工作记忆只留必要的，笔记策略管持久化。

代价：运行时探索比预计算检索慢；工具和启发式写不好，agent 会误用工具、追死胡同、漏关键信息，反而浪费 context。没有导航能力的 JIT 比一次捞齐更差。

**混合**往往才是生产形态：一部分预先塞进去换速度，其余让模型自己探。决策边界看任务。Claude Code 自己就是混合——`CLAUDE.md` 预先进窗口，glob / grep 运行时导航，躲开过期索引和复杂语法树。法律 / 金融这类内容不太动的场景，预加载比例可以更高。模型变强之后，趋势是少人工策展、让智能模型自己行动。总建议还是那句：**do the simplest thing that works**。

和周三 RAG 的接口：Lewis 的 Retrieve→Augment→Generate 是 **pre-inference 检索**。这篇说 agent 场景要再加一层 agentic search——检索器还在，但是否捞、捞哪一块，交给工具循环。手写最小 RAG 先把预加载跑通；HW1 后半再把「邮件档案全量进窗口」改成「先列目录 / 搜关键词，再读命中的几封」。

---

### 长地平线三件套：压、记、拆

几十分钟到数小时的任务（代码库迁移、综合研究）会把窗口撑爆。三件治理手段，按任务选，不是叠满。

**压缩（Compaction）**

窗口快满时，把历史高保真总结，开新窗口接着干。Claude Code：把消息史交给模型压缩——留架构决策、未修 bug、实现细节；丢冗余工具输出。压缩后的摘要 + 最近碰过的五个文件，用户感觉连续。

艺术在 **留什么、扔什么**。压太狠，当时看着多余、后来才关键的细节会丢。调压缩 prompt 的顺序：先最大化 recall（复杂 agent trace 里相关的都抓住），再提 precision（删多余）。最轻、最安全的一刀是 **tool result clearing**——工具调过很久了，没必要再看原始返回。Claude Developer Platform 已做成功能。

适合：需要大量来回、要保住对话流的任务。

**结构化记笔记（Structured note-taking / agentic memory）**

Agent 定期把进度、状态、策略写到窗口外（`NOTES.md`、todo），之后再读回来。token 开销极小，跨几十次工具调用还能不断线。Claude Code 的 todo 就是这个。

非编码例子：Claude 玩宝可梦。没人规定记忆结构，它自己记「过去 1234 步在 Route 1 练，皮卡丘升了 8 级、目标 10 级」、画已探索地图、记对战策略。窗口重置后读自己的笔记，才能做跨小时的训练和迷宫。Sonnet 4.5 上的 memory tool（公开 beta）把这套收成基于文件的外置记忆。

适合：有清楚里程碑的迭代开发。Week 4 Memory（MemGPT / Letta）会把这一层展开——这篇已经给出最便宜的工程形态：文件系统，不是另做向量库。

**子 Agent（Sub-agent architectures）**

不要一个 agent 扛整个项目状态。主 agent 拿高维计划；子 agent 各自干净窗口里深挖（可花几万 token），只回 1,000–2,000 token 的精炼结论。搜索细节留在子窗口，主窗口不被污染。Anthropic 多 agent 研究系统靠这个，在复杂研究任务上明显高于单 agent。

适合：能并行探索、综合分析值钱的研究 / 分析。Week 5 会讲多 agent 失败模式——这里先记下收益：隔离 context，不是为了「看起来像团队」。

| 手段 | 解决什么 | 典型 |
|---|---|---|
| Compaction | 对话流要续、窗口要腾 | 长会话、Claude Code 压缩 |
| Note-taking | 里程碑、跨重置的状态 | todo、NOTES.md、宝可梦 |
| Sub-agent | 深挖会污染主窗口 | 研究、多文件探查 |

和上一节五种 workflow 的关系：Orchestrator–workers 是 **控制流** 上的拆；Sub-agent 是 **context 隔离** 上的拆。拓扑能长得很像，目的不同——一个是事先不知道子任务，一个是子任务的原始 trace 不能进主窗口。Evaluator–optimizer 的反馈如果把整段草稿反复塞回，也会 rot；压缩和笔记是给这条循环续命的。

---

### 一张图：每一轮窗口里该有什么

```
每一轮 inference 的窗口
├── 系统提示（right altitude，分区，最小但够）
├── 工具契约（少、不重叠、返回值短）
├── 少量 canonical 示例
├── 轻量标识符 + 按需拉进来的那几块
├── 压缩过的历史 / 笔记指针
└── 最近真正在用的文件或观察
        ✕ 全量语料  ✕ 过期工具原始返回  ✕ 边角规则清单
```

模型变强之后，规定性工程会变少、自主会变多。但 **把 context 当珍贵有限资源** 不会过时。

---

### 接到本周和 HW1

| 这周要做的 | 这篇改哪一刀 |
|---|---|
| 五种 workflow（已写） | 每一种都在花注意力预算。链越长、并行越多，越要裁中间结果。 |
| 周三最小 RAG | 先预加载跑通；邮件全量进窗口是反例。 |
| HW1 harness | 工具返回值截断；长跑用 todo / NOTES.md；窗口满了先清 tool result 再摘要。 |
| Week 4 Memory | 外置笔记就是最便宜的 memory。 |
| Week 5 Multi-agent | 子 agent 的正当理由是隔离 context，不是人多力量大。 |

---

## Lecture 2 slides 对照（2026-09-29）

本地：[lecture02.pdf](../../slides/lecture02.pdf)。标题 *LLMs for Builders*；Diyi Yang / Michael Ryan / John Yang。176 页，五段：What is an LM → Architecture → Training → Inference → LLMs for Agents。收口：「See you on Wednesday for RAG!」

### 这门课站在栈的哪一层

p2 把栈切成三层：CS336 造模型（pretrain / kernel / scaling laws），CS224N 改模型（finetune / LoRA / ICL / RLHF），**CS329Z 在最上：Agents / Applications / RAG / Memory / Multi-agent / Evals**。p3：仍要懂下面怎么工作，因为设计决策会变成应用约束。学习目标两句（p4）：能讲清训练和推理的核心决策；能合成这些决策如何限制应用用法。

五种 workflow **不在这套 slides 里**——那是 Anthropic 阅读。Slides 补的是「为什么这些约束存在」。

### 五段各钉什么

| 段 | 页 | 课上给 builders 的钉 |
|---|---|---|
| What is an LM | 6–23 | LM 是生成式：对 token 序列建模就能采样。解码不是永远 greedy：temperature / top-p / top-k / beam 各有代价。数学代码偏低温，创意偏多样；beam 更贵。 |
| Architecture | 24–91 | Decoder-only Transformer。Attention \(O(n^2)\) 换 \(O(1)\) 顺序步，所以能并行训、长窗口贵。Linear attention \(O(n)\)、恒定状态，但长程更弱（RULER）。实践是 **全局 softmax + linear 混用**（Kimi K3 举例）。硬窗口不是公式规定的，是位置编码训到哪。 |
| Training | 92–118 | 损失是 next-token 交叉熵。三段：Pretrain（网页抽取 / 去重 / 过滤）→ Midtrain（把目标域 math/code 混进续训）→ Posttrain（指令微调、人类偏好、**RLVR**：单测 / Lean / exact match 当可验证奖励）。Agent 专用数据：SWE-smith。人类反馈的病：不可靠、偏好不一致、谄媚、数据来源。 |
| Inference | 119–147 | Prefill 算力密集、Decode 内存密集（roofline）。投机解码；test-time scaling：CoT、推理档位（GPT-OSS low/med/high）、重复采样（LLM Monkeys）、没有 verifier 时用 Self-Consistency。 |
| LLMs for Agents | 149–173 | 结构化 I/O（共享契约，compound systems 那张图）；约束解码（SGLang FSM）；DSPy signatures；分类头 / System One；工具调用（Toolformer）。然后才是 Context Engineering。 |

p91 把架构接到 agent：窗口会极长；推理效率是系统设计；按模型强弱做 harness，而不是假设模型万能。

### Reasoning Effort：同一模型的可调 Test-time Compute

> Sebastian Raschka，[Controlling Reasoning Effort in LLMs](../blogs/w2-l2-raschka-reasoning-effort.md)，2026-07-18。

这篇文章解释的不是如何把一个基础模型训练成 Reasoning Model，而是：**同一组模型权重如何在 low / medium / high 等不同推理预算下工作**。它把影响能力的两条扩展轴分开：

- **Training-time scaling**：通过 SFT、RLVR 和蒸馏等后训练方法，让模型获得推理能力和预算控制能力。
- **Test-time scaling**：模型部署后，通过更长输出、多次采样、Self-Consistency、Self-refine 或不同 effort 档位分配计算量。

因此，`reasoning_effort=high` 不是普通 Prompt 技巧。只有模型在 post-training 阶段学过 effort 标签与对应行为之间的映射，`Reasoning: low/medium/high` 才能稳定控制推理长度和策略。

`<think>...</think>` 主要是推理轨迹的边界和控制协议，而不是能力来源。Qwen3 可以用空 think block 作为关闭 Thinking 的硬开关；GPT-OSS 把 effort 档位写进系统提示。两种方式都依赖训练时已经建立好的行为映射。

#### 两种常见训练配方

**1. Effort-conditioned RLVR**

在可验证任务奖励之外，对不同档位施加不同强度的输出长度惩罚：

\[
R(e)=R_{\text{task}}-\lambda(e)N_{\text{tokens}}
\]

- `low`：较大的 \(\lambda(e)\)，鼓励尽快完成任务；
- `medium`：保留适量推理；
- `high`：较小或没有长度惩罚，允许模型使用更多 Test-time Compute。

模型学到的不是“推理越长越好”，而是**在给定预算下最大化任务奖励**。

**2. RLVR 后再做 SFT**

先用可验证奖励训练推理能力，再把 effort 标签与不同长度、不同复杂度的目标轨迹配对做监督微调：

```text
low    → 短轨迹、快速回答
medium → 中等推理预算
high   → 更长的搜索、检查和修正
```

这一步主要负责让运行时控制标签变得可靠。

#### 不同系统的实现方式

| 系统 | Reasoning Effort 控制方式 |
|---|---|
| Inkling | 使用连续 `0–1` effort 参数，并随 effort 改变 Token 惩罚系数 |
| Kimi K3 | 正确 `+1`、错误 `0`、错误且超预算 `-1`；结合 general / agent / coding 与 high / medium / low 多教师蒸馏 |
| Nemotron | 客户端设置硬 Token 预算，到达上限后关闭 `</think>` 并要求模型输出答案 |
| Qwen3 | 使用 Thinking / Non-thinking 控制协议，包括空 think block |
| GPT-OSS | 使用系统提示中的 low / medium / high 调用训练好的推理档位 |

Nemotron 额外在 SFT 中随机截断推理轨迹，让模型学习在外部预算突然耗尽后切换到最终答案。否则简单地强制截断只会留下不完整的推理，而不一定得到可用输出。

#### 对 Agent 系统的工程含义

Reasoning Effort 应被视为**成本、延迟与质量的运行时控制旋钮**，而不是默认拉满的模型参数：

```text
判断任务难度和风险
        ↓
选择 low / medium / high
        ↓
设置软预算或硬 Token 上限
        ↓
执行并用 verifier 检查
        ↓
失败时升级 effort 或增加采样
```

一个可落地的初始策略是：

| 请求类型 | 初始档位 | 升级条件 |
|---|---|---|
| 分类、路由、格式转换 | low | Schema 校验失败或置信度低 |
| 摘要、抽取、常规问答 | medium | 关键事实缺失或引用验证失败 |
| 数学、代码、规划、复杂工具调用 | high | 再增加 Self-Consistency、Verifier 或人工审批 |

小模型使用 high effort 有时能够超过大模型的 low effort，因此模型路由不能只比较模型规模，还应联合比较：

```text
模型 × effort × rollout 数 × verifier → cost per verified outcome
```

最重要的结论是：**Reasoning Effort 是通过 RLVR、SFT 和预算控制训练出来的可调计算策略，不是让模型“更认真思考”的提示词。** 生产 Agent 应默认使用满足质量要求的最低档位，根据任务难度、风险和验证结果逐级升级。

### “改 Prompt / 改权重 / 加推理预算”选择矩阵

提升 LLM 或 Agent 效果时，最容易混淆的是三个不同干预层：

```text
Prompt / Scaffold：改变模型在做什么、看到什么、按什么流程做
Weights：改变模型本身会什么、偏好什么、默认如何行动
Inference Compute：同一个模型和 Prompt 针对当前请求多算一些
```

可以把一次调用抽象为：

\[
y=f_{\theta}(x; P, c)
\]

其中 \(\theta\) 是模型权重，\(P\) 是 Prompt、Few-shot、工具和工作流，\(c\) 是本次推理投入的 Token、采样次数、搜索深度或验证轮数。三种方案分别优化 \(P\)、\(\theta\) 和 \(c\)。

#### 三类干预对照

| 维度 | 改 Prompt / Scaffold | 改权重 | 加推理预算 |
|---|---|---|---|
| 改变对象 | 指令、Few-shot、Context、工具描述、工作流 | SFT、偏好优化、RLVR、LoRA 或全参训练 | reasoning effort、输出 Token、Best-of-N、Self-Consistency、搜索与 verifier |
| 生效时间 | 下一次调用立即生效 | 完成数据构造、训练和部署后生效 | 当前请求立即生效 |
| 是否持久 | 持久为版本化配置，但容易被运行时 Context 影响 | 持久写入模型行为 | 不持久，只增加本次请求计算 |
| 前期成本 | 低到中；自动搜索时可能较高 | 高；需要数据、训练、评测和新模型治理 | 低前期成本，高边际调用成本 |
| 单次调用成本 | 通常小幅增加；长 Prompt 会增加 Prefill | 通常不增加步骤，但模型可能更大 | 直接增加 Token、延迟、采样和 verifier 成本 |
| 最需要的信号 | 失败样例、任务说明、轨迹和 Evaluator 反馈 | 大量可复用训练样本与稳定奖励 | 当前问题的难度估计和可靠 verifier |
| 最擅长解决 | 任务定义、格式、工具选择、模块协作、检索策略 | 稳定的新技能、领域行为、风格、工具调用习惯 | 搜索、规划、数学、代码和难例上的不确定性 |
| 主要风险 | 过拟合评测集、Prompt 膨胀、跨模型失效 | 灾难性遗忘、奖励投机、训练分布偏差、回滚成本高 | 长而不对、延迟和费用失控、错误候选被错误 verifier 选中 |
| 适合的摊销方式 | 一个 Prompt 被大量请求复用 | 高频稳定任务摊销训练成本 | 只对少量困难请求动态加预算 |

#### 决策矩阵

| 观察到的问题 | 首选手段 | 原因 | 何时升级到下一层 |
|---|---|---|---|
| 输出格式、语气或边界不稳定 | 改 Prompt + 约束解码 | 属于任务契约问题，不必改变能力 | Prompt 已清晰且仍频繁失败，再考虑 SFT |
| 经常选错工具或参数 | 先改工具 Schema、示例和 Scaffold | 很多错误来自接口歧义和 Context，而非模型不会调用工具 | 大规模稳定轨迹仍显示同类错误，再做工具调用微调 |
| 少量复杂题需要更多搜索 | 动态增加推理预算 | 不值得为尾部难例重训整个模型 | High effort 仍失败且任务高频时，积累数据改权重 |
| 任务规则会频繁变化 | 改 Prompt / RAG | Prompt 和知识可以独立更新、快速回滚 | 规则稳定后再评估是否内化进权重 |
| 高频任务反复出现相同能力缺口 | 改权重 | 将重复的 Prompt 和推理成本摊入模型 | 训练收益不足时保留 Prompt 与推理时补偿 |
| 有完整轨迹和具体文字反馈 | Prompt Evolution | 可以直接诊断模块责任并生成新策略 | 候选趋于饱和且缺口稳定时蒸馏进权重 |
| 有精确 verifier，但缺少文字反馈 | 加推理预算或 RLVR | 可通过采样选择或可验证奖励利用标量信号 | 在线成本过高时，把优质轨迹蒸馏进模型 |
| 任务天然不可验证 | 改 Prompt、检索与人工标准 | 多算不一定更真，弱 Judge 还会放大错误 | 先提高评测质量，不急于扩 Compute 或训练 |

#### Compute-optimal 与 Prompt Evolution 的差异

两者都会消耗 rollout，看起来都像“多跑几次找更好的答案”，但优化目标和时间尺度不同。

| 维度 | Compute-optimal Inference | Prompt Evolution |
|---|---|---|
| 核心问题 | 当前请求应该分配多少计算，才能在预算内获得最大期望质量？ | 怎样把多次执行中的经验写回 Prompt，使后续请求持续受益？ |
| 优化变量 | 每个请求的 \(c(x)\)：effort、Token、样本数、搜索深度、验证轮数 | 可复用的 \(P\)：指令、模块 Prompt、Few-shot、工作流策略 |
| 时间尺度 | 在线、按 Query 决策 | 通常离线或周期性优化，跨 Query 积累 |
| 产物 | 当前请求的一个答案 | 新版本 Prompt 或 Agent 程序 |
| 是否产生持续学习 | 否；下一请求通常从同一配置开始 | 是；成功策略成为后续候选的祖先或新默认配置 |
| 典型信号 | 难度、置信度、候选分数、verifier 结果 | 完整执行轨迹、环境反馈、Evaluator 文本、跨样本分数 |
| 典型方法 | high effort、Best-of-N、Self-Consistency、tree search、verifier rerank | GEPA 反思变异、Pareto 选择、System-aware Merge；MIPRO 的候选搜索也属于 Prompt 优化 |
| 成本形态 | 每次困难请求重复支付 | 前期支付优化成本，之后在大量调用中摊销 |
| 主要失败 | Compute 增加但策略不变，得到“更长的错误” | 对优化集过拟合，Prompt 变长或迁移到新模型后失效 |

可以用两个不同的目标函数理解：

\[
\text{Compute-optimal:}\quad \max_{c(x)}\;\mathbb{E}[Q(y\mid x,P,\theta,c)]\quad
\text{s.t.}\quad \mathbb{E}[C(c)]\le B
\]

它在固定 Prompt 和权重下，为不同请求动态分配推理计算。

\[
\text{Prompt evolution:}\quad \max_{P}\;\mathbb{E}_{x\sim D}[Q(f_{\theta}(x;P,c))]
\]

它利用一批任务及其反馈，寻找可以在未来重复使用的 Prompt 或工作流。GEPA 进一步保留实例级 Pareto 候选，不只追逐平均分最高的单一 Prompt。详细算法见 Week 5 的 [MIPRO 与 GEPA 对照](w5-multi-agent-orchestration-scenarios.md#9-agent-工作流优化mipro-与-gepa)。

#### 两者如何组合

Prompt Evolution 与 Compute-optimal 不是替代关系。合理的生产闭环是：

```text
离线：用历史轨迹演化 Prompt / Scaffold
  ↓
上线：简单请求使用 low effort
  ↓
难度或验证失败触发更高 Compute
  ↓
记录高成本和失败轨迹
  ↓
周期性继续演化 Prompt，减少未来同类请求的推理预算
  ↓
高频、稳定的能力最终蒸馏或训练进权重
```

因此，三种手段的默认升级顺序通常是：

```text
先修 Prompt、Context、工具和 verifier
        ↓
只对困难请求增加推理预算
        ↓
把反复成功的策略沉淀为 Prompt Evolution 结果
        ↓
当任务高频、规则稳定、收益可摊销时再改权重
```

这不是绝对顺序：如果缺陷涉及安全边界、基础语言能力或模型根本不会的领域技能，仅靠 Prompt 和更多推理通常无法可靠补齐，应更早进入数据和权重层。

### Context Engineering：slides 比 Anthropic 多的三刀

窗口里有什么（p162）：系统提示、消息史、memories、工具返回、附件。为什么不能全塞：context rot（OOLONG，arXiv 2511.02817）。**没有唯一做法，HW1 自己实验**（p165）。

比阅读多出来、笔记里原先没有的：

1. **Avoid bloat**（p166）：Pi 只留 read / write / edit / bash。检索留给下一讲 RAG（p167）。
2. **Add sequentially，别打 KV cache**（p168–169）：往窗口**前面**插东西会改所有位置编码，整段 cache 作废。追加在尾部。
3. **经验评测**（p170）：改 context 要有 eval，不要凭感觉。
4. **Compaction**（p171）：窗口已经极长才压；留太多很快再压，扔太多任务断掉。和 Anthropic 的「先 recall 再 precision」同一把刀。
5. **另一条哲学：Recursive LMs**（p172–173，arXiv 2512.24601）：不把长文塞进同一窗口，让模型把 context 当外部数据递归调用自己。和 compaction 并列，不是替换。

结构化 I/O / 约束解码 / DSPy 是 Week 3 的预告，这页只记接口：agent 组件之间要有契约，输出不能是自由散文。

### Agent 相关论文怎么读（10/3 重排）

L2 页脚 22 篇不是同一优先级。若目标是 **Agent Engineering**，阅读顺序应沿着「会调用 → 跑得动 → 长程不断线 → 用执行反馈改进 → 能评测」展开：

| 顺序 | 论文 | 在 Agent 栈里钉什么 | 何时读 |
|---:|---|---|---|
| 1 | [Toolformer](../papers/01-foundations-llms/2302.04761-toolformer.pdf) | 模型侧：自监督造调用数据，学习 when / what / arguments / result | **已读**；复用 11-768 [精读](../../../CMU-11-768/readings/notes/toolformer.md) |
| 2 | [SGLang](../papers/01-foundations-llms/2312.07104-sglang.pdf) | runtime：多次生成、控制流、RadixAttention、FSM | Week 3 |
| 3 | [Recursive Language Models](../papers/01-foundations-llms/2512.24601-recursive-language-models.pdf) | context：把长输入留在窗外，程序化检查并递归调用自己 | Week 4 |
| 4 | [Execution-Grounded Automated AI Research](../papers/01-foundations-llms/2601.14525-execution-grounded-ai-research.pdf) | feedback：以真实执行结果而非“看起来合理”闭环 | 提案后 / 项目线 |
| 5 | [RULER](../papers/01-foundations-llms/2404.06654-ruler.pdf) | eval：检索、多跳、聚合；标称窗口不等于有效窗口 | Week 7，与 OOLONG 成对 |
| 6 | [OOLONG](../papers/01-foundations-llms/2511.02817-oolong.pdf) | eval：逐块判断后做全局聚合，更接近 agent 历史 | Week 7，与 RULER 成对 |
| 7 | [Large Language Monkeys](../papers/01-foundations-llms/2407.21787-large-language-monkeys.pdf) | search：多 rollout 只有在 verifier 可靠时才能持续兑现 | Week 5 |
| 8–9 | [InstructGPT](../papers/01-foundations-llms/2203.02155-instructgpt.pdf) → [DeepSeekMath](../papers/01-foundations-llms/2402.03300-deepseekmath.pdf) | training：SFT / RLHF → RLVR / GRPO | Week 5 |
| 10 | [MRKL Systems](../papers/01-foundations-llms/2205.00445-mrkl-systems.pdf) | 历史坐标：LM + router + 专用模块 | 有余量再扫 |

这张表改的是**阅读优先级**，不是论文重要性排名。Transformer、CoT、Self-Consistency、FLAN 是模型基础或历史背景；DataComp-LM、The Pile、OLMix 是数据专项；Speculative Sampling 是 serving 专项。它们仍在目录里，但不进入 Agent 主线精读队列。

### 接到本周

| slides | 这页 / 周三 |
|---|---|
| 注意力 \(O(n^2)\)、位置编码、context rot | 上面 Context Engineering 那节的机制 |
| KV cache 顺序追加 | harness 里不要把系统提示插到历史中间 |
| Pi 四工具、检索下一讲 | 最小工具集；[w2-rag.md](w2-rag.md) |
| Prefill/Decode、投机解码 | 成本/延迟课表条目的底层 |
| RLVR / SWE-smith | Week 7 数据；现在只知道 agent 训练要可验证奖励 |
| HW1 自己实验 context | 不用框架、只用 chat completion 的那条精神 |

### Further Reading / 引用（2026-09-29 落下）

p23 三篇 HTML 笔记 + 页脚 Image Credit 论文清单，都在 [CS329Z/目录.md](../../目录.md) 的 L2 表。本周原定精读仍是 RAG / ColBERT；页脚论文多数扫读，但上面的 Agent 子集已升级为跨周 P0 / P1 / P2 队列。

- Further Reading：[Labonne 解码](../blogs/w2-l2-hf-decoding-strategies.md) · [HF tokenizer](../blogs/w2-l2-hf-tokenizers.md) · [DGM intro](../blogs/w2-l2-deep-generative-models-intro.md)（\(p_{\mathrm{data}}\) → 参数族 \(\min d(p_{\mathrm{data}},p_\theta)\) → 密度 / 采样 / 特征；LM 是自回归特例）
- 接到 slides 的工程文：[Prefill/Decode](../blogs/w2-l2-prefill-decode.md) · [Raschka 推理档位](../blogs/w2-l2-raschka-reasoning-effort.md) · [Harness tax](../blogs/w2-l2-arena-harness-tax.md)（成功率 ±2–5%，成本可差 5×；Pi 四工具在帕累托前沿；官方 harness 不一定最优点） · [RLM](../blogs/w2-l2-recursive-lms.md) · [DeltaNet III](../blogs/w2-l2-deltanet-part-iii.md)

---

## 先不写进这页的

- RAG / ColBERT：已写 [w2-rag.md](w2-rag.md)；Lecture 3 slides 已落盘并完成对照。
- 自主 agent 的工具文档怎么写（Building Effective Agents 原文 Appendix 2）：等 Tool Use / MCP 那周。
- DSPy signatures / 约束解码实现：Week 3 Frameworks。
- Recursive LMs 论文：本周不精读；移入 Week 4 Agent P0，与 compaction / memory 成对读。
