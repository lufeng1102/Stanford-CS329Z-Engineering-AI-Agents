# Week 3 · Frameworks & Orchestration（L5 全讲 · 132 页）

> 课：Wed Oct 7 · *Frameworks & Orchestration*（[lecture05.pdf](../../slides/lecture05.pdf)）。**132 页 · 无 PDF 书签**（`pypdf` 读出 0 条）· Diyi Yang / Michael Ryan / John Yang。PDF 创建时间 **2026-10-08 01:50 CST** —— 和 L4 同批，**讲后才挂出、10/8 一起落盘**。
> **页码口径（与 L4 笔记不同，别互相对照）**：L5 的 slide **不印页码** —— 132 页逐页文本里**没有任何孤立数字行**（脚本扫过 0 条），页脚只有 `CS329Z: Engineering AI Agents`。所以**本笔记一律用 PDF 页**；[w3-why-tools.md](w3-why-tools.md) 用的是 slide label，两套编号不能混用。
> **132 页里 59 页是 backup**：p24–48 · p60–75 · p100–117，页脚都写 *"This is a backup slide in case we cannot do the live demo."*，**全是现场演示的代码截图**（抽不出文字，本笔记不逐页收）。**真·现场演示只有 p23 / p59 / p99 三处**。所以这一讲的实际内容约 70 页，其中**那张主轴图被重放了 5 次**（p14 / p20 / p79 / p91 / p124）。
> 材料：课表 required reading 只有 [DSPy](../papers/03-building-agents/2310.03714-dspy.pdf) 一篇（PDF 早已在本地）；deck 页脚点名的 2 篇论文 [Meta-Harness](../papers/03-building-agents/2603.28052-meta-harness.pdf) · [Shepherd](../papers/03-building-agents/2605.10913-shepherd.pdf) 与 7 篇 blog **全部已落盘**，出处表见 [目录.md](../../目录.md#lecture-5-引用来源slides-image-credit-页脚不是课表-readings)。
> 笔记：**2026-10-16 补**。L5 在 Week 3 被定为扫读级、当时没成笔记（[w3-why-tools.md](w3-why-tools.md) 766 行把 L4 写透了，**「DSPy / LangGraph / Temporal / Langfuse / LangSmith」在里面一次都没出现**）；这份是按 deck **实际内容**补的，不是照官网描述猜的。参照 [w3-why-tools.md](w3-why-tools.md) 的写法：不逐段翻译，走「问题 → 方法 → 接到本仓」。

---

## 一句话

**整讲就是一张图：control flow 归谁。**

- **三档光谱是坐标**（p14）：Model ← → Workflow/Compound AI System ← → Agent。判据只有一条 —— **控制流写在程序里，还是交给模型**。
- **Part 1 解中段**（DSPy、LangGraph）：两种把编排写进程序的抽象，**DSPy 用 signature/module，LangGraph 用 state/node/edge**。
- **Part 2 解右端**（四个开源 harness）：控制流交给模型之后，**剩下的全是 harness 的设计选择** —— 工具面、历史结构、执行环境、记忆。
- **Part 3 是横跨三档的一条横幅**（Temporal + 可观测性三家）：**不是第四档**，是叠在整个光谱之上的一层。

而这一讲真正的论点在 **p86**：同一个模型换 harness，成功率能差 **16.7 个百分点** —— **harness 不是模型的包装，是成绩的一半。**

---

## 一、这一讲在课里的位置（p4–13）

开场类比是 **「手写 backprop vs 用 PyTorch 写 backprop」**（p4）。紧接着 p5 一句把立场说死了：

> Frameworks abstract away some of the underlying system details. **In the rest of the course you must implement/understand the system details.** The goal for today is to learn the abstractions.

所以 L5 的定位是**先给图纸、后面拆机器**：今天只学抽象，目的是**把它们映回已经讲过的系统设计**（这正是三条 Learning Objectives 的第 2 条）。

三条 Learning Objectives（p6）：① 识别 agentic system engineering 里的常见框架；② **把这些框架引入的抽象，关系回本课讲过的底层系统设计**；③ 评估不同工具对 orchestration 与 reliability 的用处。

五节与时长（p7）：Engineer Agents?（10 分钟）· Workflows and Programs（**25**）· Open Source Agent Harnesses（15）· Orchestration and Telemetry（15）· Best Practices and Challenges（15）。

**三支柱**（p10–12）在这一讲反复出现：**Data**（training data / rollouts / demonstrations / human feedback）· **System or Model**（language model / compound AI system or workflow / agentic system）· **Evaluation + Metric**（pass rate / exact match / LLM judge / cost-latency）→ 合起来才是 **AI System Engineering**。p13 又把整学期 16 讲摆回这三栏。

> p2 的 Announcements 有三条当时有效的信息：**提案 due Fri 10/9 11:59pm on Gradescope**（**按组提交，别各交各的**）· Google Credits 本周五前申请 · **HW1 已发布，due Fri Oct 30 11:59pm**，原话是 *"Start early! It's a new homework and it's pretty long!"*。p8 还有一句实际的：跟随演示的 notebook **花约 $1 以内的 OpenRouter credits**。

---

## 二、主轴：Framework Landscape 三档光谱（p14–17）

这是全讲的坐标系，**每次换 Part 就重放一次**：

```text
                     ◀── Spectrum of Control Flow (Agency) ──▶

   Reliability: Temporal, …          Observability: Langfuse, mlflow, …
 ┌──────────────────────────────────────────────────────────────────────┐
 │                                                                      │
 │   ● Model              ● Workflow /              ● Agent             │
 │                         Compound AI System                           │
 │   Small part of         Logic and                Control flow        │
 │   a larger system       Orchestration            is role of the      │
 │                         Lies in the Program       AI Model           │
 │                                                                      │
 │   OpenAI API            DSPy                     SWE-agent           │
 │   Anthropic API         LangGraph                OpenHands           │
 │   LiteLLM               …                        …                   │
 │                                                                      │
 │       Part 1 ───────────────┘        Part 2                          │
 └──────────────────────────────────────────────────────────────────────┘
      Part 3 = 顶上那条横幅（跨全谱，不是第四档）
```

**三处最容易读错的地方：**

1. **判据只有一条 —— control flow 归谁。** 左端「模型只是更大系统的一小块」；中段「**编排逻辑写在程序里**」；右端「**控制流是模型的职责**」。
2. **顶上那条横幅是正交的一层，不是第四档。** 它**横跨全部三档**（画成了包住整个光谱的一个框）。这个画法是有意的：**Reliability（Temporal）和 Observability（Langfuse / mlflow）不属于任何一档，是叠在整个光谱之上的一层。**
3. **Part 1 对应中段、Part 2 对应右端、Part 3 对应横幅** —— 三个 Part 不是三个话题，是**同一张图的三块**。

**p17 回答「这些框架真有人用吗」**，用两个独立证据而不是口号：**GitHub stars**（dspy **38.5k** · langgraph **42.8k** · temporal **23.5k**）+ **招聘**（横幅 *"DSPy Developer Jobs in San Francisco"* · Indeed *"Now Hiring: 2000 LangGraph Jobs"*，`build multi-agent conversational systems leveraging LangGraph, AutoGen, CrewAI, ADK, or similar frameworks`）。

p18 的 Recap 四行是这一段的收束，**注意第 4 行**：*"Some frameworks are dedicated to improving the reliability and observability of agents."* —— 横幅那一层在这里就已经点名了。

---

## 三、Part 1 · Workflows and Programs（p22–77）

### 3.1 DSPy 的三件套（p22 一页给全定义）

| 抽象 | p22 原文定义 | 关键细节 |
|---|---|---|
| **Signatures（What）** | *Strictly define Inputs/Outputs to the Language Model.* | p26 那张截图点了动机：**`Not good that these are not following same format…`** —— 自由文本输出**格式不稳**，signature 把它变成**契约** |
| **Modules（How）** | *Compose signatures and program logic into callable functions.* | `dspy.Predict` · `dspy.ChainOfThought` · `dspy.BestOfN` · … |
| **Optimizers** | *Improve the prompts or weights of the program to maximize metrics.* | 要吃 **data + metric**；p36 那页**把三支柱图又摆了一遍** —— 就是说 optimizer 要的正是 Data 栏 + Eval 栏 |

**p51 DSPy Summary 多出一条容易被略过的：**

> DSPy has built in modules to enable agents to fulfill the signature. —— **`dspy.ReAct` · `dspy.RLM`**

也就是说 **ReAct 在 DSPy 里是一个 module，不是框架外的东西**（p49 ReAct / p50 RLM 两页）。这对 Week 4 的定位有用：**ReAct 既是"一种控制循环"，也可以是"某个框架里的一个可优化单元"**。

> ⚠️ **deck 的一处笔误**：p49（ReAct）和 p50（RLM）两页的 Image Credit **都写成 `https://arxiv.org/pdf/2210.03629`** —— RLM 那页是照抄上一页没改。**RLM 的 arXiv 号是 `2512.24601`**（本地 [2512.24601-recursive-language-models.pdf](../papers/01-foundations-llms/2512.24601-recursive-language-models.pdf)，笔记 [rlm.md](rlm.md)）。

### 3.2 LangGraph（p53–76）

p53–57 是**逐层揭示**的同一张图（每页加一层），核心就三个词：

- **State = 共享工作区** —— p53 原话 *"The State is a shared workspace for the graph. You can think of it as an object that the graph will modify."*；在 agent 形态下 **p58 注明它常常就是 message history**
- **Nodes = 读写 state 的函数**
- **Edges = 控制流**，且 *"Some Edges are Conditional"*（→ 分支 workflow）
- 每张图都必须有 **Start / End**
- p58 的 agent 形态就是：`Start → LLM ⇄ Tools → End`，State 在侧边

p76 Summary 五行 + **p77 Recap 把两者并排对照**（这一段是 L5 与 L6 的接口）：

> Workflows compose model calls, tools, and program logic into a larger AI system. Frameworks expose different abstractions: **DSPy uses signatures and modules; LangGraph uses state, nodes, and edges.** **We design the control flow and choose where the model makes decisions.** Improvement requires data and evaluation — **DSPy makes this explicit through optimizers.**

另：LangGraph 内置 `create_agent` 可以直接造 agent（p76）。

---

## 四、Part 2 · Open Source Agent Harnesses（p80–89）

### 4.1 先立定义与判据

**p80 的 harness 定义图（credit: CS329Z Lecture 1）** —— 红框内是 agent，框外是环境，两条箭头跨界：

```text
   ┌─ 红框内 = Agent（harness）──────────────────┐
   │  ┌────────────────┐  ┌──────────────┐      │
   │  │ Planning &     │  │   Memory     │      │        ┌──────────────────┐
   │  │ Reasoning      │  │              │      │        │  Environment     │
   │  └───────┬────────┘  └──────┬───────┘      │        │  (external world)│
   │          ▼                  ▼              │        │                  │
   │  ┌───────────────────────────────────┐     │ observe│  Desktop OS      │
   │  │            LLM Core               │◀────┼────────│  Web browser     │
   │  └───────────────┬───────────────────┘     │        │  Mobile apps     │
   │                  ▼                         │        │  Games           │
   │  ┌───────────────────────────────────┐     │        │  Databases, etc  │
   │  │ Tools                             │     │        │                  │
   │  │ Retrieval, Calculator, Code,      │     │        └──────────────────┘
   │  │ Search, Read/Write Memory…        │     │                 ▲
   │  └───────────────┬───────────────────┘     │                 │
   │                  ▼                         │ act             │
   │  ┌───────────────────────────────────┐     │                 │
   │  │ Agent actions: tool call,         │─────┼─────────────────┘
   │  │ interaction, response to users    │     │
   │  └───────────────────────────────────┘     │
   └────────────────────────────────────────────┘
```

**p81 给出判据**：造 agent 涉及 **tools / memory / context management / execution** 四类设计选择；不同 harness 因**任务和运行环境**做不同权衡；好的 harness 平衡 **task success / cost / latency / user control**，**而正确的平衡取决于用例**。

### 4.2 四个 harness（p82–85）—— 每个只记「它跟别人不一样的那个选择」

| Harness | 关键设计选择（原文） |
|---|---|
| **Mini SWE-Agent**（p82） | 除 **bash 外没有任何工具** · **完全线性的历史**（每步只往 messages 里 append，就这么多）· 用 `subprocess.run` 执行 —— **每个动作完全独立**，没有常驻的有状态 shell 会话 |
| **OpenHands**（p83） | **每一步存成一个 event**（磁盘上一个 JSON 文件），**发给模型的消息每步由这些 event 重建** · **持久终端**（tmux session，`cd` / 环境变量 / virtualenv 跨命令保留） · **卡住会自己停**：同一动作+同一结果**重复 4 次**就结束运行 |
| **Pi Agent**（p84） | 只有**四个工具** read / write / edit / bash，**system prompt 不到 1,000 token** · **没有权限系统**（用启动时的权限跑） · 历史是**树不是列表**（可回到早先消息再分支） · **刻意简单**：无 plan mode、无 sub-agent 工具 |
| **Open Claw**（p85） | **每 30 分钟自己醒来**（定时 heartbeat turn；不想说话就回 `NO_REPLY`） · **一个长寿 Gateway 进程**独占所有聊天频道 · **身份由 Markdown 文件构成**（`AGENTS.md` / `SOUL.md` / `IDENTITY.md` / `USER.md` / `MEMORY.md` 注入 system prompt） · **每晚 3 点**后台任务读当天笔记，把值得留的搬进 `MEMORY.md` |

**这四行就是 HW1 的设计决策位**（详见第六节）。p89 收尾三句：*There is no one way to build an agent · 这门课你会把这些设计决策挨个试一遍 · 也许你能做出下一个流行的 harness :D*

### 4.3 Harness 值多少：Terminal-Bench 2（p86）

**同一个模型，只换 harness**（Pi / Codex / Claude Code 三个 harness × 四个模型）：

| 模型 | cost per rollout | success rate |
|---|---|---|
| Claude Fable 5 | Pi **$1.08** · Codex **$0.98** · Claude Code **$1.55** | Pi 71.1% · Codex 72.2% · Claude Code **75.6%** |
| Claude Opus 4.8 | Pi **$0.76** · Codex $0.85 · Claude Code $0.90 | Pi 72.2% · Codex 72.2% · Claude Code **68.9%** |
| Claude Sonnet 4.6 | Pi $0.61 · Codex **$0.55** · Claude Code $0.67 | Pi **65.6%** · Codex 63.3% · Claude Code 62.2% |
| Claude Haiku 4.5 | Pi $0.25 · Codex **$0.21** · Claude Code $0.25 | Pi **47.8%** · Codex **31.1%** · Claude Code 41.1% |

**三处读法（这张表的价值全在这里）：**

1. **cost 和 success 是两件独立的事。** 最便宜 ≠ 最高成功率：Haiku 4.5 上 Codex 最便宜却最低分，Opus 4.8 上 Claude Code 最贵却是最低分。
2. **换 harness 的幅度可以比换模型还大。** Haiku 4.5 上 **Pi 47.8% vs Codex 31.1%，差 16.7 个百分点**；而整张表里模型之间的跨度也不过如此。
3. **没有全局最优 harness。** Pi 在三个模型上都是"便宜且不差"，但在 Fable 5 上被 Claude Code 反超（75.6%）；Codex 在 Haiku 上掉得最狠。→ **p81 那句"正确的平衡取决于用例"在这里被数据兑现。**

### 4.4 Meta-Harness：把 harness 本身当作搜索对象（p87–88）

[papers/03-building-agents/2603.28052-meta-harness.pdf](../papers/03-building-agents/2603.28052-meta-harness.pdf)（26 页，全名 *Meta-Harness: End-to-End Optimization of Model Harnesses*）。p87 是论文 Figure 2 的**搜索循环**：

```text
 文件系统（装着全部历史经验）
   │
   │ ① agent 读所有历史候选的 源码 / execution traces / scores，
   │    提出**新的 harness 代码**
   ▼
 Harness ──► Harness+LLM ──► Tasks ──► ② 在评测任务上评估
   ▲                                        │
   └── ③ 把全部日志（proposed code / reasoning traces / eval score）──┘
          存进文件系统的一个**新目录**，循环
```

**它把 4.3 那张表里的"harness 差异"从人工调参变成自动搜索** —— 而 ③ 说的"新目录"意味着**历史候选全部留着**，agent 下一步是在**全部先验经验**之上提新方案。p88 是同一篇的第二张图（本笔记未逐页核，见文末缺口）。

---

## 五、Part 3 · Orchestration and Telemetry（p92–122）

### 5.1 为什么需要（p92–93）

**p92 是 METR 的时间跨度图**（*Length of software tasks that different LLMs can complete 50% of the time*，Time Horizon 1.1）：GPT-2 ≈ **4 秒** → GPT-3 数十秒 → GPT-4 ≈ **6 分钟** → o1 ≈ **1 小时** → Claude Opus 4.6 ≈ **4 小时+** → Claude Mythos Preview ≈ **16 小时+**；图上还有一条 16 小时以上"unreliable"的阴影带。本地有对应 blog：[w3-l5-metr-time-horizons.md](../blogs/w3-l5-metr-time-horizons.md)。

p93 把论点说成三条：① **agent 跑得越来越久**（p93 特意注明"上图那个是 human-time，不是 agent 的运行时长"），**支撑它们的 infra 必须可靠**；② **日志和可观测性工具对调试有用**；③ **这些是从软件工程借来的、已经被反复教过的实践**。

### 5.2 Temporal 执行模型（p95–98）

四页逐层揭示，最终形态：

```text
   你的代码 (Client)                    Server
   ┌────────────────┐        ┌──────────────────────────────┐
   │   Workflow     │        │  Activity Queue              │
   │ （把 activity   │ ─────► │  Workflow Queue / Task Queue │
   │   串起来）      │        │  Execution History & State   │
   └───────┬────────┘        └───────────────┬──────────────┘
           │                                 │
    Activity Workers                  Storage（持久化）
    Workflow Workers
```

三个要点：**Activity = 会失败的函数单元** · **Workflow 把 activity 串起来** · **执行历史与状态由服务端持久化** —— 第三条就是 p100「Durable Workflows」的来源。

p107–111 是 **Retrying Flaky Activities**（重试），p112–117 是 **Server Based Orchestration / Server Based Timing**（重试与定时调度由服务端负责，不是你自己 `sleep`）。

### 5.3 可观测性三家（p118–121）

| 页 | 面板 | Image Credit → 本地 blog |
|---|---|---|
| p119 | **MLflow** | Databricks 的 DSPy+MLflow notebook → [w3-l5-databricks-dspy-mlflow.md](../blogs/w3-l5-databricks-dspy-mlflow.md) |
| p120 | **LangSmith** | LangChain 的 announcing 博文 → [w3-l5-langsmith-announcing.md](../blogs/w3-l5-langsmith-announcing.md) |
| p121 | **Langfuse** | langfuse.com → [w3-l5-langfuse.md](../blogs/w3-l5-langfuse.md) |

**p122 Recap 里最重的一句：**

> **Setting up evals, monitoring, durable execution, etc. is what separates building agents from engineering agents.**

—— 这也就是这门课标题里 *Engineering* 那个词的含义。

---

## 六、Part 4 · Best Practices and Challenges（p124–130）

**1. Keep it simple（p124，又把光谱图放回来）**
- **You might not always need to build an agent. Sometimes a workflow is right for the task.**
- 真要造 agent，**仔细想该给哪些工具**
- **数据够多，甚至可以端到端优化模型**（回到光谱最左端）

**2. Make failures observable and recoverable（p125）**
- trace **模型调用 / 工具调用 / 状态变化 / 错误**
- 设 **timeouts · retry limits · execution budgets**
- 记日志并诊断失败 · 监控系统状态
- 并且：**You can raise the error to the agent to try again.**（错误本身可以是一条喂回去的观察）
- 例子：**Shepherd**（p126 → [2605.10913](../papers/03-building-agents/2605.10913-shepherd.pdf)）

**3. Run evaluations（p127–128）**
- **设计决策最好的依据就是 eval**；eval 才让优化成为可能；**建一个像样的 eval 是造 AI 系统最重要的步骤之一**
- metric 要选对（accuracy / cost / latency）· 要测**代表性任务、边界情况、失败场景**
- **p128 是直接对本课学生说的**：

> *Unless you are building a general coding agent harness or testing a general agent system improvement, **the standard coding benchmarks are NOT what you should climb on** — **Your Custom Domain Eval!***

**4. Challenges / Limitations（p129，配 Hamel 那张图 → [w3-l5-hamel-show-me-the-prompt.md](../blogs/w3-l5-hamel-show-me-the-prompt.md)）**
- **抽象让你离底层系统细节更远** → 所以要确保知道 under the hood 在发生什么
- 复杂系统里**失败归因很难** → *Make sure to look at the traces!*
- **建在框架之上 = 引入依赖，并依赖外部库被持续维护**

**p130 Recap 是整讲的收束**：Engineer 是 **Build → Run → Evaluate → Improve 的循环**；**start simple，并为增加的复杂度给出理由**；**design for failure and recovery**；用证据和评测判断质量/成本/延迟；**完全理解你的系统怎么跑**。

---

## 七、接到本仓

### 7.1 四个 harness ↔ HW1 的设计决策位

L5 的四个案例不是"业界趣闻"，**每一个都正好是 HW1 要你自己拍的一个决定**：

| L5 的案例 | 它选了什么 | 对应 HW1 |
|---|---|---|
| **Mini SWE-Agent** | 线性 messages + 无状态执行 | **Problem 7 `agent_loop` 的最简形态**：一个 `while` + append，就是 [demos/harness-loop.py](../demos/harness-loop.py) 那一层 |
| **OpenHands** | event log 落盘 → **每步重建上下文** | Problem 8–15 的 **compaction / memory** 之前，先要有的"可重建的轨迹" |
| **Pi Agent** | **历史是树不是列表**；四工具；prompt < 1k token | Problem 5 `tool_registry` 的**工具面取舍**；树形历史是 P7 loop 的一个可选结构 |
| **Open Claw** | 定时自唤醒 + **`MEMORY.md` 文件化记忆** | Problem 12 `memory` 的**"文件即记忆"**路线（对照 [MemGPT](w4-design-patterns-memory.md) 的"库即记忆"路线） |

> **OpenHands 的"重复 4 次就停"**（p83）和 [demos/harness-loop.py](../demos/harness-loop.py) 的刹车 2（`REPEAT_LIMIT`）是同一件事 —— 但 [w3-why-tools.md §10.5](w3-why-tools.md) 已经指出本地那份**只做到"检测"没做到"恢复"**；OpenHands 也只是停，不解释。**两处都只停不教**，这是个可以写进设计备忘录的观察。

### 7.2 p86 那张表 ↔ HW1 的 live eval

HW1 有 live 评分（`CS329Z_EVAL_SLICE=5`）。**p86 的意义是：你的 live 分数里，有一部分是 harness 的贡献，不是模型的。** 换 provider / 换模型时，**不要假设 harness 的贡献不变** —— Haiku 4.5 上 Codex 掉到 31.1% 就是反例。

### 7.3 p128 ↔ 提案的 Evaluation 栏

Week 3 提案骨架里 Evaluation 那一行（`request / environment / stopping criteria / scorer`）和第 3 条 Best Practice 是同一件事，**但 p128 多加了一条负面清单**：**标准 coding benchmark 不是本课学生该爬的山** —— 除非你做的是通用 coding harness。这跟 [Execution-Grounded](../papers/01-foundations-llms/2601.14525-execution-grounded-ai-research.pdf) 的"必须真跑、必须有 scorer"是两条独立的要求，合起来才是：**真跑 + 跑你自己的 domain**。

### 7.4 p124 / p129 ↔ "不引入框架"这条规矩

- **p124「你可能根本不需要 agent，有时候 workflow 就是对的选择」** ⇒ Week 4 决策日志里"为什么这里是 loop，那里是固定流程"的正当性来源。
- **p129「建在框架之上 = 引入依赖」** ⇒ handout **禁止引入 Agent / LLM framework** 的独立理由（不只是"为了考你"，而是这节课自己的 Best Practice 第 4 条）。

### 7.5 p14 的光谱 ↔ Week 4 的五种 workflow

Week 4 要画五种 workflow（prompt chaining / routing / parallelization / orchestrator-workers / evaluator-optimizer）。**它们全都落在 L5 光谱的中间那一格里** —— 所以那张图的用法是：**先定位"控制流归谁"，再在里面选具体形状**。L6 展开中间格，L5 给的是格子的边界。

---

## 缺口 / 未核

- **59 页 backup 页（p24–48 · p60–75 · p100–117）没逐页看**：它们是现场演示的代码截图，抽不出文字，本笔记只按标题收了目录。**DSPy 的 signature/module/optimizer 与 LangGraph 的 state/node/edge 的"真代码长什么样"，本笔记给不出** —— 要代码细节得回去看截图或看 [2310.03714-dspy.pdf](../papers/03-building-agents/2310.03714-dspy.pdf)。
- **p3 Quick Poll**（"谁用过这个？"）是一张纯 logo 页，**本笔记没渲染核对**是哪几个框架 —— 只知道它在 DSPy/LangGraph 之前铺垫。
- **p88 Meta-Harness 第二张图未核**（p87 已逐像素核过）。**p126 Shepherd 的图也未渲染核**，只核了 credit。
- **p4 两张 backprop 图、p13 课表全图未核**（p13 的栏目文字抽到了，图形未看）。
- **p21 / p52 / p94 是三张空白页**（section 内的过渡页），无内容。
- **本笔记没有回 L1 核 p80 那张图的原始出处**（credit 写的是 *CS329Z Lecture 1 · Introduction — What Are Agents?*），所以那张图在 L1 的页号**未记**。
- **RLM 那页的 credit 错号（`2210.03629`）已确认是 deck 笔误**，但**deck 是否另有正确引用未查**。
