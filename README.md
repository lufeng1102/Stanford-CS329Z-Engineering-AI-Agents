# Stanford CS329Z：Engineering AI Agents

> 来源：[cs329z.stanford.edu](https://cs329z.stanford.edu/)（首页 + [Logistics](https://cs329z.stanford.edu/logistics.html) + [Project](https://cs329z.stanford.edu/project.html)）  
> 学期：Stanford / Fall 2026（2026–2027 Autumn 1）  
> 抓取：2026-09-27；slides 补下：2026-09-29；**2026-10-10 复核官网**（首页 / [Logistics](https://cs329z.stanford.edu/logistics.html) / [Project](https://cs329z.stanford.edu/project.html) 三页）—— 对齐课表双字段、补全全部 readings 链接、加助教与赞助、修 slides 出处。**2026-10-22 官网复核**：L8 / L9 slides 链接已公开，10 月 26 日 guest lecture 已确定为 Terminal-Bench，并新增对应 readings；三份 PDF 已于 10/23 补齐。课表标注为 tentative，以官网为准。
> **2026-10-31 最新采集**：按官方课站仓库 commit `0525178b508b833fa943e688ef1f690cefdd1ce5` 更新课表与主／补阅读；L10（64 页）、L11（75 页）、Paper Video handout（6 页）已到位。课站首页直连超时，本轮使用官方源码，未把旧 HTML 当作现状。[采集报告](readings/notes/course-material-update-2026-10-31.md) · [完整 readings 对照](readings/notes/course-readings-2026-10-31.md) · [来源快照](readings/pages/2026-10-31/source-manifest.json)。
> **2026-11-04 复核**：**HW2 已放出**（[assignment2-harness](https://github.com/cs329z/assignment2-harness)，2026-11-01 释出，handout `26.1.0`），starter 仓库、handout PDF 与来源清单已落盘到 [readings/assignments/hw2-harness/](readings/assignments/hw2-harness/)。截止日期表按首页 `#deadlines` 源数据重建：HW2 拆成 **11/23 任务提交 + 12/2 互评**，Midpoint Demo 由 11/4 移到 11/6，Demo Day 定为 **Wed Dec 9 3:30–6:30 p.m.**。讲义无新增（仍 L1–L11）。[来源快照](readings/pages/2026-11-04/README.md)。
> **2026-11-08 采集**：**L12（70 页）、L13（71 页）已挂出并落盘**，配套 14 篇论文已入 [readings/papers/](readings/papers/)。首页另有两处非课表变化：Andrew Ng 简介改为 **Adjunct** Professor，**Final Report 落定为 Fri Dec 11 11:59 p.m.**。[来源快照](readings/pages/2026-11-08/README.md) · 笔记 [L12](readings/notes/w7-lecture12-data-selection-quality.md) / [L13](readings/notes/w7-lecture13-eval-fundamentals.md)。
> **2026-11-14 最新采集**：**L15（88 页，LLM-as-Judge）已挂出并落盘**，补上 11/11 那一讲的讲义。**文件名是 `lecture15.pdf`，但 `pdfinfo` 题名为 `[13] LLM-as-Judge`，且官方目录里没有 `lecture14.pdf`**——编号与 11/9 Andrew Ng 炉边谈话未出讲义一致，讲次编号（L14 空缺）与文件序号不等，引用时以文件名为准。首页另有两项结构性变化：**前 5 讲出现 YouTube `Video` 链接**（L1–L5 共 5 条，是本仓库首次记录到官方公开录像入口）。本轮讲义引用的 10 篇论文本地全部缺失，见下。[来源快照](readings/pages/2026-11-14/README.md)。
> **2026-11-16 最新复核**：没有新增 slides 或 readings。官方 slides 目录仍为 L1–L13 + L15，无 `lecture14.pdf` / `lecture16.pdf`；11/16 SWE-bench 与 11/18 Safety 材料不变。官网新增 L6、L7 的 YouTube `Video` 链接；链接是否可播放仍未验证。[来源快照](readings/pages/2026-11-16/README.md)。
> **2026-11-28 最新采集**：**L17（64 页，Safety and Risks）已挂出并落盘**，对应 11/18 Safety。官方 readings 没有新增，Safety、Coding Agents、Personal Agents 的论文和博客均已在本地；官网新增 L8–L12 与 11/9 Andrew Ng 炉边谈话的 Video 链接，播放状态未验证。[来源快照](readings/pages/2026-11-28/README.md) · [L17 笔记](readings/notes/w9-lecture17-safety.md)。
> **2026-12-04 最新采集**：**L18（84 页，Coding & Software Agents，11/30）与 L19（59 页，Proactive Agents，12/2）讲义已挂出并落盘**，官方 slides 目录现有 **17 份 PDF**（L1–L13、L15、L17–L19，仍无 L14/L16）。官网录像入口从 13 条增至 **18 条**：新增 L11、L15、11/16 SWE-bench、L17、L18，并**修正 11-28 的错位** —— 当时记的 L11 / L12 两条链接实为 L12 / L13，本轮按逐行解析改对；12/2 Proactive Agents 尚无录像。**截止日期有一处变化：HW2 互评 12/2 → Sat Dec 5 11:59 p.m.**。模块名由 Personal Agents 改为 **Proactive Agents**，首页赞助文案的 CS224N 笔误已修正为 CS 329Z。[来源快照](readings/pages/2026-12-04/README.md) · 笔记 [L18](readings/notes/w10-lecture18-coding-agents.md) / [L19](readings/notes/w10-lecture19-proactive-agents.md)。
> **2026-12-06 补采**：把 L18 / L19 讲义引用的 **30 篇论文**落盘到 [`readings/papers/07-applications/`](readings/papers/07-applications/)（L18 24 篇 + L19 6 篇），并按主题分进 `01-code-models/`、`02-coding-agents/`、`03-coding-benchmarks/`、`04-proactive-agents/`、`05-general-agent-benchmarks/` 五个子目录；另存 2 篇讲义引用的工程文章与 1 份 mini-SWE-agent README。逐项指纹见 [`lecture18-19-papers-2026-12-06.json`](readings/notes/lecture18-19-papers-2026-12-06.json)。Horvitz 1999、Conant & Ashby 1970 闭源，Card/Moran/Newell 1983 是书，均未落盘。
> **2026-12-13 结课复核**：**课程已结束** —— 最后一讲 12/2 L19，Demo Day 12/9，Final Report 12/11，均已过；官网截止日期表无新增改动。**L19 Proactive Agents 的录像已挂出**（[youtu.be/qGPH0rxoBwE](https://youtu.be/qGPH0rxoBwE)），公开录像 18 → **19 条**；slides 仍 17 份，无 L14/L16。
> **2026-12-20/21 完整性复核**：官网快照显示 17 份 slides、19 个录像入口，课程表未新增 readings。38 个课表 arXiv reading ID 均匹配本地，非 arXiv 阅读链接也已核对。12/20–21 补齐 L1 / L2 / L4 / L17 中 18 篇此前缺失的明确论文引用和 L8 / L9 页脚的 11 篇 Image Credit 论文，并保存 L17 引用的 METR 与 Anthropic 网页材料。全讲义共扫描到 74 个唯一 arXiv ID，均匹配本地 PDF。另有一组 L15 讲义书目引用尚未逐篇核验／补采，见审计记录。Project 页本轮 TLS 握手超时，项目页仍依据 12/04 快照。[采集快照](readings/pages/2026-12-20/README.md) · [引用覆盖清单](readings/notes/slides-inline-citations-audit-2026-12-20.md)。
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

> 2026-11-28 及更早的官网模板把这一节误写成 *"generous support of **CS224N**"*；**2026-12-04 复核时已改为 CS 329Z**。早先的记录不是本仓库记错，是官网自己的笔误，现已消除。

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
| Paper video | 10% | 自选近期 agent 论文，**10–15 分钟**录像（以新 handout 为准） |
| Peer review | 20% | 论文视频 / 中期 demo / HW2 评测 / 期末系统 demo 各 5%；论文视频每次评 2 份，HW2 评 **3 个任务**（[handout](readings/assignments/hw2-harness/cs329z_assignment2_evaluation.pdf) §5） |

## 作业

**HW1：Build an Agentic Harness（Week 3–6）**  
仓库：[github.com/cs329z/assignment1-harness](https://github.com/cs329z/assignment1-harness)（官网在「HW1 Released」和作业标题两处都挂了这条链接）。  
不用 agent 框架。只有 chat-completion 调用和自己写的代码。先从**真实企业邮件档案**做检索推理流水线，再长成带工具、终端、记忆、human-in-the-loop 的完整 harness。

**HW2：Build an Evaluation Task（Week 6–11）**  
仓库：[github.com/cs329z/assignment2-harness](https://github.com/cs329z/assignment2-harness)（2026-11-01 放出）。本地副本：[readings/assignments/hw2-harness/](readings/assignments/hw2-harness/)，handout 为其中的 `cs329z_assignment2_evaluation.pdf`，v26.1.0。  
官方标题是 **Building an Evaluation Task**，不是早期课表那句笼统的「Evaluate an Agent」：落点是从零造**一个** Harbor 评测任务，再用 mini-SWE-agent + Gemini 3.8 Flash 跑五遍。四段，handout 内部按 100 分制：

| 段 | 分 | 内容 |
|---|---:|---|
| Basics | 5 | Docker 复现性 + Harbor 原语：拉 `ubuntu:22.04` 进容器自证 OS；`uv sync` / `harbor --version` / `--help`，说出「起评测」和「看结果」分别是哪两个子命令 |
| Run a task | 10 | 跑三个逐级变难的现成任务：HumanEval（`tasks/humaneval-0`，自足函数）→ SWE-bench Verified（`django__django-11099`，仓库级 issue）→ Terminal-Bench 2.1（`model-extraction-relu-logits`，专家约 8 小时）；每条都要读 trajectory、核 verifier 日志，判断标量奖励是否如实反映解法质量 |
| Make a task | 70 | 自己写 `tasks/<task-id>/`：problem statement / environment / verification 三件套，oracle 必须拿满奖励，5 次模型尝试**全部**提交（不许只挑好看的） |
| Peer review | 15 | 提交关闭后从只读画廊领 3 个同学任务，按同一套 rubric 写 review，另交 `peer_review.pdf` |

- 技术栈钉死：**Harbor 0.18.0** 编排、Docker 作环境、**mini-SWE-agent**（只暴露一个 `execute_bash`）当被测 scaffold、**Gemini 3.8 Flash** 当被测模型；`pinned_agent.py` 负责钉版本，不要改。
- 任务要求：**真正多轮**（agent 得探索、动手、看结果再调整）；verifier 只查文件存在或 grep 关键词不算合格；奖励落在 `[0, 1]`，二值／连续／离散都行；oracle 和模型尝试走同一个 verifier。
- 难度是硬指标：五次尝试里 agent **最多成功两次**才拿满那 5 分；另外 15 分看失败是否反映真实能力短板 —— 题目含糊、隐藏假设、环境脆弱导致的失败不算数。
- 两个 Gradescope 提交：**11/23 交仓库**（走 Gradescope 的 GitHub 集成，仓库保持 private，按提交的 commit 冻结评测），**12/2 交 `peer_review.pdf`**。
- 允许用 Claude Code / Codex / Copilot 等 AI 工具，但会安排**口试**：交上去的设计和代码都得能自己解释。
- 附录 A 给了二十多个 Harbor Hub 任务当选题灵感（重写 ripgrep、SWE Atlas 重构、AlgoTune、CAD-Bench、GAIA2、τ³-bench 等），口径是「能力自选，只要能在环境里被验证」。
- 表里 100 分是 handout 内部尺子；课程总评里 HW2 仍按官网 syllabus 计 **7.5%**，peer review 单列在 20% 的 Peer review 桶内 —— 两把尺子不要混用。

## 课表

上课：周一 / 周三 1:30–2:50 p.m.，Skilling Auditorium。课表标注 tentative。

**Slides 出处（2026-10-10 更正）**：官网直接挂在 `https://web.stanford.edu/class/cs329z/slides/lectureNN.pdf`，**不走 Google Drive**。截至 **2026-12-20，官方挂出 L1–L13、L15、L17–L19 共 17 份讲义，均已落盘，且本轮与官方目录逐文件名核对一致**。L1–L9 于 10-31 核对远程大小／修改时间与本地可解析性，没有逐字节重下比对；L10/L11 完成字节数、头尾、页数、题名及首页渲染核验；L12/L13 于 11-08 完成 SHA-256、头尾、页数三连；**L15 于 11-14 完成 SHA-256、`%PDF`/`%%EOF` 头尾、页数与 `pdfinfo` 题名三项核验**；**L17 于 11-28 完成 64 页、6,196,614 bytes、`%PDF`/`%%EOF` 头尾和 SHA-256 核验**；**L18/L19 于 12-04 完成页数、字节数、`%PDF`/`%%EOF` 头尾和 SHA-256 核验**（L18 84 页 / 13,089,609 B，L19 59 页 / 5,389,003 B）。官方目录中仍没有 `lecture14.pdf` / `lecture16.pdf`。

> ⚠️ **编号口径（11-14 新增，12-04 补充，容易搞错）**：`lecture15.pdf` 是 **11/11「LLM-as-Judge & Evaluation Infrastructure」** 那一讲的讲义，但 `pdfinfo` 题名写作 **`[13] LLM-as-Judge`**，讲义内部页码也标 L13。**同类情况还有 `lecture18.pdf`：它是 11/30「Coding & Software Agents」的讲义，`pdfinfo` 题名却是 `[15] Coding & Software Agents`。** 两处说明 deck 内部编号与投放文件名之间**没有固定偏移**，中间还夹着不出讲义的场次（11/9 炉边谈话、11/16 SWE-bench guest lecture）。引用时：**链接与文件一律用 `lectureNN.pdf`，讲义内部页/标题保留原编号**，不要据此改写课表讲次。
>
> 下载注意：`web.stanford.edu` 单连接约 9–13 KB/s，`curl --max-time` 会在 5.7 MB / 13.2 MB / 14.1 MB 的文件上静默截断（仍返回 `http=200`）。服务器支持 `Accept-Ranges: bytes`，常规做法是用 8 路并发 Range 请求（脚本：[`_fetch_slides_ranged.py`](_fetch_slides_ranged.py)）；下完必须验证 `%PDF` 头 + `%%EOF` 尾 + `pdfinfo` 页数。**11-14 实测**：`lecture15.pdf` 14,070,478 bytes，单连接 300 s 只取到 2.44 MB 即被切断，8 段并发后一次成功。**12-04 实测**：8/24 段并发都会剩几段卡到 600 s 读超时，改用 128 KB 小块 + 逐块重试才稳定取完（脚本：[`_fetch_slides_chunked.py`](_fetch_slides_chunked.py)，`lecture18.pdf` 13,089,609 B / `lecture19.pdf` 5,389,003 B 均一次校验通过）。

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
| L10 Guest Lecture: Terminal-Bench / Harbor | Mon Oct 26 | [lecture10.pdf](slides/lecture10.pdf) | 64 |
| L11 What Data Do Agents Need? | Wed Oct 28 | [lecture11.pdf](slides/lecture11.pdf) | 75 |
| L12 Data Selection & Quality | Mon Nov 2 | [lecture12.pdf](slides/lecture12.pdf) | 70 |
| L13 Evaluation Fundamentals & Benchmark Design | Wed Nov 4 | [lecture13.pdf](slides/lecture13.pdf) | 71 |
| L15 LLM-as-Judge & Evaluation Infrastructure（内部题名 `[13]`） | Wed Nov 11 | [lecture15.pdf](slides/lecture15.pdf) | 88 |
| L17 Safety and Risks | Wed Nov 18 | [lecture17.pdf](slides/lecture17.pdf) | 64 |
| L18 Coding & Software Agents（内部题名 `[15]`） | Mon Nov 30 | [lecture18.pdf](slides/lecture18.pdf) | 84 |
| L19 Proactive Agents | Wed Dec 2 | [lecture19.pdf](slides/lecture19.pdf) | 59 |
| — （无讲义）Fireside Chat with Andrew Ng | Mon Nov 9 | — | — |

L7（Wed Oct 14 · Agent Memory Architectures）的本地讲义、论文、博客和课程笔记，以及 L8 / L9 已到位的 readings，见下方最新采集清单。

**页码口径（踩过一次坑，记下来）**：`lecture04.pdf` 是 **68 页 PDF，但 slide 上印的编号标到 71** —— deck **跳掉了 label 14 / 66 / 67**，所以「PDF 页」和「slide 页码」**不是固定差 1**，而是分段：label 1–13 ↔ PDF 1–13 · label 15–65 ↔ PDF 14–64 · label 68–71 ↔ PDF 65–68。[w3-why-tools.md](readings/notes/w3-why-tools.md) 全篇写 **slide 页码**；`lecture05.pdf` 的 slide 页码是**图不是文字**（抽不出 label），所以那篇里凡引 L5 一律写 **PDF 页**。查页数用 `pdfinfo`，别信肉眼翻页。

Readings 里的 blog / 工程文见 [CS329Z/目录.md](目录.md)。笔记：[Foundations & Landscape](readings/notes/w1-foundations-landscape.md) · [LLMs for Builders](readings/notes/w2-llms-for-builders.md) · [RAG + ColBERT](readings/notes/w2-rag.md) · [Why Tools? + 工具规模与接口](readings/notes/w3-why-tools.md)。

**已采集 lecture / readings：L6–L13、L15、L17–L19（2026-12-04 更新；旧清单中的阅读分类以最新课表为准）**：

- L6（10 月 12 日）讲义：[lecture06.pdf](slides/lecture06.pdf)，86 页，主题为 workflow / agent design patterns、ReAct、context management 和 Pi harness；课程笔记：[w4-agent-design-patterns-and-scaffolds.md](readings/notes/w4-agent-design-patterns-and-scaffolds.md)，采集脚本：[`_fetch_l6_agent_design_refs.sh`](_fetch_l6_agent_design_refs.sh)。
- L6 相关材料包括 STORM、Archon、CRITIC、CodeAct、ReWOO、LLMCompiler、OpenHands、MemGPT 与 observation masking 论文，以及 Anthropic / LangChain / Pi 工程文档；脚本会将它们分别放入 `readings/papers/03-building-agents/` 与 `readings/blogs/l6/`。
- L7（10 月 14 日）讲义：[lecture07.pdf](slides/lecture07.pdf)，103 页；课程笔记：[w4-agent-memory-architectures.md](readings/notes/w4-agent-memory-architectures.md)。内容覆盖短/长期记忆、记忆工具、文件系统外置记忆、结构化记忆、评测和开放问题。
- L7 主论文：[MemGPT](readings/papers/03-building-agents/2310.08560-memgpt.pdf)。
- L7 补充论文：[Mem0](readings/papers/03-building-agents/2504.19413-mem0.pdf)、[Generative Agents](readings/papers/03-building-agents/2304.03442-generative-agents.pdf)。
- L7 配套工程材料：[Letta Agent Memory](readings/blogs/w4-letta-agent-memory.md)；批量采集脚本：[`_fetch_l7_memory_refs.sh`](_fetch_l7_memory_refs.sh)；课程整理笔记：[w4-design-patterns-memory.md](readings/notes/w4-design-patterns-memory.md)。
- L8（10 月 19 日，Multi-Agent Systems）已采集 [lecture08.pdf](slides/lecture08.pdf)，92 页。课表的 4 项 readings 已全部落地，并补采讲义引用的 [Magentic-One](readings/papers/04-multi-agent-optimization/2411.04468-magentic-one.pdf)、[G-Memory](readings/papers/04-multi-agent-optimization/2506.07398-g-memory.pdf)、[CooperBench](readings/papers/04-multi-agent-optimization/2601.13295-cooperbench.pdf)。综合笔记：[w5-multi-agent-orchestration-scenarios.md](readings/notes/w5-multi-agent-orchestration-scenarios.md) 与 [w5-w6-lecture08-09-paper-analysis.md](readings/notes/w5-w6-lecture08-09-paper-analysis.md)。
- L9（10 月 21 日，Optimization）已采集 [lecture09.pdf](slides/lecture09.pdf)，125 页。课表的 4 项 readings 已全部落地；讲义引用的 OPRO、TextGrad、FireAct、GRPO/DeepSeek-R1、Darwin Gödel Machine、Meta-Harness 的分析见 [w5-w6-lecture08-09-paper-analysis.md](readings/notes/w5-w6-lecture08-09-paper-analysis.md)。相关整理也见 [w2-llms-for-builders.md](readings/notes/w2-llms-for-builders.md) 的推理预算选择矩阵，以及 [w5-multi-agent-orchestration-scenarios.md](readings/notes/w5-multi-agent-orchestration-scenarios.md) 的 MIPRO / GEPA 对照。
- W6 访谈课（L10，Mon Oct 26，Terminal-Bench）官网已定题并发布两项 readings：[Terminal-Bench 项目站](https://tbench.ai/)（leaderboard、tasks、harness）与 Merrill et al. [Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces](readings/papers/04-multi-agent-optimization/2601.11868-terminal-bench.pdf)（ICLR 2026）。课程整理：[w6-terminal-bench.md](readings/notes/w6-terminal-bench.md)。

- L10（10 月 26 日）讲义已采集：[lecture10.pdf](slides/lecture10.pdf)，64 页，主讲 Terminal-Bench 与 Harbor 的任务契约、verifier 隔离、任务 QA、持续版本和逐 trial 证据；[按 PDF 页整理的笔记](readings/notes/w6-lecture10-terminal-bench-harbor.md)。
- L11（10 月 28 日）讲义已采集：[lecture11.pdf](slides/lecture11.pdf)，75 页，主讲 trajectory / environment、五类数据来源、reward hacking、污染与 harness overfit；[按 PDF 页整理的笔记与引用来源](readings/notes/w6-lecture11-agent-data.md)。当前课表把 [Shankar Data Flywheels](readings/blogs/w6-shankar-data-flywheels.md)列为主阅读，标注 survey 列为补充。
- L12（11 月 2 日，Data Selection & Quality）讲义已采集：[lecture12.pdf](slides/lecture12.pdf)，70 页，主讲任务筛选（SWE-bench Verified / APIGen / CodeMidas / DAPO / LEGO-RL / WebRL）、轨迹筛选（Verification Horizon / SWE-Prime / NAT / EEF）与「更多 vs 更好」（LIMI / Orchard / AgentRefine / SWE-smith）；[按 PDF 页整理的笔记](readings/notes/w7-lecture12-data-selection-quality.md)。讲义引用的论文已补 10 篇到 `readings/papers/05-data-evaluation/`：[APIGen](readings/papers/05-data-evaluation/2406.18518-apigen.pdf)、[CodeMidas](readings/papers/05-data-evaluation/2609.22068-codemidas.pdf)、[DAPO](readings/papers/05-data-evaluation/2503.14476-dapo.pdf)、[LEGO-RL](readings/papers/05-data-evaluation/2608.17393-lego-rl.pdf)、[WebRL](readings/papers/05-data-evaluation/2411.02337-webrl.pdf)、[Verification Horizon](readings/papers/05-data-evaluation/2606.26300-verification-horizon.pdf)、[SWE-Prime](readings/papers/05-data-evaluation/2608.27449-swe-prime.pdf)、[NAT](readings/papers/05-data-evaluation/2402.11651-learning-from-failure-nat.pdf)、[LIMI](readings/papers/05-data-evaluation/2509.17567-limi.pdf)、[AgentRefine](readings/papers/05-data-evaluation/2501.01702-agentrefine.pdf)。CWM、EEF、Orchard 未找到可下 PDF，只在笔记里留引用。
- L13（11 月 4 日，Evaluation Fundamentals & Benchmark Design）讲义已采集：[lecture13.pdf](slides/lecture13.pdf)，71 页，主讲 benchmark 谱系（考试 / 对话 / 安全 / agent 四路）、agent benchmark 的两大件（任务表述 + 评测协议，对应课站说的 request / environment / stopping criteria / scorer 四元组）、12 个案例基准、好 benchmark 的 7 条性质与 Fair / Reproducible / Transparent / Honest 四条可信度；[按 PDF 页整理的笔记](readings/notes/w7-lecture13-eval-fundamentals.md)。笔记里有一节把 §4.5 的五栏评分逐条对回本讲，是 HW2 最直接的参考。讲义引用的四个案例已补到 `readings/papers/07-applications/`：[ALFWorld](readings/papers/07-applications/05-general-agent-benchmarks/2010.03768-alfworld.pdf)、[WebArena](readings/papers/07-applications/05-general-agent-benchmarks/2307.13854-webarena.pdf)、[τ-bench](readings/papers/07-applications/05-general-agent-benchmarks/2406.12045-tau-bench.pdf)、[BrowseComp](readings/papers/07-applications/05-general-agent-benchmarks/2504.12516-browsecomp.pdf)；SWE-bench / OSWorld / WebShop / Terminal-Bench 与两份主／补阅读此前已在库。
- L15（11 月 11 日，LLM-as-Judge & Evaluation Infrastructure）讲义已采集：[lecture15.pdf](slides/lecture15.pdf)，**88 页**，`pdfinfo` 题名 `[13] LLM-as-Judge`，SHA-256 `545ac41688dbea919ca471c93ba3dbf89ee71f85fcfd19d0a4ad65fc073f950e`。主讲讲师为 **Diyi Yang / Michael Ryan / John Yang**，时长分配写在 p2 roadmap（Motivation 7 min · Grader Types 13 min · LM-as-a-Judge 30 min · Biases + Validate 20 min · Handle Nondeterminism 5 min）。全篇四段结构：**①Grader Types**（code / human / LM judge 六维对照——cost、speed、reliable、flexibility、scale、nuance，以及「final state vs trajectory」两种观察面；code grader 的三处短板为 prescriptive / static / reductive）；**②LM-as-a-Judge 三阶段史**——Phase 1 NLP metrics（G-Eval、GPTScore、Can LLMs Replace Human Evaluation?）、Phase 2 human preferences（Learning to Summarize、InstructGPT、MT-Bench + Chatbot Arena、Prometheus）、Phase 3 human actions（WebVoyager、Autonomous Evaluation、Agent-as-a-Judge）；**③Biases + Validating Judgment**（position bias 用「LLMs Are Not Fair Evaluators」、length bias 用 Length-Controlled AlpacaEval、我的任务怎么对齐人类用 AutoMetrics）；**④Handling Nondeterminism**（pass@k vs pass^k，附 average / pass@2 / pass^2 的对照算例与选用建议）。主讲点：**「同一次输入的 verdict 可能不同」「偏差是同向的，加样本消不掉」**。
  - ⚠️ **讲义自身有一处缺陷（原文如此，不是我们抽错）**：p71–p74 讲 "LLMs Are Not Fair Evaluators"（Wang et al., ACL 2024），但 **p72/p73 的 Method 与 p74 的 Findings 文字是从 Agent-as-a-Judge（p65/p66）整段复制的**——内容写的是 DevAI 55 tasks / 365 requirements、~90% vs ~70%、97% less cost，与 Fair Evaluators 无关。p72 与 p73 逐字相同。**引用这几页务必回原论文，不要引讲义。**
  - 讲义引用的论文本地**全部缺失**（课表主／补阅读除外）：G-Eval（EMNLP 2023）、GPTScore（NAACL 2024）、Can LLMs Replace Human Evaluation?（ACL 2023）、Learning to Summarize from Human Feedback（NeurIPS 2020）、InstructGPT（NeurIPS 2022）、Prometheus（ICLR 2024）、WebVoyager（ACL 2024）、Autonomous Evaluation and Refinement of Digital Agents（COLM 2024）、Agent-as-a-Judge（ICML 2025）、LLMs Are Not Fair Evaluators（ACL 2024）、Length-Controlled AlpacaEval（COLM 2024）。已在 [`readings/notes/w8-data-evaluation-paper-index.md`](readings/notes/w8-data-evaluation-paper-index.md) 同目录记缺口，本轮**未下载**。

- L17（11 月 18 日，Safety）讲义已采集：[lecture17.pdf](slides/lecture17.pdf)，**64 页**，SHA-256 `ac04e7032abd2ba9b0393eb179e83154545dffaa3106bdd21667f74c1be974ad`。主题包括事故、Prompt Injection、工具结果注入、知识库投毒、滥用／错位／串谋、威胁建模和 Action-Selector、Plan-Then-Execute、Dual LLM、CaMeL 等防御模式。课表四篇 Safety 论文和两个工程材料均已在本地，逐项见 [L17 Safety 笔记](readings/notes/w9-lecture17-safety.md)。**2026-12-20 已补齐讲义内引用的 17 篇 arXiv 论文，并保存 METR 与 Anthropic 两篇网络文章**，详见 [Slides 内联引用覆盖审计](readings/notes/slides-inline-citations-audit-2026-12-20.md)。
- L18（11 月 30 日，Coding & Software Agents）讲义已采集：[lecture18.pdf](slides/lecture18.pdf)，**84 页 / 13,089,609 bytes**，SHA-256 `a9ab8fb0915bd28afa986714d54eed3801257b92ded755383a4cb01acd235334`，`pdfinfo` 题名 **`[15] Coding & Software Agents`**。把 coding agent 定义为 ReAct 在终端环境里的实例，然后走「机器写代码简史 → Evaluation Pt.1（代码相似度不重要 / coding 是交互式的 / 真实 SWE 更硬）→ Agents（SWE-agent 的 ACI 与 scaffold 爆发）→ Evaluation Pt.2（Terminal-Bench、MLE-bench、Commit0 等谱系）」；[按 PDF 页整理的笔记](readings/notes/w10-lecture18-coding-agents.md)。**2026-12-06 补采讲义引用的 24 篇论文**到 [`07-applications/`](readings/papers/07-applications/)（code2vec、NL2Bash、CodeBERT、CodeBLEU、CodeXGLUE、CodeT5、PLBART、HumanEval、APPS、InterCode、AutoCodeRover、Agentless、SWE-Search、live-SWE-agent、MLE-bench、PaperBench、PostTrainBench、Commit0、NL2Repo-Bench、ProgramBench、Cybench、CyberGym、SWE-sweep、SWEeper-Bench）；mini-SWE-agent 没有论文，README 存 [`w10-mini-swe-agent-readme.md`](readings/blogs/w10-mini-swe-agent-readme.md)。
- L19（12 月 2 日，Proactive Agents）讲义已采集：[lecture19.pdf](slides/lecture19.pdf)，**59 页 / 5,389,003 bytes**，SHA-256 `b0777ad378190f389b23c5a6fba1595fa3f4114e7b437dd2f2152f810191de6f`，`pdfinfo` 题名与作者均为空、首页署名 Diyi Yang。结构是 perceive / model / predict / act：always-on 架构与 OpenClaw、GUM/GUMBO 的用户建模、NAP/NAPsack/LongNAP 的下一步预测、ProactiveBench 与 Coco 的评测、隐私与端侧部署、七个开放问题；[按 PDF 页整理的笔记](readings/notes/w10-lecture19-proactive-agents.md)。**2026-12-06 补采**：Lu 2024 Proactive Agent、Chen 2025 Need Help?、Tang 2026 ProAgentBench、Deep Personalization 2026 四篇 arXiv 论文，以及 Maes & Kozierok 1993、Finin GUMS（ACL 1986 版）两篇经典；Anthropic always-on agent 与 NVIDIA 项目页存为博客。Horvitz 1999 与 Conant & Ashby 1970 闭源，未落盘。

> **2026-10-23 发布状态说明**：已采集 L8 / L9 讲义（分别 92 / 125 页）和 Terminal-Bench 论文 PDF，并新增课程整理笔记；官网项目站仍作为外部补充入口保留。

课表按 **2026-10-31 官方源码快照** 重建；`theme` 与 `title` 均直接来自各 lecture 对象，不能再假设只有周三存在模块字段。主／补阅读按当前 `readings` / `additional` 分组；L8/L9 的历史笔记仍保留旧版来源。

| 周 | 日期 | 模块 · 讲座 | 主阅读 / 补充 |
|---|---|---|---|
| 1 | Wed Sep 23 | **Foundations & Landscape** · [Introduction — What Are Agentic Systems?](slides/lecture01.pdf) | [Zaharia et al. "The Shift from Models to Compound AI Systems." BAIR Blog (2024).](readings/blogs/w1-zaharia-compound-ai-systems.md)；[Weng. "LLM Powered Autonomous Agents." Lil'Log (2023).](readings/blogs/w1-weng-llm-powered-autonomous-agents.md)；[Kapoor et al. "AI Agents That Matter." TMLR (2025).](readings/papers/01-foundations-llms/2407.01502-ai-agents-that-matter.pdf) |
| 2 | Mon Sep 28 | **Foundations & Landscape** · [LLMs for Builders](slides/lecture02.pdf) | [Vaswani et al. "Attention Is All You Need." NeurIPS (2017).](readings/papers/01-foundations-llms/1706.03762-attention-is-all-you-need.pdf)；[Katharopoulos et al. "Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention." ICML (2020).](readings/papers/01-foundations-llms/2006.16236-transformers-are-rnns-linear-attention.pdf)；[Rajasekaran et al. "Effective Context Engineering for AI Agents." Anthropic (2025).](readings/blogs/w2-anthropic-effective-context-engineering.md) |
| 2 | Wed Sep 30 | **Building Blocks** · [Retrieval-Augmented Generation (RAG)](slides/lecture03.pdf) | [Lewis et al. "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks." NeurIPS (2020).](readings/papers/02-rag/2005.11401-rag.pdf)；[Karpukhin et al. "Dense Passage Retrieval for Open-Domain Question Answering." EMNLP (2020).](readings/papers/02-rag/2004.04906-dpr-dense-passage-retrieval.pdf)；[Khattab & Zaharia. "ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT." SIGIR (2020).](readings/papers/02-rag/2004.12832-colbert.pdf) |
| 3 | Mon Oct 5 | **Building Blocks** · [Tool Use & Function Calling](slides/lecture04.pdf) | [Schick et al. "Toolformer: Language Models Can Teach Themselves to Use Tools." NeurIPS (2023).](readings/papers/01-foundations-llms/2302.04761-toolformer.pdf)；[Patil et al. "Gorilla: Large Language Model Connected with Massive APIs." NeurIPS (2024).](readings/papers/03-building-agents/2305.15334-gorilla.pdf)；[Model Context Protocol Specification, revision 2025-06-18. modelcontextprotocol.io (2025).](readings/blogs/w3-mcp-specification-2025-06-18.md) |
| 3 | Wed Oct 7 | **Frameworks & Agent Design** · [Frameworks & Orchestration](slides/lecture05.pdf) | [Khattab et al. "DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines." ICLR (2024).](readings/papers/03-building-agents/2310.03714-dspy.pdf)；[LangChain. "LangGraph Overview." LangChain Docs.](readings/blogs/w3-langgraph-overview.md)；[Arena.ai. "HarnessTax: How Much Does the Harness Matter for Coding Agents?" Arena Blog (2026).](readings/blogs/w2-l2-arena-harness-tax.md) |
| 4 | Mon Oct 12 | **Frameworks & Agent Design** · [Agent Design Patterns & Scaffolds](slides/lecture06.pdf) | [Yao et al. "ReAct: Synergizing Reasoning and Acting in Language Models." ICLR (2023).](readings/papers/03-building-agents/2210.03629-react.pdf)；[Schluntz & Zhang. "Building Effective AI Agents." Anthropic (2024).](readings/blogs/w2-anthropic-building-effective-agents.md)；[LangChain. "Context Engineering." LangChain Blog (2025).](readings/blogs/l6/l6-langchain-context-engineering.html)<br>**补充**：[Shinn et al. "Reflexion: Language Agents with Verbal Reinforcement Learning." NeurIPS (2023).](readings/papers/03-building-agents/2303.11366-reflexion.pdf)；[Wang et al. "Executable Code Actions Elicit Better LLM Agents." ICML (2024).](readings/papers/03-building-agents/2402.01030-codeact.pdf) |
| 4 | Wed Oct 14 | **Memory & Multi-Agent Systems** · [Agent Memory Architectures](slides/lecture07.pdf) | [Sumers et al. "Cognitive Architectures for Language Agents." TMLR (2024).](readings/papers/general/2309.02427-cognitive-architectures-for-language-agents.pdf)；[Packer et al. "MemGPT: Towards LLMs as Operating Systems." arXiv (2023).](readings/papers/03-building-agents/2310.08560-memgpt.pdf)；[Park et al. "Generative Agents: Interactive Simulacra of Human Behavior." UIST (2023).](readings/papers/03-building-agents/2304.03442-generative-agents.pdf) |
| 5 | Mon Oct 19 | **Memory & Multi-Agent Systems** · [Multi-Agent Systems](slides/lecture08.pdf) | [Wu et al. "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation." COLM (2024).](readings/papers/04-multi-agent-optimization/2308.08155-autogen.pdf)；[Cemri et al. "Why Do Multi-Agent LLM Systems Fail?" NeurIPS Datasets & Benchmarks (2025).](readings/papers/04-multi-agent-optimization/2503.13657-why-multi-agent-fail.pdf)；[Kim et al. "Towards a Science of Scaling Agent Systems." arXiv (2025).](readings/papers/04-multi-agent-optimization/2512.08296-scaling-agent-systems.pdf) |
| 5 | Wed Oct 21 | **Optimization** · [Optimization](slides/lecture09.pdf) | [Agrawal et al. "GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning." ICLR (2026).](readings/papers/04-multi-agent-optimization/2507.19457-gepa.pdf)；[Opsahl-Ong et al. "Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs." EMNLP (2024).](readings/papers/04-multi-agent-optimization/2406.11695-mipro.pdf)；[Shao et al. "DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models." arXiv (2024).](readings/papers/01-foundations-llms/2402.03300-deepseekmath.pdf) |
| 6 | Mon Oct 26 | [📺 Guest Lecture: Terminal-Bench](slides/lecture10.pdf)（Ryan Marten / Alex Shaw） | [Terminal-Bench project site (leaderboard, tasks, and harness).](readings/blogs/w6-terminal-bench-project.md)；[Merrill et al. "Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces." ICLR (2026).](readings/papers/04-multi-agent-optimization/2601.11868-terminal-bench.pdf) |
| 6 | Wed Oct 28 | **Data for Agentic Systems** · [What Data Do Agents Need?](slides/lecture11.pdf) | [Shankar. "Data Flywheels for LLM Applications." (2024).](readings/blogs/w6-shankar-data-flywheels.md)<br>**补充**：[Tan et al. "Large Language Models for Data Annotation and Synthesis: A Survey." EMNLP (2024).](readings/papers/05-data-evaluation/2024.emnlp-main.54-llm-annotation-survey.pdf) |
| 7 | Mon Nov 2 | **Data for Agentic Systems** · [Data Selection & Quality](slides/lecture12.pdf) | [Yang et al. "SWE-smith: Scaling Data for Software Engineering Agents." NeurIPS D&B (2025).](readings/papers/05-data-evaluation/2504.21798-swe-smith.pdf)；[Shankar et al. "Who Validates the Validators? Aligning LLM-Assisted Evaluation with Human Preferences." UIST (2024).](readings/papers/05-data-evaluation/2404.12272-who-validates-validators.pdf)<br>**补充**：[Zhou et al. "LIMA: Less Is More for Alignment." NeurIPS (2023).](readings/papers/05-data-evaluation/2305.11206-lima.pdf) |
| 7 | Wed Nov 4 | **Evaluation for Agentic Systems** · [Evaluation Fundamentals & Benchmark Design](slides/lecture13.pdf) | [Zhu et al. "Establishing Best Practices for Building Rigorous Agentic Benchmarks." (2025).](readings/papers/05-data-evaluation/2507.02825-agentic-benchmarks.pdf)<br>**补充**：[Press. "How to Build Good Language Modeling Benchmarks." (2024).](readings/blogs/w7-press-good-lm-benchmarks.md)；[Polo et al. "tinyBenchmarks: Evaluating LLMs with Fewer Examples." ICML (2024).](readings/papers/05-data-evaluation/2402.14992-tinybenchmarks.pdf) |
| 8 | Mon Nov 9 | 📺 Fireside Chat with Andrew Ng（Andrew Ng） | 暂未列出 |
| 8 | Wed Nov 11 | **Evaluation for Agentic Systems** · [LLM-as-Judge & Evaluation Infrastructure](slides/lecture15.pdf) | [Grace et al. "Demystifying Evals for AI Agents." Anthropic (2026).](readings/blogs/w8-anthropic-demystifying-evals.md)；[Zheng et al. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena." NeurIPS (2023).](readings/papers/05-data-evaluation/2306.05685-llm-as-judge.pdf)；[Ryan et al. "AutoMetrics: Approximate Human Judgements with Automatically Generated Evaluators." ICLR (2026).](readings/papers/05-data-evaluation/2512.17267-autometrics.pdf)<br>**补充**：[Zhu et al. "AutoLibra: Agent Metric Induction from Open-Ended Human Feedback." ICLR (2026).](readings/papers/05-data-evaluation/2505.02820-autolibra.pdf) |
| 9 | Mon Nov 16 | 📺 Guest Lecture: SWE-bench（Carlos Jimenez / Alexander Wettig） | [Jimenez et al. "SWE-bench: Can Language Models Resolve Real-World GitHub Issues?" ICLR (2024).](readings/papers/07-applications/03-coding-benchmarks/2310.06770-swe-bench.pdf) |
| 9 | Wed Nov 18 | **Safety** · [Agent Safety & Guardrails](slides/lecture17.pdf) | [Shao et al. "PrivacyLens: Evaluating Privacy Norm Awareness of LMs in Action." NeurIPS D&B (2024).](readings/papers/06-safety/2409.00138-privacylens.pdf)；[Zhang & Yang. "Searching for Privacy Risks in LLM Agents via Simulation." arXiv (2025).](readings/papers/06-safety/2508.10880-privacy-risks.pdf)；[Li. "Agentic LLMs as Powerful Deanonymizers." arXiv (2026).](readings/papers/06-safety/2601.05918-deanonymizers.pdf)<br>**补充**：[Wen et al. "Contextualized Privacy Defense for LLM Agents." arXiv (2026).](readings/papers/06-safety/2603.02983-contextualized-privacy-defense.pdf)；[OpenAI. "Understanding Prompt Injections: A Frontier Security Challenge." (2025).](https://openai.com/index/prompt-injections/)；[Anthropic. "Anthropic's Responsible Scaling Policy." (2023).](readings/blogs/w8-anthropic-responsible-scaling-policy.md) |
| 10 | Mon Nov 23 | No Class — Thanksgiving Recess | 暂未列出 |
| 10 | Wed Nov 25 | No Class — Thanksgiving Recess | 暂未列出 |
| 11 | Mon Nov 30 | **Coding Agents & Proactive Agents** · Coding & Software Agents | [Yang et al. "SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering." NeurIPS (2024).](readings/papers/07-applications/02-coding-agents/2405.15793-swe-agent.pdf)；[Wang et al. "OpenHands: An Open Platform for AI Software Developers." ICLR (2025).](readings/papers/03-building-agents/2407.16741-openhands.pdf)<br>**补充**：[Anthropic. "Claude Code: Best Practices for Agentic Coding." (2025).](readings/blogs/w9-anthropic-claude-code-best-practices.md)；[Young. "Effective Harnesses for Long-Running Agents." Anthropic (2025).](readings/blogs/w9-anthropic-effective-harnesses.md) |
| 11 | Wed Dec 2 | **Coding Agents & Proactive Agents** · Proactive Agents | [Shaikh et al. "Creating General User Models from Computer Use." UIST (2025).](readings/papers/07-applications/04-proactive-agents/2505.10831-general-user-models.pdf)<br>**补充**：[Shaikh et al. "Learning Next Action Predictors from Human-Computer Interaction." arXiv (2026).](readings/papers/07-applications/04-proactive-agents/2603.05923-next-action-predictors.pdf)；[Steinberger. "OpenClaw: Open-source proactive AI agent." (2025).](https://github.com/openclaw/openclaw) |
| — | Wed Dec 9 | **Open Problems & Final Demos** · Final Project Demo Day（期末考期 3:30–6:30 p.m.，地点 TBA） | 暂未列出 |

11/9 是 Andrew Ng 炉边谈话，课表没有 readings 或讲义，官网现已挂出 Video 链接。**2026-12-13 复核**：课程已结束（12/9 Demo Day、12/11 Final Report 均过），L19 录像已挂出，公开录像 19 条，截止日期无新增。**2026-12-04 复核**：11/30、12/2 两讲 slides 已挂出（`lecture18.pdf` 84 页、`lecture19.pdf` 59 页），课表 readings 未新增。**2026-11-28 复核**：11/18 的 Safety 讲义已挂出（`lecture17.pdf`，64 页），官方目录仍没有 `lecture14.pdf` / `lecture16.pdf`，课表 readings 未新增。**2026-11-14 复核**：11/11 的 LLM-as-Judge 讲义已挂出（`lecture15.pdf`，88 页）。**2026-11-04 复核**：Demo Day 从「Finals Week (Dec 7–11)」落定为 **Wed Dec 9 3:30–6:30 p.m.**。**2026-11-08 复核**：11/2、11/4 两讲 slides 已补齐（L12 / L13）。完整英文 description、原始 URL 和本地获取状态见[完整 readings 对照](readings/notes/course-readings-2026-10-31.md)。

## 截止日期（Pacific）

| 周 | 事项 | 日期 | 时间 |
|---|---|---|---|
| 3 | HW1 放出（[repo](https://github.com/cs329z/assignment1-harness)） | Mon Oct 5 | — |
| 3 | Project Proposal | Fri Oct 9 | 11:59 p.m. |
| 6 | HW1 Due | Fri Oct 30 | 11:59 p.m. |
| 6 | HW2 放出（[repo](https://github.com/cs329z/assignment2-harness)） | Sun Nov 1 | — |
| 7 | Midpoint Demo Video | Fri Nov 6 | 11:59 p.m. |
| 7 | Midway Report | Fri Nov 6 | 11:59 p.m. |
| 8 | Paper Video（10–15 min） | Fri Nov 13 | 11:59 p.m. |
| 10 | HW2 任务提交（仓库，Gradescope） | Mon Nov 23 | 11:59 p.m. |
| 11 | Paper Video 互评（2 个视频） | Mon Nov 30 | 11:59 p.m. |
| 11 | HW2 互评（3 个任务，`peer_review.pdf`） | Sat Dec 5（原 Wed Dec 2） | 11:59 p.m. |
| Finals | Final System Demo（Demo Day） | Wed Dec 9 | 3:30–6:30 p.m. |
| Finals | Final Report | Fri Dec 11 | 11:59 p.m. |

口径：2026-11-08 官网首页 `#deadlines` 表（仓库里的 `deadlines.json` / `schedule.json` 在两个 host 上都 404，别去拉）。相对 10-31 快照的变化 —— HW2 放出由 Mon Oct 26 改为 **Sun Nov 1** 并挂上 repo；原来单行「HW2 Due · Fri Nov 20」拆成 **11/23 任务提交 + 12/2 互评**；Midpoint Demo 由 Wed Nov 4 移到 **Fri Nov 6**；Demo Day 从 Dec 7–11 的合并行落定为 **Wed Dec 9 3:30–6:30 p.m.**；11-08 又把 Final Report 从「Dec 7–11 · TBA」钉成 **Fri Dec 11 11:59 p.m.**。**12-04 复核再改一处：HW2 互评截止由 Wed Dec 2 移到 Sat Dec 5 11:59 p.m.，其余不变。** PDF handout `paper_video.pdf` 已在本目录 [readings/assignments/paper_video.pdf](readings/assignments/paper_video.pdf)，作业规格见[上文](#作业)。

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

## Paper Video：新正式 handout（2026-10-31 采集）

[paper_video.pdf](readings/assignments/paper_video.pdf)，6 页。11/13 23:59 Pacific 截止；视频 **10–15 分钟**，评分 70 分（解释 20、批判与洞见 20、超出论文的实作／实例 20、呈现 10）。截至 10/19 的 required／additional readings 以及此前课上按名称讨论的论文不可选，除非 staff 批准。须有实际 extension，保存材料，交 unlisted YouTube 链接与 Gradescope 材料。AI 不得制作 slides；slides、script、analysis、narration 须由本人完成。这里仅摘录官方要求，完整规则见 handout。

## Honor Code 与 AI 工具

2026-10-31 按[官方 Logistics 源码](readings/pages/2026-10-31/pages/logistics.md)更新：作业与项目可用 AI 解释、debug、批评设计和生成代码，前提是本人能验证并解释全部代码，课程将通过口试检查。**课程项目报告不得由 AI 撰写**；构思讨论和对本人写作的反馈被允许。不得抄同学或网络答案，不得在缺乏主动理解的情况下用 AI 实质完成作业。HW quiz 仍为个人闭卷。Paper Video 对 slides 等另有更具体限制，见上节。

项目各阶段仍需 AI-Use Disclosure，写清构思、代码、实验和其他帮助的实际角色。政策来源：[Logistics](https://cs329z.stanford.edu/logistics.html) · [Stanford Generative AI Guidance](https://communitystandards.stanford.edu/generative-ai-policy-guidance)。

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

**2026-12-13 更新：官网首页已出现 L1–L13、L15、11/9 炉边谈话、11/16 SWE-bench、L17、L18、L19 共 19 条公开 `Video` 链接**，只差 12/9 Demo Day 没有录像（Demo Day 通常不公开）。链接存在经首页 HTML 确认，但**本地未验证是否公开可播放**：

| 讲 | 标题 | 官网挂出的 Video |
|---|---|---|
| L1 | Introduction — What Are Agentic Systems? | [youtu.be/DGI4vucR71w](https://youtu.be/DGI4vucR71w) |
| L2 | LLMs for Builders | [youtu.be/Vr1NzH8bT44](https://youtu.be/Vr1NzH8bT44) |
| L3 | Retrieval-Augmented Generation (RAG) | [youtu.be/psLc-46GqY0](https://youtu.be/psLc-46GqY0) |
| L4 | Tool Use & Function Calling | [youtu.be/s0S38lz6O7M](https://youtu.be/s0S38lz6O7M) |
| L5 | Frameworks & Orchestration | [youtu.be/q0Q-Hy8TTps](https://youtu.be/q0Q-Hy8TTps) |
| L6 | Agent Design Patterns & Scaffolds | [youtu.be/JC_pLC5EX_w](https://youtu.be/JC_pLC5EX_w) |
| L7 | Agent Memory Architectures | [youtu.be/qh5tP6PBZ6U](https://youtu.be/qh5tP6PBZ6U) |
| L8 | Multi-Agent Systems | [youtu.be/TlX_ft_PQIM](https://youtu.be/TlX_ft_PQIM) |
| L9 | Optimization | [youtu.be/e_m99aR7_3Q](https://youtu.be/e_m99aR7_3Q) |
| L10 | Terminal-Bench / Harbor | [youtu.be/7GW-9ug2nvw](https://youtu.be/7GW-9ug2nvw) |
| L11 | What Data Do Agents Need? | [youtu.be/HbgZFwWj4vY](https://youtu.be/HbgZFwWj4vY) |
| L12 | Data Selection & Quality | [youtu.be/y2cwbmOy12U](https://youtu.be/y2cwbmOy12U) |
| L13 | Evaluation Fundamentals & Benchmark Design | [youtu.be/_iVIugwpiUI](https://youtu.be/_iVIugwpiUI) |
| 11/9 | Fireside Chat with Andrew Ng | [youtu.be/aDHf1r6ZZRA](https://youtu.be/aDHf1r6ZZRA) |
| L15 | LLM-as-Judge & Evaluation Infrastructure | [youtu.be/J61-q-mk9y0](https://youtu.be/J61-q-mk9y0) |
| 11/16 | Guest Lecture: SWE-bench | [youtu.be/heiGKFgvJvk](https://youtu.be/heiGKFgvJvk) |
| L17 | Safety | [youtu.be/svGRZtwuUs4](https://youtu.be/svGRZtwuUs4) |
| L18 | Coding & Software Agents | [youtu.be/kx6314HoVPI](https://youtu.be/kx6314HoVPI) |
| L19 | Proactive Agents | [youtu.be/qGPH0rxoBwE](https://youtu.be/qGPH0rxoBwE) |

口径（必须遵守）：
- **目前官网记录到这 19 条**。12/9 Demo Day 没有录像。课程录像仍可能只在 Canvas 提供完整版。
- **11-28 的 L11 / L12 两条链接错位一格，12-04 已改**：`HbgZFwWj4vY` 是 L11，`y2cwbmOy12U` 是 L12，`_iVIugwpiUI` 是 L13。旧记录把后两条当成了 L11 / L12。
- **「官网挂了链接」≠「视频公开可看」**。本环境尚未验证 YouTube 链接是否公开、是否仍有效；需要本人用无痕窗口点开确认。
- 不要把这 19 条当成「本课已全面公开录像」的证据。

## 和本仓库 podcasts 主线的对照（自学用，不是课程内容）

这门课的骨架几乎就是今年订阅源在讲的同一层：harness、评测四元组、MCP、安全护栏、coding agent、长运行 agent。对照本地报告：

- [2026 年 blogs 洞察总报告](../../../all-recent-ai-insights/2026Q3/2026-09/W39/2026-09-27-ai-blogs-year-to-date-insights.md)
- [AI Engineering 与 Harness](../../../all-recent-ai-insights/2026Q3/2026-08/W35/2026-08-29-ai-engineering-skills-and-harness.md)

不要把课程作业规格读成本地采集事实。
