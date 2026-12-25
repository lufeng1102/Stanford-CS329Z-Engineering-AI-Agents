# Stanford CS329Z：Engineering AI Agents

> 来源：[cs329z.stanford.edu](https://cs329z.stanford.edu/)（首页 + [Logistics](https://cs329z.stanford.edu/logistics.html) + [Project](https://cs329z.stanford.edu/project.html)）  
> 学期：Stanford / Fall 2026（2026–2027 Autumn 1）  
> 抓取：2026-09-27；slides 补下：2026-09-29；**2026-10-10 复核官网**（首页 / [Logistics](https://cs329z.stanford.edu/logistics.html) / [Project](https://cs329z.stanford.edu/project.html) 三页）—— 对齐课表双字段、补全全部 readings 链接、加助教与赞助、修 slides 出处。**2026-10-22 官网复核**：L8 / L9 slides 链接已公开，10 月 26 日 guest lecture 已确定为 Terminal-Bench，并新增对应 readings；本地 PDF 尚未采集。课表标注为 tentative，以官网为准。
> 课程材料公开；候补 / 旁听表单仅 Stanford 邮箱可填，旁听限本校学生。

[返回课程目录](../../目录.md) · [本课 PDF 与 Readings](目录.md)

## 一句话

从单体大模型走到 compound AI systems 和自主 agent：先从零写 RAG / 工具调用 / agent loop，再用 DSPy 等框架抽象；两条作业 + 一学期项目，核心是拆问题、选组件、攒数据、做评测、谈权衡。

## 基本信息

| 项 | 内容 |
|---|---|
| 课号 | CS 329Z · class number 27855 |
| 学分 | 3 |
| 评分 | Letter 或 Credit/No Credit |
| 时间 | 周一、周三 1:30–2:50 p.m. PT |
| 地点 | Skilling Auditorium |
| 日历 | [Google Calendar](https://calendar.google.com/calendar/u/0/embed?src=59a6e4ad6abfe74cf389924dd1a5f8a9c7358ee32c2c7db1fd49d6ce4d252de1@group.calendar.google.com&ctz=America/Los_Angeles) |
| 讨论 | [Ed Discussion](https://edstem.org/us/courses/106723/discussion) |
| Canvas | [canvas.stanford.edu/courses/233286](https://canvas.stanford.edu/courses/233286) |
| 邮件 | cs329z-staff@lists.stanford.edu |
| 候补 | [waitlist inquiry](https://forms.gle/GgsrrDN2EdJxgNoUA) |
| 旁听 | [audit request](https://forms.gle/5tpCq7cpNKJxVgbV6) |

### 教师

- [Diyi Yang](https://cs.stanford.edu/~diyiy/) — Instructor
- [Michael Ryan](https://michryan.com/) — Instructor
- [John Yang](https://john-b-yang.github.io/) — Instructor

### 先修

[CS224N](https://web.stanford.edu/class/cs224n/) / [CS224U](https://web.stanford.edu/class/cs224u/) / [CS224V](https://web.stanford.edu/class/cs224v/) / [CS336](https://stanford-cs336.github.io/)，或同等 NLP 背景。

### 助教

官网 2026-10-10 列出 4 位（本地 09-27 初抓时只有教师）：

- [Owen Queen](https://owencqueen.github.io/)
- [Anusheh Chaudry](https://www.linkedin.com/in/anushehchaudry/)
- [Shreyas Sharma](https://www.linkedin.com/in/shreyas-n-sharma/)
- [Houjun Liu](https://nlp.stanford.edu/~houjun/)

### 赞助

[Google](https://about.google/) · [Laude Institute](https://www.laude.org/) · [Thinking Machines Lab](https://thinkingmachines.ai/)（官网首页 Sponsors 一节）。

> 官网该节原文写的是 *"generous support of **CS224N**"* —— 课程页模板没改干净，是官网自己的笔误，不是本仓库记错。

## 课程在讲什么

官方定位：从 **monolithic language models** 转向 **compound AI systems**（LLM + retriever + tools + optimizer 等多组件交互），再走到 **autonomous agents**。三个工程挑战贯穿全学期：

1. **Decomposition**：什么问题值得做成 agent，怎么拆。
2. **Data**：traces、演示、反馈、合成数据、flywheel。
3. **Evaluation**：request / environment / stopping criteria / scorer 四元组。

路径：先手写核心组件，再看框架抽象了什么；两条 fully applied homework + 贯穿学期的项目。

## 评分

| 块 | 占比 | 拆分 |
|---|---:|---|
| Project | 40% | Proposal 5% · Midway report 5% · Midpoint demo 5% · Final submission 15% · Final system demo 10% |
| Homework | 15% | HW1 7.5% · HW2 7.5% |
| HW-based quizzes | 15% | Quiz 1 7.5% · Quiz 2 7.5%（作业后 10 分钟，讲设计决策与权衡；个人、闭卷） |
| Paper video | 10% | 自选近期 agent 论文，10 分钟录像 |
| Peer review | 20% | 论文视频 / 中期 demo / HW2 评测 / 期末系统 demo 各 5%；每次评 2 份 |

## 作业

**HW1：Build an Agentic Harness（Week 3–6）**  
仓库：[github.com/cs329z/assignment1-harness](https://github.com/cs329z/assignment1-harness)（官网在「HW1 Released」和作业标题两处都挂了这条链接）。  
不用 agent 框架。只有 chat-completion 调用和自己写的代码。先从**真实企业邮件档案**做检索推理流水线，再长成带工具、终端、记忆、human-in-the-loop 的完整 harness。

**HW2：Evaluate an Agent（Week 6–9）**  
给定一个做好的 agent，设计评测套件：code-based graders、至少一道 LLM-as-judge、用 4-tuple 框架建 benchmark 任务、做错误分析。

## 课表

上课：周一 / 周三 1:30–2:50 p.m.，Skilling Auditorium。课表标注 tentative。

**Slides 出处（2026-10-10 更正）**：官网直接挂在 `https://web.stanford.edu/class/cs329z/slides/lectureNN.pdf`，**不走 Google Drive**。截至 2026-10-22，本地已下前 7 讲；官网已公开 L8 / L9 链接，但本地尚未采集。

| 讲 | 日期 | 本地 | PDF 页 |
|---|---|---|---:|
| L1 Introduction — What Are Agentic Systems? | Wed Sep 23 | [lecture01.pdf](slides/lecture01.pdf) | 71 |
| L2 LLMs for Builders | Mon Sep 28 | [lecture02.pdf](slides/lecture02.pdf) | 176 |
| L3 Retrieval-Augmented Generation (RAG) | Wed Sep 30 | [lecture03.pdf](slides/lecture03.pdf) | 63 |
| L4 Tool Use & Function Calling | Mon Oct 5 | [lecture04.pdf](slides/lecture04.pdf) | 68 |
| L5 Frameworks & Orchestration | Wed Oct 7 | [lecture05.pdf](slides/lecture05.pdf) | 132 |
| L6 Agent Design Patterns & Scaffolds | Mon Oct 12 | [lecture06.pdf](slides/lecture06.pdf) | 86 |
| L7 Agent Memory Architectures | Wed Oct 14 | [lecture07.pdf](slides/lecture07.pdf) | 103 |
| L8 Multi-Agent Systems | Mon Oct 19 | [lecture08.pdf](slides/lecture08.pdf) | 92 |
| L9 Optimization | Wed Oct 21 | [lecture09.pdf](slides/lecture09.pdf) | 125 |

L7（Wed Oct 14 · Agent Memory Architectures）的本地讲义、论文、博客和课程笔记，以及 L8 / L9 已到位的 readings，见下方最新采集清单。

**页码口径（踩过一次坑，记下来）**：`lecture04.pdf` 是 **68 页 PDF，但 slide 上印的编号标到 71** —— deck **跳掉了 label 14 / 66 / 67**，所以「PDF 页」和「slide 页码」**不是固定差 1**，而是分段：label 1–13 ↔ PDF 1–13 · label 15–65 ↔ PDF 14–64 · label 68–71 ↔ PDF 65–68。[w3-why-tools.md](readings/notes/w3-why-tools.md) 全篇写 **slide 页码**；`lecture05.pdf` 的 slide 页码是**图不是文字**（抽不出 label），所以那篇里凡引 L5 一律写 **PDF 页**。查页数用 `pdfinfo`，别信肉眼翻页。

Readings 里的 blog / 工程文见 [CS329Z/目录.md](目录.md)。笔记：[Foundations & Landscape](readings/notes/w1-foundations-landscape.md) · [LLMs for Builders](readings/notes/w2-llms-for-builders.md) · [RAG + ColBERT](readings/notes/w2-rag.md) · [Why Tools? + 工具规模与接口](readings/notes/w3-why-tools.md)。

**最新 lecture / readings 采集清单（截至 2026-10-22）**：

- L6（10 月 12 日）讲义：[lecture06.pdf](slides/lecture06.pdf)，86 页，主题为 workflow / agent design patterns、ReAct、context management 和 Pi harness；课程笔记：[w4-agent-design-patterns-and-scaffolds.md](readings/notes/w4-agent-design-patterns-and-scaffolds.md)，采集脚本：[`_fetch_l6_agent_design_refs.sh`](_fetch_l6_agent_design_refs.sh)。
- L6 相关材料包括 STORM、Archon、CRITIC、CodeAct、ReWOO、LLMCompiler、OpenHands、MemGPT 与 observation masking 论文，以及 Anthropic / LangChain / Pi 工程文档；脚本会将它们分别放入 `readings/papers/03-building-agents/` 与 `readings/blogs/l6/`。
- L7（10 月 14 日）讲义：[lecture07.pdf](slides/lecture07.pdf)，103 页；课程笔记：[w4-agent-memory-architectures.md](readings/notes/w4-agent-memory-architectures.md)。内容覆盖短/长期记忆、记忆工具、文件系统外置记忆、结构化记忆、评测和开放问题。
- L7 主论文：[MemGPT](readings/papers/03-building-agents/2310.08560-memgpt.pdf)。
- L7 补充论文：[Mem0](readings/papers/03-building-agents/2504.19413-mem0.pdf)、[Generative Agents](readings/papers/03-building-agents/2304.03442-generative-agents.pdf)。
- L7 配套工程材料：[Letta Agent Memory](readings/blogs/w4-letta-agent-memory.md)；批量采集脚本：[`_fetch_l7_memory_refs.sh`](_fetch_l7_memory_refs.sh)；课程整理笔记：[w4-design-patterns-memory.md](readings/notes/w4-design-patterns-memory.md)。
- L8（10 月 19 日，Multi-Agent Systems）已采集 [lecture08.pdf](slides/lecture08.pdf)，92 页。课表的 4 项 readings 已全部落地，并补采讲义引用的 [Magentic-One](readings/papers/04-multi-agent-optimization/2411.04468-magentic-one.pdf)、[G-Memory](readings/papers/04-multi-agent-optimization/2506.07398-g-memory.pdf)、[CooperBench](readings/papers/04-multi-agent-optimization/2601.13295-cooperbench.pdf)。综合笔记：[w5-multi-agent-orchestration-scenarios.md](readings/notes/w5-multi-agent-orchestration-scenarios.md) 与 [w5-w6-lecture08-09-paper-analysis.md](readings/notes/w5-w6-lecture08-09-paper-analysis.md)。
- L9（10 月 21 日，Optimization）已采集 [lecture09.pdf](slides/lecture09.pdf)，125 页。课表的 4 项 readings 已全部落地；讲义引用的 OPRO、TextGrad、FireAct、GRPO/DeepSeek-R1、Darwin Gödel Machine、Meta-Harness 的分析见 [w5-w6-lecture08-09-paper-analysis.md](readings/notes/w5-w6-lecture08-09-paper-analysis.md)。相关整理也见 [w2-llms-for-builders.md](readings/notes/w2-llms-for-builders.md) 的推理预算选择矩阵，以及 [w5-multi-agent-orchestration-scenarios.md](readings/notes/w5-multi-agent-orchestration-scenarios.md) 的 MIPRO / GEPA 对照。
- L6 访谈课（Mon Oct 26，Terminal-Bench）官网已定题并发布两项 readings：[Terminal-Bench 项目站](https://tbench.ai/)（leaderboard、tasks、harness）与 Merrill et al. [Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces](readings/papers/04-multi-agent-optimization/2601.11868-terminal-bench.pdf)（ICLR 2026）。课程整理：[w6-terminal-bench.md](readings/notes/w6-terminal-bench.md)。

> **2026-10-23 发布状态说明**：已采集 L8 / L9 讲义（分别 92 / 125 页）和 Terminal-Bench 论文 PDF，并新增课程整理笔记；官网项目站仍作为外部补充入口保留。

官网课表每行的「课」其实是**两个字段**：`theme-tag`（模块名，**只有周三那行有**）+ `lec-title`（讲座名，周一周三都有）。本表按 `**模块** · 讲座名：中文要点` 记；周一没有模块，直接写讲座名。带 📺 的是 guest lecture。中文要点按官网 `lec-desc` 译，不是本地概括。

| 周 | 日期 | 课（周三 = 模块 · 讲座名） | 主阅读 / 补充 |
|---|---|---|---|
| 1 | Wed Sep 23 | **Foundations & Landscape** · Introduction — What Are Agentic Systems?：单体模型 → compound AI systems → agents 的谱系；何时 compound 赢；三大工程挑战（decomposition / data / evaluation）；课程后勤 | Zaharia et al. [The Shift from Models to Compound AI Systems](https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/)（BAIR, 2024）。补充：Ng [Agentic Design Patterns Part 1: Four AI Agent Strategies](https://www.deeplearning.ai/the-batch/how-agents-can-improve-llm-performance/)（The Batch, 2024）；Si et al. [Towards Execution-Grounded Automated AI Research](https://arxiv.org/abs/2601.14525) |
| 2 | Mon Sep 28 | LLMs for Builders：解码策略、attention（含 linear / hybrid）与 context 长度、预训练→后训练流水线、推理与 test-time scaling、结构化 I/O 与约束解码、context engineering | Schluntz & Zhang [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)（Anthropic, 2024）。补充：Rajasekaran et al. [Effective Context Engineering for AI Agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)（2025） |
| 2 | Wed Sep 30 | **Building Blocks** · Retrieval-Augmented Generation (RAG)：grounding 与幻觉、embedding 与 vector store、chunking 策略、hybrid search、cross-encoder 与 late interaction（ColBERT）。动手：从零搭一条 RAG | Lewis et al. [Retrieval-Augmented Generation for Knowledge-Intensive NLP](https://arxiv.org/abs/2005.11401)（NeurIPS 2020）。补充：Khattab & Zaharia [ColBERT: Efficient and Effective Passage Search via Late Interaction over BERT](https://arxiv.org/abs/2004.12832)（SIGIR 2020） |
| 3 | Mon Oct 5 | Tool Use & Function Calling：REPL、function-calling API、MCP、好工具的设计、代码执行沙箱、错误处理与重试。动手：从零搭一个用工具的系统 | [Model Context Protocol Specification](https://modelcontextprotocol.io/specification/2025-06-18)（The Linux Foundation, 2025）。**无补充阅读** —— 全课唯一只有一篇主阅读的一讲 |
| 3 | Wed Oct 7 | **Frameworks & Agent Design** · Frameworks & Orchestration：DSPy（signatures / modules / optimizers）、LangChain/LangGraph、LlamaIndex；框架抽象了什么 vs 你手写了什么；怎么选抽象层级 | Khattab et al. [DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines](https://arxiv.org/abs/2310.03714)（ICLR 2024） |
| 4 | Mon Oct 12 | Agent Design Patterns & Scaffolds：workflows-vs-agents 分类法、五种可组合 workflow 模式、agent 模式（ReAct / plan-and-execute / reflection）、scaffold 是设计决策 | Yao et al. [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)（ICLR 2023） |
| 4 | Wed Oct 14 | **Memory & Multi-Agent Systems** · Agent Memory Architectures：短/长期记忆、记忆当工具动作、文件系统作外置记忆、结构化记忆范式、跨 agent 记忆 | Packer et al. [MemGPT: Towards LLMs as Operating Systems](https://arxiv.org/abs/2310.08560)（2023）。补充：Letta [Agent Memory: How to Build Agents that Learn and Remember](https://www.letta.com/blog/agent-memory)（2025）；Chhikara et al. [Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory](https://arxiv.org/abs/2504.19413)（2025）；Park et al. [Generative Agents](https://arxiv.org/abs/2304.03442)（UIST 2023） |
| 5 | Mon Oct 19 | Multi-Agent Systems：单 vs 多 agent 架构、编排模式、handoff 与状态传递、委托与协作模式、协调与错误传播的难题 | Wu et al. [AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation](https://arxiv.org/abs/2308.08155)（COLM 2024）。补充：Cemri et al. [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657)（2025）；Neubig [Don't Sleep on Single-agent Systems](https://openhands.dev/blog/dont-sleep-on-single-agent-systems)（OpenHands Blog）；Liu et al. [A Dynamic LLM-Powered Agent Network for Task-Oriented Agent Collaboration](https://arxiv.org/abs/2310.02170)（COLM 2024） |
| 5 | Wed Oct 21 | **Optimization** · Optimization：prompt → 微调的全景；prompt 优化（GEPA / MIPROv2 / OPRO / TextGrad）；test-time compute scaling；LoRA/QLoRA；蒸馏；RLHF/DPO 概览；何时优化 prompt vs 权重 vs 推理算力 | Snell et al. [Scaling LLM Test-Time Compute Optimally…](https://arxiv.org/abs/2408.03314)（ICLR 2025）；Agrawal et al. [GEPA: Reflective Prompt Evolution Can Outperform RL](https://arxiv.org/abs/2507.19457)（2026）。补充：Soylu et al. [Fine-Tuning and Prompt Optimization: Two Great Steps that Work Better Together](https://aclanthology.org/2024.emnlp-main.597/)（EMNLP 2024）；Opsahl-Ong et al. [Optimizing Instructions and Demonstrations for Multi-Stage LM Programs](https://arxiv.org/abs/2406.11695)（MIPRO, 2024） |
| 6 | Mon Oct 26 | 📺 Guest Lecture：Terminal-Bench（Ryan Marten / Alex Shaw，Laude Institute） | [Terminal-Bench](https://arxiv.org/abs/2601.11868)（ICLR 2026）；[项目站](https://tbench.ai/) |
| 6 | Wed Oct 28 | **Data for Agentic Systems** · What Data Do Agents Need?：traces / demonstrations / feedback；优化用数据 vs 评测用数据；data flywheel；合成数据生成；从人机交互里收数据 | Shankar [Data Flywheels for LLM Applications](https://www.sh-reya.com/blog/ai-engineering-flywheel/)（2024）。补充：Tan et al. [Large Language Models for Data Annotation and Synthesis: A Survey](https://aclanthology.org/2024.emnlp-main.54/)（EMNLP 2024） |
| 7 | Mon Nov 2 | Data Selection & Quality：找信息量最大的数据、过滤与选择策略、tiny-but-targeted benchmark、标注实践、质量评估、从 agent traces 建数据集 | Yang et al. [SWE-smith: Scaling Data for Software Engineering Agents](https://arxiv.org/abs/2504.21798)（NeurIPS D&B 2025）；Shankar et al. [Who Validates the Validators?](https://arxiv.org/abs/2404.12272)（UIST 2024）。补充：Zhou et al. [LIMA: Less Is More for Alignment](https://arxiv.org/abs/2305.11206)（NeurIPS 2023） |
| 7 | Wed Nov 4 | **Evaluation for Agentic Systems** · Evaluation Fundamentals & Benchmark Design：评测为什么难、4-tuple 框架（request / environment / stopping criteria / scorer）、每个组件怎么设计、好 benchmark 的性质、realistic scaffolding、可靠性维度 | Zhu et al. [Establishing Best Practices for Building Rigorous Agentic Benchmarks](https://arxiv.org/abs/2507.02825)（2025）。补充：Press [How to Build Good Language Modeling Benchmarks](https://ofir.io/How-to-Build-Good-Language-Modeling-Benchmarks/)（2024）；Polo et al. [tinyBenchmarks: Evaluating LLMs with Fewer Examples](https://arxiv.org/abs/2402.14992)（ICML 2024） |
| 8 | Mon Nov 9 | LLM-as-Judge & Evaluation Infrastructure：三类 grader、judge prompt 设计、已知偏见、pairwise vs pointwise、非确定性指标（pass@k vs pass^k）、harness 设计、Anthropic 的 8 步路线图 | Grace et al. [Demystifying Evals for AI Agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)（Anthropic, 2026）；Zheng et al. [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685)（NeurIPS 2023）；Ryan et al. [AutoMetrics: Approximate Human Judgements with LLM Judge Embeddings](https://arxiv.org/abs/2512.17267)（ICLR 2026）。补充：Zhu et al. [AutoLibra: Agent Metric Induction from Open-Ended Human Feedback](https://openreview.net/forum?id=4BjGVZ7Bxn)（ICLR 2026） |
| 8 | Wed Nov 11 | **Safety** · Agent Safety & Guardrails：工具访问的隐私风险、prompt injection（含间接注入）、红队、沙箱与权限模型、输出护栏、责任考量、负责任部署、human-in-the-loop 模式 | Shao et al. [PrivacyLens: Evaluating Privacy Norm Awareness of Language Models in Action](https://arxiv.org/abs/2409.00138)（2024）；Zhang & Yang [Searching for Privacy Risks in LLM Agents via Simulation](https://arxiv.org/abs/2508.10880)（2025）；Li [Agentic LLMs as Powerful Deanonymizers](https://arxiv.org/abs/2601.05918)（2026）。补充：Wen et al. [Contextualized Privacy Defense for LLM Agents](https://arxiv.org/abs/2603.02983)（2026）；OpenAI [Understanding Prompt Injections: A Frontier Security Challenge](https://openai.com/index/prompt-injections/)；Anthropic [Anthropic's Responsible Scaling Policy](https://www.anthropic.com/news/anthropics-responsible-scaling-policy)（2023） |
| 9 | Mon Nov 16 | 📺 Guest Lecture（TBA） | — |
| 9 | Wed Nov 18 | **Coding Agents & Proactive Agents** · Coding & Software Agents：coding agent 端到端怎么工作；SWE-agent / Claude Code / OpenHands 三家架构；scaffold 是设计决策；SWE-bench 与 4-tuple 实战；agent 时代软件开发的未来 | Yang et al. [SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](https://arxiv.org/abs/2405.15793)（NeurIPS 2024）；Wang et al. [OpenHands: An Open Platform for AI Software Developers as Generalist Agents](https://arxiv.org/abs/2407.16741)（ICLR 2025）。补充：Anthropic [Claude Code: Best Practices for Agentic Coding](https://www.anthropic.com/engineering/claude-code-best-practices)（2025）；Young [Effective Harnesses for Long-Running Agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)（Anthropic）；Jimenez et al. [SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](https://arxiv.org/abs/2310.06770)（ICLR 2024） |
| 10 | Mon Nov 23 · Wed Nov 25 | No Class — Thanksgiving Recess（官网两行，本表合并） | — |
| 11 | Mon Nov 30 | Proactive Agents：从 reactive 到 proactive；General User Models（GUM）；Next Action Prediction；开源主动个人 agent；隐私与信任；何时该主动发起 vs 等待（mixed initiative） | Shaikh et al. [Creating General User Models from Computer Use](https://arxiv.org/abs/2505.10831)（UIST 2025）。补充：Shaikh et al. [Learning Next Action Predictors from Human-Computer Interaction](https://arxiv.org/abs/2603.05923)（2026）；Steinberger [OpenClaw: Open-source proactive AI agent](https://github.com/openclaw/openclaw)（2025） |
| 11 | Wed Dec 2 | **Open Problems & Final Demos** · Frontiers & Open Problems：多模态 agent、web agent 与 computer use、science agent、长运行 agent 架构、生产与可观测性（tracing / 监控 / 成本）、可靠性 / 规模 / 可解释性的开放问题 | **无主阅读**。补充：Xie et al. [OSWorld: Benchmarking Multimodal Agents in Real Computer Environments](https://arxiv.org/abs/2404.07972)（NeurIPS D&B 2024）；Yao et al. [WebShop: Towards Scalable Real-World Web Interaction with Grounded Language Agents](https://arxiv.org/abs/2207.01206)（NeurIPS 2022） |
| Finals | Dec 7–11 | Final Project Demo Day：在期末考期进行，具体时间地点 TBA | — |

> **关于 MCP 规范那条 URL**：官网课表给的是 **`.../specification/2025-06-18`**，2026-10-10 复核**仍然没变**。所以本地各处用的 `2025-06-18` **与官网一致、不算过期**；要换成更新版本号属于**主动偏离课件**，得有明确理由再动。
>
> 官网页面 `Last-Modified: Wed, 07 Oct 2026 20:19:34 GMT`（首页与 Logistics 同值）—— 比本地初抓的 09-27 晚，这也是本次能补出助教、赞助、HW1 repo、改过的 Honor Code URL 的原因。
>
> 另外一处**有意为之**的差异：官网课表把 W10 拆成 Mon Nov 23 和 Wed Nov 25 **两行**（都是 *No Class — Thanksgiving Recess*），本表**合并成一行**。官网 22 行数据 ↔ 本表 21 行，差的正是这一行。

## 截止日期（Pacific）

| 周 | 事项 | 日期 | 时间 |
|---|---|---|---|
| 3 | HW1 放出（[repo](https://github.com/cs329z/assignment1-harness)） | Mon Oct 5 | — |
| 3 | Project Proposal | Fri Oct 9 | 11:59 p.m. |
| 6 | HW2 放出 | Mon Oct 26 | — |
| 6 | HW1 Due | Fri Oct 30 | 11:59 p.m. |
| 7 | Midpoint Demo Video | Wed Nov 4 | 11:59 p.m. |
| 7 | Midway Report | Fri Nov 6 | 11:59 p.m. |
| 8 | Paper Video（10 min） | Fri Nov 13 | 11:59 p.m. |
| 9 | HW2 Due | Fri Nov 20 | 11:59 p.m. |
| 11 | Paper Video 互评（2 个视频） | Mon Nov 30 | 11:59 p.m. |
| Finals | Final Report + Final System Demo | Dec 7–11 | TBA |

## 项目

主作业。1–3 人一组（推荐 3 人），每组配教学团队 mentor。必须合理落到课程中心议题之一：造 agent（检索、工具、记忆、多 agent、优化）、agent 需要的数据、或评测与安全。领域自选。例：

- 从 syllabus 抽截止日期写入日历
- 下学期选课优化
- 论文发现与摘要 agent
- 校园活动聚合推荐
- 针对特定代码库 / 框架 / 语言的 coding agent
- 对已有 agent 做严格评测、挖失败模式

评分看评测严谨度：早定任务集、数据从哪来、什么叫成功、怎么量（code grader / LLM-as-judge / 人评）。单次能跑通不够。

格式：proposal / midway / final 用 [ICLR 投稿模板](https://www.overleaf.com/latex/templates/template-for-iclr-2025-conference-submission/gqzkdyycxtvt)，页限不含参考文献。

### 里程碑

1. **Proposal（Week 3，1–2 页）**  
   问题与动机、和已有工作差在哪、下一步方向、参考文献、AI-Use Disclosure。按提案本身打分，后面改题可以。
2. **Midpoint Demo + Midway Report（Week 7）**  
   录像（课上不讲）+ GitHub + README。报告 3–4 页，不需要 related work。必写：研究问题或问题规格、Environment & Data、Methods、Progress、References、AI-Use Disclosure。主要看环境/数据、方法、进度。
3. **Final Report + Demo Day（Finals）**  
   8 页 ICLR 格式。报告 20 分 + 可复现 5 分。必写：Introduction（2）、Related Work（1）、Environment & Data（1）、Methods（5）、Results（10，含 baseline 与错误分析）、Discussion（1）、Safety & Ethical Considerations、Authorship Statement、References、AI-Use Disclosure。后四项不单独计分，缺了扣分。可复现：mentor 按 README 跑一个简单实例，不重跑全量评测。

### AI-Use Disclosure

每一阶段都要写，即使几乎没用。仿 [ICLR 2026 LLM 政策](https://iclr.cc/Conferences/2026/AuthorGuide)：说明生成式工具在构思、写作、代码、实验里的精确角色。可放附录，不计页。AI 不能当作者。漏写或隐瞒重大使用会扣分。用 AI 做项目是预期行为，和 Honor Code 一致，声明是为了透明。

### 代码

中期 demo 和期末报告都要交 GitHub。README 必须让没见过代码的同学能：装依赖、配密钥、跑 agent、复现论文里的评测。可复现与报告分开打分。

## Honor Code 与 AI 工具

写自己的解答，不要上网找作业实现。会做相似度检测（[Stanford Honor Code](https://ed.stanford.edu/academics/masters-handbook/honor-code)）。

这门课就是在教用 AI 来造：把生成式工具当协作者（解释概念、debug、批评设计）被鼓励。不允许：向模型 / 同学 / 网上要成品答案。用 AI **实质完成**作业算 Honor Code 违规。HW quiz 个人闭卷。拿不准就问老师。校级底线见 [Generative AI Policy Guidance](https://communitystandards.stanford.edu/generative-ai-policy-guidance)。

> 这两条 URL 是 2026-10-10 从 Logistics 页取的。旧链接 `communitystandards.stanford.edu/policies-guidance/bca-guidance-recommendations#generative-ai-policy-guidance` 已不在官网，别再用。

## Office Hours（Pacific）

Week 1、Week 10（感恩节）无 OH。地点：John / Michael 多在 Gates 3B Lounge；Diyi 在 Gates 370。

| 周 | 人 | 时间 | 地点 |
|---|---|---|---|
| 2 | John Yang | Sep 28 Mon 10–11am | Gates 3B Lounge |
| 2 | Diyi Yang | Sep 29 Tue 11:30–12:30pm | Gates 370 |
| 3 | John Yang | Oct 5 Mon 10–11am | Gates 3B Lounge |
| 3 | Michael Ryan | Oct 8 Thu 4–5pm | Gates 3B Lounge |
| 4 | Diyi Yang | Oct 13 Tue 11:30–12:30pm | Gates 370 |
| 4 | Michael Ryan | Oct 14 Wed 11am–12pm | Gates 3B Lounge |
| 5 | John Yang | Oct 19 Mon 10–11am | Gates 3B Lounge |
| 5 | Diyi Yang | Oct 22 Thu 4–5pm | Gates 370 |
| 6 | John Yang | Oct 28 Wed 3–4pm | Gates 3B Lounge |
| 6 | Michael Ryan | Oct 29 Thu 4–5pm | Gates 3B Lounge |
| 7 | Michael Ryan | Nov 4 Wed 11am–12pm | Gates 3B Lounge |
| 7 | Diyi Yang | Nov 5 Thu 4–5pm | Gates 370 |
| 8 | John Yang | Nov 9 Mon 3–4pm | Gates 3B Lounge |
| 8 | Diyi Yang | Nov 12 Thu 4–5pm | Gates 370 |
| 9 | John Yang | Nov 18 Wed 3–4pm | Gates 3B Lounge |
| 9 | Michael Ryan | Nov 19 Thu 4–5pm | Gates 3B Lounge |
| 11 | Michael Ryan | Dec 2 Wed 11am–12pm | Gates 3B Lounge |
| 11 | Diyi Yang | Dec 3 Thu 4–5pm | Gates 370 |

讲座录像在 Canvas。教室后方摄像，偶尔可能拍到学生。

## 和本仓库 podcasts 主线的对照（自学用，不是课程内容）

这门课的骨架几乎就是今年订阅源在讲的同一层：harness、评测四元组、MCP、安全护栏、coding agent、长运行 agent。对照本地报告：

- [2026 年 blogs 洞察总报告](../../../all-recent-ai-insights/2026-W39/2026-09-27-ai-blogs-year-to-date-insights.md)
- [AI Engineering 与 Harness](../../../all-recent-ai-insights/2026-W35/2026-08-29-ai-engineering-skills-and-harness.md)

不要把课程作业规格读成本地采集事实。
