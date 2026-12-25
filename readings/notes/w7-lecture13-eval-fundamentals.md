# L13 · Evaluation Fundamentals & Benchmark Design（Week 7 · Wed Nov 4）

> 讲义：[lecture13.pdf](../../slides/lecture13.pdf)，**71 页**，Diyi Yang / Michael Ryan / John Yang。页码一律指 **PDF 页**。
> 来源快照：[readings/pages/2026-11-08](../pages/2026-11-08/README.md)。官方主阅读：[Establishing Best Practices for Building Rigorous Agentic Benchmarks](../papers/05-data-evaluation/2507.02825-agentic-benchmarks.pdf)；补充：[Press, How to Build Good Language Modeling Benchmarks](../blogs/w7-press-good-lm-benchmarks.md)、[tinyBenchmarks](../papers/05-data-evaluation/2402.14992-tinybenchmarks.pdf)。
>
> **这一讲是 HW2 §4 的教科书版本**：题面里那条 70 分的评分表（Reproducibility / Capability / Task–verifier fidelity / Difficulty / Report），每一栏在这里都有对应的一节。

## 一句话

先讲「benchmark 是什么」（prompt 集合 + 指标），再讲 agent benchmark 的特殊性（任务 + 环境 + 多轮 + 验证），然后给两套检查表：**任务好不好**（7 条）与**分数可信不可信**（4 条）。**任务设计决定上限，评测协议决定能不能比。**

## 1. 什么是 benchmark（p3–p24）

### 从「损失下降」到「能做任务」

早年评估就是 `response = LM(prompt)`（p7），后来任务集合打包成 GLUE / SuperGLUE / MMLU / HELM 一类套件（p10）。模型变强后，评估沿着四个方向变难（p11）：

| 想测什么 | 演化的形态 |
|---|---|
| 能做人类考试吗 | 考试类：MMLU → MMLU-Pro → GPQA → HLE |
| 能聊吗 | 对话类：AlpacaEval（胜率/Elo）→ ChatbotArena（真实用户 prompt） |
| 安全吗 | 安全类：HarmBench（红队成功率）、AIR-Bench（5,694 prompt / 314 风险类目） |
| **能多轮与环境交互完成任务吗** | **agent 类 ← 本课的主场** |

p24 的小结给了最小定义：**benchmark = 一组 prompt + 一个报告性能的指标**；其余差别都在任务形态、期望输出和打分方式上。

### 为什么重要：三个作用与一条定律（p26–p28）

- **测量**（拿它做实验）、**方向**（让领域围绕共同问题）、**沟通**（"+5 on X" 对所有人都同一含义）。
- 反面是 **Goodhart**（p28）：「当一个度量变成目标，它就不再是好度量。」讲义的例子很好用——按长度给作文打分，你得到的是长作文，不一定是好作文。

## 2. agent benchmark 的定义（p30–p37）

p30 给了 agent benchmark 的三处不同：

| | 普通 LM benchmark | agent benchmark |
|---|---|---|
| 输入 | 一个 prompt | **一个任务 + 一个可行动的环境** |
| 交互 | 一次回答 | **多轮 action ⇔ observation** |
| 输出 | 文本 | **一条轨迹 + 被改变的环境状态** |

p32 把它拆成**两大件**：

1. **任务表述（task formulation）**：问题陈述 / 环境 / 验证（p34–p36）
2. **评测协议（evaluation protocol）**（p37）——「不绑定具体 benchmark 的、agent 特有的参数」：
   - 每个任务跑几次 rollout？
   - rollout 怎么终止（最大轮数 / 墙钟 / 算力预算 / agent 自己说停）？
   - LM 配置（推理强度、temperature）
   - **harness 固定还是自带（BYO）？允许哪些工具？允许联网吗？**
   - 多次运行怎么聚合？报告哪些维度（成本、轮数、token）？

> **口径对照**：课站对 L13 的一句话描述里写的是 **4-tuple（request, environment, stopping criteria, scorer）**，讲义正文用的是「任务表述 + 评测协议」。两套是同一件事的两种切法——把四元组的 stopping criteria 与 request 里的运行参数归到「协议」这一侧，剩下的 environment / scorer 归到「任务表述」。本仓库 [midterm/](../../midterm/README.md) 与本周计划用的是四元组，看讲义时注意这个对应关系。

## 3. 十二个案例（p39–p50）

课的顺序本身就是一条演化线，重点不在记名字，而在看**「验证方式」如何跟着环境变**：

| 环境 | 基准 | 一年 | 验证方式 |
|---|---|---|---|
| 纯文本游戏 | TextWorld | 2018 | 任务是否完成（程序判定） |
| 文本化的具身环境 | ALFWorld | 2020 | 目标状态达成 |
| 模拟电商 | WebShop | 2022 | 购买项与指令的**匹配度**（连续分） |
| 真实仓库 + 单元测试 | SWE-bench | 2023 | **跑仓库自己的测试**（FAIL_TO_PASS / PASS_TO_PASS） |
| 自托管的真实网站 | WebArena | 2023 | 结果状态（"graded on the outcome"） |
| 客服对话 + 政策 | τ-bench | 2024 | **最终数据库状态**（不是对话内容） |
| 真实终端工作流 | Terminal-Bench | 2026 | 每任务独立 Docker + 测试（89 个任务） |
| 完整桌面 | OSWorld | 2024 | 检查**最终系统状态** |
| 代码竞技场 | CodeClash | 2025 | 多轮锦标赛头对头；**给目标不给指令** |
| 深网检索 | BrowseComp | 2025 | 找到即易验（难在找，不难在判） |
| 长期经营的模拟生意 | VendingBench | 2025 | 最终净资产 |
| ML 研究任务 | AIRS-bench | 2026 | 对照人类 SOTA（20 个任务） |

两个可以带走的设计直觉：

- **验证要落在「状态」，不要落在「文本」**。τ-bench 只看数据库、VendingBench 只看净资产、OSWorld 只看系统状态——这些基准都不去评 agent 说了什么，只评世界变成了什么样。
- **难度应该来自「找」而不是「判」**（BrowseComp 的提法）：难在需要持续、创造性的浏览，一旦找到就很容易验证。这正好是 HW2 想要的形状。

## 4. 好 benchmark 的七条（p52–p62）

p52 先声明两件事：**(a) 这些性质之间有天然张力**（难 vs 跑得动，自然 vs 好验证）；**(b) benchmark 是「活的软件」**，性质会随模型演化。

| 性质 | 判据 | 落地检查 |
|---|---|---|
| **Challenging** | 还有提升空间 | 模型现在做不到，但不是因为说不清 |
| **Natural** | 反映真实工作 | 不是为难点而难 |
| **Discriminative** | 能分开你关心的系统 | 在强/弱模型间给出不同分数 |
| **Easy to Run** | 一条命令最好 | 有 setup 脚本、系统要求写清、配置走 CLI 不改代码 |
| **Easy to Verify** | (a) 跑得顺 (b) 是指标 | 见下 |
| **Interpretable** | 失败能看出为什么 | 轨迹可分析 |
| **Durable** | 抗污染、抗作弊 | 任务不能被 reward hack |

**Easy to Verify 那一页（p58）值得单独看**：它用「写一部好电视剧」当反例，列出三条退路各自的毛病——LLM-as-judge（偏爱长度和自己的文风、可被 game、随 prompt 漂移）、线上评测（被营销干扰、一次发布只有一个样本、一个月才一个数据点）、启发式代理（评奖/影评，主观、样本小、滞后）。**没有一条干净**，所以设计任务时要先问「这个能力能不能被便宜且准确地判」。

p61 的生命周期：**Propose → Adapt → Saturate → Replace**，每个领域都给了一条实证链：

```
考试：MMLU → MMLU-Pro → GPQA → HLE
数学：GSM8K → MATH → AIME → FrontierMath
对话：MT-Bench → AlpacaEval(length-controlled) → Arena-Hard
代码：SWE-bench Verified → Multilingual → Pro → DeepSWE
CUA/Web：WebShop → WebArena → OSWorld → BrowseComp
终端：Terminal-Bench 1.0 → 2.1 → 4.0
工具/客服：ToolEmu → τ-bench → τ²-bench
```

## 5. 分数可信的四条（p64–p69）

p64 的区分很关键：**好 benchmark 管任务表述，可信的分数管评测协议。** 任务造得好、协议不守，数字仍然不可比。

| | 要求 | 具体 |
|---|---|---|
| **Fair** | 跟同一套协议，才能上同一张榜 | 对齐 scaffold + 工具、轮数/时间/成本预算、模型设置、次数、联网与资源；**偏离就写清楚怎么偏的** |
| **Reproducible** | 别人能跑出同一个数 | 同上那张清单，且**版本要钉死并记录**（模型快照、harness、数据集、镜像） |
| **Transparent** | 报告的要比数字多 | 运行次数、误差棒、成本、被排除的任务 |
| **Honest** | 测试集只用来测，不用来调 | 不在 test 上调；不挑最好的一次（跑 10 次报 pass@1 等于报最幸运的一次）；**开源的系统和报数的系统必须是同一个** |

p67 的例子把 Transparent 讲透了：表面 70% > 67%，但补上信息后这 3% 落在误差棒内，而高分那次的单任务成本是 3 倍。p68 的 ImageNet 2015 取消资格是 Honest 的历史注脚。

## 6. 与 HW2 的逐条对应

这是本讲对本学期最实际的用处。题面 §4.5 的五栏评分，几乎是这七条性质的重新切分：

| HW2 评分栏（分值） | 对应本讲 | 具体判据 |
|---|---|---|
| **Reproducibility**（10） | Easy to Run + Reproducible | 从**提交的那个 commit** 重建、oracle 走同一个 verifier 拿满 1 分、oracle + 5 次尝试共 6 份 artifact 齐全 |
| **Capability**（15） | Natural + Challenging | 能力真实有用、必须多轮（探索→动手→看结果→调整）、不能一条命令办到 |
| **Task–verifier fidelity**（15） | Easy to Verify + Durable | 题面写的每条都被查、verifier 查的每条都在题面里、不做事／初始状态得 0、不同正确解也得分、**不能只查文件存在或 grep 关键词**；奖励落在 `[0,1]` |
| **Difficulty**（20） | Challenging + Discriminative | **5 分**：五次里最多成功两次（按**他们**跑的结果算）；**15 分**：失败来自能力短板，不是因为含糊、隐藏假设或人为约束 |
| **Report**（10） | Transparent + Honest | 五次结果如实报、解读到位 |

三条最容易被忽略、但本讲讲得最清楚的：

1. **「Easy to Run：一条命令」**不是体验问题，是 Reproducibility 的实质。HW2 用 Harbor 把这个成本压到了 `uv run harbor run --path ...`，剩下的负担全在 Dockerfile 是否从干净环境构建成功。
2. **「Fair／Reproducible 是同一张清单」**——scaffold、工具、预算、模型设置、次数、联网。HW2 用 `pinned_agent:MiniSweAgent` + `--n-attempts 5` + 固定模型把这张清单替你钉死了；**你要钉的是自己那一侧**（镜像版本、初始资产）。
3. **「Honest：跑 10 次报 pass@1 等于报最幸运的一次」** 是 HW2 明写「提交全部 5 次、不许只交好看的」的出处。这条在 agent 评测里尤其致命，因为 agent 的方差比单次生成大得多。

## 7. 本轮落盘的引用文献

L13 引用的基准里，本库已有：[SWE-bench](../papers/07-applications/03-coding-benchmarks/2310.06770-swe-bench.pdf) · [OSWorld](../papers/07-applications/05-general-agent-benchmarks/2404.07972-osworld.pdf) · [WebShop](../papers/07-applications/05-general-agent-benchmarks/2207.01206-webshop.pdf) · [Terminal-Bench](../papers/04-multi-agent-optimization/2601.11868-terminal-bench.pdf) · [Agentic Benchmarks 最佳实践](../papers/05-data-evaluation/2507.02825-agentic-benchmarks.pdf) · [LLM-as-a-Judge](../papers/05-data-evaluation/2306.05685-llm-as-judge.pdf) · [tinyBenchmarks](../papers/05-data-evaluation/2402.14992-tinybenchmarks.pdf)。

本轮新补四个案例的论文：

| 讲 | 论文 | 本地 |
|---|---|---|
| p40 | [ALFWorld](../papers/07-applications/05-general-agent-benchmarks/2010.03768-alfworld.pdf) | ✔ 21 页 |
| p43 | [WebArena](../papers/07-applications/05-general-agent-benchmarks/2307.13854-webarena.pdf) | ✔ 22 页 |
| p44 | [τ-bench](../papers/07-applications/05-general-agent-benchmarks/2406.12045-tau-bench.pdf) | ✔ 50 页 |
| p48 | [BrowseComp](../papers/07-applications/05-general-agent-benchmarks/2504.12516-browsecomp.pdf) | ✔ 11 页 |

其余案例（TextWorld 2018、CodeClash 2025、VendingBench 2025、AIRS-bench 2026）本轮只留讲义引用，未落盘 PDF；考试类与对话类的经典基准（MMLU / MMLU-Pro / GPQA / HLE / AlpacaEval / ChatbotArena / HarmBench / AIR-Bench）同理——它们服务于「benchmark 谱系」的叙述，不是本课的分析对象。
