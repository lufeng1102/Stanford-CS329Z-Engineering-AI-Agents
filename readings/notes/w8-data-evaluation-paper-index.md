# `05-data-evaluation/` 论文索引：归组、本地状态与一句话核心工作

> 整理：2026-11-09。范围：[`readings/papers/05-data-evaluation/`](../papers/05-data-evaluation/) 下全部 **20 篇 PDF + 4 篇 HTML 镜像**，共 24 篇。
> **证据边界**：以下「硬结论」全部摘自各篇 PDF **首页题名与摘要原文**（HTML 那 4 篇取自镜像正文 abstract 段），**未复现任何实验**；数字一律为**作者自报**，不得当作本地实测。
> 与 [`course-readings-2026-10-31.md`](course-readings-2026-10-31.md) 对齐：该文件记录**官方课表**口径；本文件在此基础上补全**讲义引用**（L11 / L12，带页码）。两者不一致时以 course-readings 为准并注明。

## 归组规则

一篇论文可能同时有多个身份，本文件按以下优先级标注，**不重复计篇**：

1. **主阅读 / 补充** —— 官方课表 readings（以 `course-readings-2026-10-31.md` 为准）。
2. **讲义引用** —— 出现在 L11（What Data Do Agents Need?）或 L12（Data Selection & Quality）PDF 页脚，带页码。

> ⚠️ **修正一处早先口径**：先前口头小结把 12 篇记为「无课程归组」，**这不准确**。逐篇核对后：11 篇是 **L12 讲义引用**（页码见 [`w7-lecture12-data-selection-quality.md`](w7-lecture12-data-selection-quality.md)「本轮落盘的引用文献」表），4 篇 HTML 镜像 + OpenCUA 是 **L11 讲义引用**（见 [`w6-lecture11-reference-index.md`](w6-lecture11-reference-index.md)）。**真正的「无归组」条目为零。**

## 总览

24 篇按**主要身份**归组（交叉身份在备注里说明，不重复计）：

| 归组 | 篇数 | 论文 |
|---|---:|---|
| A. 主阅读 | 5 | Rigorous Agentic Benchmarks、Who Validates the Validators、SWE-smith、LLM-as-a-Judge、AutoMetrics |
| B. 补充 | 4 | LLM Annotation Survey、LIMA、tinyBenchmarks、AutoLibra |
| C. 讲义引用 · L11 | 4 | Mind2Web、SWE-RL、SWE-rebench、DreamGym（均为 HTML 镜像） |
| D. 讲义引用 · L12 | 10 | APIGen、CodeMidas、DAPO、Lego-RL、WebRL、Verification Horizon、SWE-Prime、NAT、LIMI、AgentRefine |
| E. 讲义引用 · L11（兼 CUA 材料） | 1 | OpenCUA（L11 p26–p28） |
| 合计 | **24** | |

交叉身份（已在表中标出，不重复计数）：**SWE-smith** = A + L10 主阅读 + L12 p65–67；**AutoMetrics / AutoLibra** = A / B（W8，不在讲义引用表中）；**OpenCUA** 同时是 L11 引用与该表唯一带全文的 computer-use 材料。

> **实际核对结论**：24 篇**全部**有可追溯的官方课表或讲义页码出处，没有一篇是「无归组」。

## 1. 主阅读（官方课表 readings）

| 论文 | 课程 | 本地 | 核心工作与作者自报结论 |
|---|---|---|---|
| [Rigorous Agentic Benchmarks: ABC](https://arxiv.org/abs/2507.02825) | W7 Evaluation Fundamentals | [PDF 39 页](../papers/05-data-evaluation/2507.02825-agentic-benchmarks.pdf) | 提出 **Agentic Benchmark Checklist (ABC)**；指出 SWE-bench-Verified 测试用例不足、τ-bench 把空响应算成功，可致性能**相对高估／低估达 100%**；用于 CVE-Bench 把高估压低 **33%** |
| [Who Validates the Validators?](https://arxiv.org/abs/2404.12272) | W7 Data Selection & Quality | [PDF 16 页](../papers/05-data-evaluation/2404.12272-who-validates-validators.pdf) | EvalGen 混合主动式系统：让用户给 LLM 输出打标，据此筛选 LLM 生成的评测函数（prompt 或代码）；提出 **criteria drift**——人需标准才能打分，但打分过程本身在定义标准 |
| [SWE-smith](https://arxiv.org/abs/2504.21798) | W7 主阅读 · L10 主阅读 · L12 引用 p65–p67 | [PDF 46 页](../papers/05-data-evaluation/2504.21798-swe-smith.pdf) | 给定任意 Python 仓库自动建执行环境并**注入 bug** 合成任务；**50k 实例 / 128 仓库**，比此前大一个数量级；SWE-agent-LM-32B 在 SWE-bench Verified **40.2% Pass@1**（开源 SOTA）；开源全链路 |
| [LLM-as-a-Judge (MT-Bench / Chatbot Arena)](https://arxiv.org/abs/2306.05685) | W8 LLM-as-Judge | [PDF 29 页](../papers/05-data-evaluation/2306.05685-llm-as-judge.pdf) | 提出 MT-bench 与 Chatbot Arena 两个 benchmark；系统检验 **position / verbosity / self-enhancement** 三类偏差与受限推理能力并提出缓解；GPT-4 judge 与人类一致率 **>80%**，与人与人一致率同档 |
| [AutoMetrics](https://arxiv.org/abs/2512.17267) | W8 LLM-as-Judge | [PDF 56 页](../papers/05-data-evaluation/2512.17267-autometrics.pdf) | 检索 **MetricBank（48 个指标）** + 由轻量人类反馈生成的 judge 准则，**用回归组合**最大化与人类信号的相关性；5 个任务上 Kendall 相关性较 LLM-as-Judge 最高 **+33.4%**，**<100 条反馈**即可；可作 proxy reward，效果等同可验证奖励 |

## 2. 补充（官方课表 readings）

| 论文 | 课程 | 本地 | 核心工作与作者自报结论 |
|---|---|---|---|
| [LLMs for Data Annotation and Synthesis: A Survey](https://aclanthology.org/2024.emnlp-main.54/) | W6 | [PDF 28 页](../papers/05-data-evaluation/2024.emnlp-main.54-llm-annotation-survey.pdf) | 综述 LLM 用于数据标注与合成的三条线：标注生成、生成标注的质量、挑战与伦理 |
| [LIMA: Less Is More for Alignment](https://arxiv.org/abs/2305.11206) | W7 Data Selection & Quality | [PDF 15 页](../papers/05-data-evaluation/2305.11206-lima.pdf) | 仅 **1,000 条**精选 prompt–response 做 SFT，**不用 RLHF**；人工对照中与 GPT-4 持平或更优 **43%**、对 Bard **58%**、对 DaVinci003 **65%**；结论：知识几乎全在预训练，对齐只需极少量数据 |
| [tinyBenchmarks](https://arxiv.org/abs/2402.14992) | W7 Evaluation Fundamentals | [PDF 24 页](../papers/05-data-evaluation/2402.14992-tinybenchmarks.pdf) | 用评测理论选代表样本并校准；**MMLU 14K→100 题**即可准确估计；HELM 单模型评测原本需 **>4K GPU 小时**；发布 Open LLM Leaderboard / MMLU / HELM / AlpacaEval 2.0 的 tiny 版本 |
| [AutoLibra](https://arxiv.org/abs/2505.02820) | W8 LLM-as-Judge | [PDF 67 页](../papers/05-data-evaluation/2505.02820-autolibra.pdf) · arXiv 对应版（OpenReview 直连 403） | 把**开放式人类反馈**（如「按钮禁用就别再点」）归约为细粒度指标，再驱动 LLM-as-Judge；提出 **coverage / redundancy** 两个元指标评估指标集本身；两条应用：辅助 prompt 迭代、agent 自调节 |

## 3. 讲义引用（L11 · What Data Do Agents Need?，HTML 镜像版）

| 论文 | 本地 | 核心工作 |
|---|---|---|
| [Mind2Web](https://arxiv.org/abs/2306.06070) | [HTML 镜像](../papers/05-data-evaluation/html/2306.06070-mind2web.md) | 首个**通用网页 agent** 数据集：**2,000+ 任务 / 137 网站 / 31 领域**，用真实网站而非模拟站；论证原始 HTML 过长，需先做元素筛选 |
| [SWE-RL](https://arxiv.org/abs/2502.18449) | [HTML 镜像](../papers/05-data-evaluation/html/2502.18449-swe-rl.md) | 首个把 RL 扩到真实软件工程的工作；用**基于规则的轻量 reward**（解与标准解相似度）从开源演化史（快照、变更、issue、PR）学习 |
| [SWE-rebench](https://arxiv.org/abs/2505.20411) | [HTML 镜像](../papers/05-data-evaluation/html/2505.20411-swe-rebench.md) | 从真实仓库**持续流式抽取**交互式 SWE 任务；同时解决训练数据稀缺与静态 benchmark 被污染／过时两个问题 |
| [DreamGym: Scaling Agent Learning via Experience Synthesis](https://arxiv.org/abs/2511.03773) | [HTML 镜像](../papers/05-data-evaluation/html/2511.03773-dreamgym.md) | 不依赖昂贵真实环境 rollout，**把环境动力学蒸馏成基于推理的经验模型**产生一致的状态转移与反馈，支撑可扩展的在线 RL 经验收集 |

> ⚠️ 这 4 篇是 **ar5iv 镜像版**，日期 2026-10-31，**可能早于 arXiv 最新修订**，不能当作最新 PDF 的逐字节替代（该风险在 `latest-required-agent-papers-2026-10-31.md` 已因 Scaling Agent Systems 的版本差异被实测过一次）。

## 4. 讲义引用（L12 · Data Selection & Quality，带 PDF 页码）

页码对齐 [`w7-lecture12-data-selection-quality.md`](w7-lecture12-data-selection-quality.md)。

| 论文 | L12 页 | 本地 | 核心工作与作者自报结论 |
|---|---|---:|---|
| [APIGen](https://arxiv.org/abs/2406.18518) | p19 | [PDF 20 页](../papers/05-data-evaluation/2406.18518-apigen.pdf) | 函数调用数据合成管线，三级验证：格式校验 → **真实执行** → 语义校验；3,673 个可执行 API / 21 类；**7B 在 BFCL 超过多个 GPT-4**，1B 超过 GPT-3.5-Turbo；放出 6 万条数据 |
| [CodeMidas](https://arxiv.org/abs/2609.22068) | p20–p24 | [PDF 15 页](../papers/05-data-evaluation/2609.22068-codemidas.pdf) | **只用源码本身**构造 agentic RL 环境，不依赖 issue/commit；**5,545 任务 / 3,185 仓库 / 23 语言 / 15 领域**；MiMo-V2.5 + GRPO：DeepSWE **+11.7%**、ProgramBench **+17%**、Terminal-Bench v2.1 **+8.5%** |
| [DAPO](https://arxiv.org/abs/2503.14476) | p25–p27 | [PDF 16 页](../papers/05-data-evaluation/2503.14476-dapo.pdf) | 开源大规模 LLM RL 系统，公布四项关键技术（Decoupled Clip 等）；Qwen2.5-32B 在 AIME 2024 达 **50 分**，用 **50% 训练步数**超过 DeepSeek-R1-Zero-Qwen-32B |
| [Lego-RL](https://arxiv.org/abs/2608.17393) | p28–p31 | [PDF 31 页](../papers/05-data-evaluation/2608.17393-lego-rl.pdf) | 让 policy-gradient 训练**直接对接原生 coding harness 而不改其控制流**；三支柱：进程内 LLM 代理（token 级对齐）、沙箱编排（镜像缓存 + 分阶段防 reward hacking）、可观测训练；Qwen3.5-35B-A3B：OpenHands SDK 64.0→**70.4%**、Claude Code 62.4→68.2%、OpenCode 57.2→66.6%，rollout–train 概率相关性 **>0.99** |
| [WebRL](https://arxiv.org/abs/2411.02337) | p32–p34 | [PDF 32 页](../papers/05-data-evaluation/2411.02337-webrl.pdf) | 自演化在线课程 RL：从**失败尝试生成新任务** + 结果监督奖励模型（ORM）+ 自适应策略；WebArena-Lite 上 Llama-3.1-8B **4.8%→42.4%**、GLM-4-9B **6.1%→43%**，超过 GPT-4-Turbo 17.6% / GPT-4o 13.9% |
| [The Verification Horizon](https://arxiv.org/abs/2606.26300) | p37–p41 | [PDF 51 页](../papers/05-data-evaluation/2606.26300-verification-horizon.pdf) | Qwen 团队论证「**验证比生成更难**」的反转；验证信号按 **scalability / faithfulness / robustness** 三维评估，三者兼得是核心难题；研究四类 reward（test / rubric / user / agent verifier），点名 reward hacking 与信号饱和；结论：**没有固定 reward 能随 policy 变强持续有效，验证必须与生成器共同演化** |
| [SWE-Prime](https://arxiv.org/abs/2608.27449) | p42–p44 | [PDF 9 页](../papers/05-data-evaluation/2608.27449-swe-prime.pdf) | 两阶段 SFT 数据选择：轨迹级（过程质量／结果质量／代表性）+ 段级（贡献度／可学性／风险），段仍需保留以维持上下文、只是不进 loss；用**前 10% 轨迹**训练**反超全量** resolved 数据，SWE-Bench Pro / Verified 相对 **+12.2% / +24.2%** |
| [NAT: Learning From Failure](https://arxiv.org/abs/2402.11651) | p45–p47 | [PDF 13 页](../papers/05-data-evaluation/2402.11651-learning-from-failure-nat.pdf) | 指出只用成功轨迹导致数据稀缺，**把失败轨迹纳入微调**；作者：Wang、Li、Han、Zhang、Baldwin（LibrAI / MBZUAI / Melbourne）。<br>⚠️ 本次仅取到题名与摘要开头，**未精读全文，故此处不摘录自报增益数字** |
| [LIMI: Less is More for Agency](https://arxiv.org/abs/2509.17567) | p53–p57 | [PDF 28 页](../papers/05-data-evaluation/2509.17567-limi.pdf) | 把 LIMA 的「少即是多」推到 agency：**78 个样本**在 AgencyBench 达 **73.5%**（Kimi-K2-Instruct 24.1%、GLM-4.5 45.1%、Qwen3-235B 27.5%）；比用 10,000 样本训练的模型高 **53.7%**，样本少 **128 倍**；提出 **Agency Efficiency Principle** |
| [AgentRefine](https://arxiv.org/abs/2501.01702) | p61–p64 | [PDF 20 页](../papers/05-data-evaluation/2501.01702-agentrefine.pdf) | 诊断 agent 微调泛化差的病根：过拟合少数人工环境、只记住 observation–action 映射、卡在同一错误；解法是让模型**依环境反馈纠正自己的错误动作**（refinement tuning） |
| [SWE-smith](https://arxiv.org/abs/2504.21798) | p65–p67 | 见 §1 | 同上（L10 主阅读） |

> NAT 那篇我只取到题名与摘要开头，**没有全文精读**；其摘要明确的问题是「失败轨迹被丢弃造成数据稀缺」，但**自报增益数字我未摘录**，故此处留空，避免编造。

## 5. OpenCUA：L11 引用，兼作 CUA 材料

| 论文 | 本地 | 核心工作与作者自报结论 | 说明 |
|---|---|---|---|
| [OpenCUA](https://arxiv.org/abs/2508.09123) | [PDF 44 页](../papers/05-data-evaluation/2508.09123-opencua.pdf) | 开源 computer-use 框架三件套：(1) 捕获人类操作的标注基建；(2) **AgentNet**——首个跨 **3 个 OS / 200+ 应用与网站**的大规模 CUA 任务数据集；(3) 把示范转成 state–action 对并附反思式长 CoT 的管线，随数据扩展性能稳定提升 | 记为 **L11 讲义引用 p26–p28**（见 `w6-lecture11-reference-index.md`）。单独成节，是因为它是 L11 引用表里**唯一带 PDF 全文**的 CUA 材料 |

> **口径修正登记**：本轮核对把 24 篇全部追到了上游出处（课表或讲义页码），没有「无归组」条目。若后续发现某篇其实是按主线人工补入、上游查无实据，**应在本节新增一行单独登记并写明「上游未找到」**，不要默认归给讲义。

## 6. 在你本周 verifier 决策上的直接用法

本周（W8）的产出是「一个与 verifier 直接相关的改动」，按证据强度排序：

1. **先读 Verification Horizon（p37–p41）当自查表**：七类捷径 + 三维信号质量。你的自编任务能不能靠读 git 历史、读可见测试、改 harness 蒙过去？
2. **ABC checklist** 用来检查 reward 设计本身：测试用例够不够、空响应怎么算。
3. **AutoMetrics / LLM-as-a-Judge** 决定要不要引入 judge、以及 judge 的偏差如何记账（position / verbosity / self-enhancement）。
4. **SWE-Prime / LIMI / LIMA** 是「数据量不是关键，选择才是」的证据，与 HW2 只做一个任务、把力气放在可判定性上同向。

**口径提醒**：以上全部是论文自报。你的 Week 8 笔记里引用时应写成「论文报告 X%」，与本地 deterministic / fixture replay / Agent live 三类证据分栏，不要合并成一组数字。

## 2026-11-14 追加：L15（LLM-as-Judge）讲义引用缺口

11/11 那一讲的讲义 **`slides/lecture15.pdf`（88 页，`pdfinfo` 题名 `[13] LLM-as-Judge`）** 已落盘，它引用的论文**不在本目录内**，本地全缺：

| 论文 | 出处 | 在讲义中的位置 |
|---|---|---|
| G-Eval | Liu et al., EMNLP 2023 | p27–p29 |
| GPTScore | Fu et al., NAACL 2024 | p30–p32 |
| Can LLMs Replace Human Evaluation? | Chiang & Lee, ACL 2023 | p33–p35 |
| Learning to Summarize from Human Feedback | Stiennon et al., NeurIPS 2020 | p39–p41 |
| InstructGPT | Ouyang et al., NeurIPS 2022 | p42–p44 |
| Prometheus | Kim et al., ICLR 2024 | p49–p51 |
| WebVoyager | He et al., ACL 2024 | p56–p59 |
| Autonomous Evaluation and Refinement of Digital Agents | Pan et al., COLM 2024 | p60–p63 |
| Agent-as-a-Judge | Zhuge et al., ICML 2025 | p64–p66 |
| LLMs Are Not Fair Evaluators | Wang et al., ACL 2024 | p71–p74（⚠️ 见下） |
| Length-Controlled AlpacaEval | Dubois et al., COLM 2024 | p75–p78 |

**本轮未下载这些 PDF**，只是登记缺口。其中 **MT-Bench / LLM-as-a-Judge、AutoMetrics、AutoLibra 三篇已在库**（本文件 §1/§2），即课表 readings 与讲义的重合部分。

> ⚠️ **讲义 p72/p73/p74 是错的**：标题写 "LLMs Are Not Fair Evaluators"，但 Method 与 Findings 文字整段复制自 Agent-as-a-Judge（p65/p66）——写的是 DevAI、~90% vs ~70%、97% less cost。p72 与 p73 逐字相同。**引用这几页必须回原论文。**

## 相关文件

- 官方课表口径：[course-readings-2026-10-31.md](course-readings-2026-10-31.md)
- L11 讲义引用表：[w6-lecture11-reference-index.md](w6-lecture11-reference-index.md)
- L12 讲义笔记与页码表：[w7-lecture12-data-selection-quality.md](w7-lecture12-data-selection-quality.md)
- L13 评测基础：[w7-lecture13-eval-fundamentals.md](w7-lecture13-eval-fundamentals.md)
- L15 讲义：[slides/lecture15.pdf](../../slides/lecture15.pdf) · 来源快照：[2026-11-14](../pages/2026-11-14/README.md)
- 本周计划：[2026-11-09-本周.md](../../../../学习计划/2026-11-09-本周.md)
