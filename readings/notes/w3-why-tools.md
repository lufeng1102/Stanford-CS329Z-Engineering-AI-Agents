# Week 3 · Why Tools? + 怎么学会调用（L4 p17–35 四篇底稿 · p46–57 接口与规模化）

> 课：Mon Oct 5 · *Tool Use & Function Calling*（[lecture04.pdf](../../slides/lecture04.pdf)）。**页码口径（2026-10-10 用 `pdfinfo` 与逐页文本重新核过，推翻旧写法）**：PDF 是 **68 页**，但 slide 上印的编号标到 **71** —— deck **跳掉了 label 14 / 66 / 67** 三个号，所以两者**不是固定差 1**，而是分段：label 1–13 ↔ PDF 1–13（差 0）· label 15–65 ↔ PDF 14–64（差 1）· label 68–71 ↔ PDF 65–68（差 3）。**本笔记全篇一律用 slide label**，不写 PDF 页。全讲七段：RAG 收尾 · Why tools（**p18**，证据在 p16–17）· What are tools（**p19–21**：Wang 定义 · Scenarios of Tool Use · Basic Tool Use Examples）· Learning to call tools（**p23–35**）· Gorilla（**p41–45**，ToolLLM 在 p38–39）· 三代接口（**p48–57**）· 评测与失败模式（**p59–71**）。**前两段底下垫的四篇论文合在这里写**；「What are tools?」那三页只有 slide、没有论文，本笔记未逐页收。
> 论文 · 一：[Dziri et al., **Faith and Fate: Limits of Transformers on Compositionality**](../papers/03-building-agents/2305.18654-faith-and-fate-limits-of-transformers.pdf) —— NeurIPS 2023（37th），arXiv `2305.18654v3`（2023-10-31），**40 页 / 6.2MB**
> 论文 · 二：[Wang et al., **What Are Tools Anyway? A Survey from the Language Model Perspective**](../papers/03-building-agents/2403.15452-what-are-tools-anyway.pdf) —— arXiv `2403.15452v1`（2024-03-18），**20 页 / 1.1MB**。本地这版无会议页眉，按预印本记
> 论文 · 三：[Schick et al., **Toolformer: Language Models Can Teach Themselves to Use Tools**](../papers/01-foundations-llms/2302.04761-toolformer.pdf) —— NeurIPS 2023，arXiv `2302.04761v1`（2023-02-09），**17 页**。**L2 页脚时已下**，故落在 `01-foundations-llms/`；跨课精读另见 [toolformer.md](../../../CMU-11-768/readings/notes/toolformer.md)（11-768 L01）
> 论文 · 四：[Hao et al., **ToolkenGPT: Augmenting Frozen Language Models with Massive Tools via Tool Embeddings**](../papers/03-building-agents/2305.11554-toolkengpt.pdf) —— **NeurIPS 2023**（37th），arXiv `2305.11554v4`（2024-01-15），**25 页**。⚠️ 课件写的是 `Hao et al., 2024` —— **那是 v4 的年份，不是发表年份**
> 归属：**L4 内联引用**（L4 没有 `Image Credit` 页脚，引用写在正文括号里）—— Dziri 在 **p17**、Wang 在 **p19**、Toolformer 在 **p22–31**、ToolkenGPT 在 **p32–35**。出处表见 [目录.md](../../目录.md)
> 笔记：2026-10-08；**六–八节 2026-10-09 补** —— 那三节写 L4 后段（**p46 规模表 · p48 运行时 schema · p47–57 标准接口**）落到 DeepSeek 这一代是怎么解的，材料来自 [demos/deepseek-toolcall.py](../demos/deepseek-toolcall.py) 与 [demos/harness-loop.py](../demos/harness-loop.py) 两组可执行实验 + 服务端公开文档，**不是课件原文**。四篇合一篇写；不逐段翻译，走「问题 → 方法 → 结论 → 接到本周」。

---

## 一句话

**前两篇回答「为什么得用工具」，后两篇回答「工具怎么学得会」。**

- **Dziri 证明天花板在哪** —— 光靠模型自己，组合深度一上来就必然塌；
- **Wang 给出逃生口是什么** —— 「工具」到底指什么、什么时候值；
- **Toolformer 说「让模型自己学会判断该不该调」** —— 用模型自己的似然当打分器，从无标注语料里筛样本；
- **ToolkenGPT 说「别动模型，动词表」** —— 工具当成 token，只学 embedding，工具数才上得去。

L4 的顺序就是论证顺序：**p17–19 先说清楚「为什么不行、拿什么补」，p21–35 再说「怎么落地」。** 而 Toolformer 与 ToolkenGPT **不是迭代关系，是换了条路** —— 一个改模型，一个改词表。

---

## 一、Faith and Fate：为什么模型自己不行

### 问题

ChatGPT / GPT-4 在 3 位数 × 3 位数乘法上只有 **55% / 59%**，而人类学会竖式就会了。「看起来难的很强、看起来简单的很弱」—— 这些失败是偶发，还是有结构？

### 方法（这篇真正的贡献）

把组合任务形式化成**计算图（computation graph）**：节点是部分解，边是算子。用图的 **depth / width / 平均并行度**量化复杂度；scratchpad 就是这张图的**线性化拓扑序**。三个任务：多位数乘法、逻辑网格谜题（Einstein puzzle）、经典 DP。

两条假设：

1. transformer 是把多步组合推理**塌缩成线性化的子图匹配**（linearized subgraph matching），不是学到了可复用规则；
2. 由于误差传播，在高复杂度、模式新颖的任务上存在**固有上限**。

### 实证 —— 三层加码，一层比一层狠

| 设置 | in-distribution | OOD（更深 / 更宽的图） |
|---|---|---|
| zero-shot / few-shot | 随复杂度从近满**塌到 0** | — |
| 穷举 finetune（QA 对，~180 万条乘法） | 近满 | **断崖** |
| **finetune with scratchpad**（直接喂推理步骤） | 近满 | **全崩** |

第三行是关键：**「让模型写思维链」解决不了这个问题** —— 连推理步骤一起喂，OOD 仍然学不会。预训练 + 刷满任务数据 + 教它写步骤，三条路都不通。

### 机制分析（§3.2）

- **information gain 预测「会学到什么表面模式」**：乘积的首/末位只依赖输入的首/末位（模算术保证成立），模型确实学了这些捷径 → 部分正确不等于部分推理。
- **正确预测的测试样例，其所需「子计算」在训练集出现的频率显著高于错误样例** → 「会做」多半是见过同一小块计算。
- **错误四分类**：fully correct / **local error**（父节点对、自己一步算错）/ **propagation error**（自己算对、父节点错）/ **restoration error**（过程错、结果碰对）。**propagation 远多于 local** = 单步会做、组合不会；restoration 高 = 记忆。4×2 位乘法的正确答案里，**82.3% 在计算图里至少有一个错节点**。

### 理论（§4）

两个命题，都是**指数收敛**：

- **Prop 4.1**：n 次独立函数调用，只要单步错误率 ε > 0，错误概率 → 至少 1 − c（且可指数趋 1）。
- **Prop 4.2**：迭代调用 g^n，同样的指数速率，极限 ≥ 1 − c/(c+ε)；低碰撞时 c ≪ ε，极限 ≈ 1。

关键在这句：命题**对任何「高表现估计器」都成立**，不限于 transformer。所以这不是「模型还不够大」，是**组合深度 + 自回归贪心**这件事本身的性质。

### 作者自己写的三条出路

1. 只用它做**少步**组合的任务；
2. 用在**容错评测**的任务上（如只要最高位、不需要跑完整张图）；
3. **augmenting transformers with planning modules or refinement methods**。

**第 3 条就是「为什么要工具」的论文级出处。** 2023 年写的时候还是「建议」，现在就是 agent loop 的标准形态 —— 工具 = 把某一步从「估计」换成「确定性执行」，**等于在计算图里短路掉一条边，直接掐断 ε 的传播**。

---

## 二、What Are Tools Anyway?：定义、分类、以及「值不值」

综述 + 实证。作者：Zora Zhiruo Wang · Zhoujun Cheng · Hao Zhu · Daniel Fried · Graham Neubig（CMU + SJTU）。贡献分六块。

### 1. 统一定义（L4 p19 引的就是这句）

> An LM-used tool is a **function interface** to a **computer program** that runs **externally** to the LM, where the **LM generates the function calls and input arguments** in order to use the tool.

四个要件。前三个基本有共识，**第四个才是分界线**：谁决定调用、谁填实参 —— **是 LM，就还是工具；是代码写死的，只是 pipeline**。定义注释还补了一句：函数用符号计算还是神经网络实现都行，**只要有编程接口**。

之所以要专门定义：先前 Qin et al. 只做「类比人类用工具」的直觉诉求，不定名；Mialon et al. 的定义偏窄（「用规则或特殊 token 调用、输出进 context 的外部模块」），盖不住后来的做法。定义不统一，就没法比较、没法评测、没法判断该不该用。

### 2. 为什么有用 —— 三类功能

| 类 | 做什么 | 例 |
|---|---|---|
| **perception** | 从环境取信息 | `get_time()`、搜索 |
| **action** | 改变环境状态 | `turn_left()`、`make_post()` |
| **computation** | 不碰环境，用程序算 | calculator、translator |

一个工具可属多类：搜索引擎 = perception + computation；SQL 三种都能是（`SELECT` / `INSERT` / `GROUP BY`）。

### 3. §2.3 给「agent」划了条硬线

按 Russell & Norvig 的传感器 / 执行器定义，**只用 computation 工具、不通过 perception / action 与环境交互的模型，arguably 不算 agent**。这是课程里 agent vs workflow 之外的**第二个判据**，Week 4 Design Patterns 会用到。

### 4. §4.2 工具**不**有用的场景 —— 综述里专门开一节反例

**机器翻译 / 摘要 / 情感分析**。理由两条：① 这些任务**没有非 ML 的解法**（不像算术有 calculator、查库有 SQL），拿什么当工具？② **强 LM 自己就能做对**。硬要上工具，那个工具往往只是「另一个专用神经 LM」，**架构没本质差别、反而更小、语言建模能力更弱**，不如让会做规划的那个大模型自己干。

这和 §7 的 multilingual −0.2 是同一件事的两个说法 —— **「工具能帮上忙」的前提是「存在一个比 LM 本身更可靠的非神经解法」。** 这条判据直接可用在 HW1 的工具 schema 上。

### 5. §7 的成本–收益实证（最实用的一节）

把「性能增益」和「token 成本」摆在同一张表上（Table 3，训练 / 推理分开算）：

| 方法 | 任务 | Δ 性能 | 备注 |
|---|---|---|---|
| ToolFormer | math | **+30.4** | 极便宜（0.17MB） |
| ToolFormer | multilingual | **−0.2** | 同量算力，**倒退** |
| API-Bank / ToolAlpaca | API | +24.4 / +45.2 | 增益虚高，见下 |
| **TroVE** | math / table | +21.0 / +12.0 | 1.2–1.4K tokens，最划算 |
| CREATOR / CRAFT | math / table | 0.0–4.5 | 花 **3.8–6 倍**算力 |

三个结论：

- **任务异质性极大。** math 大幅受益（LM 本来就不擅长符号计算），语言任务（MT）交给另一个更小的 LM **不一定有收益**。
- **训练成本 vs 推理成本要分开算**，只看推理时效率排名会**翻转**（ToolFormer 反而比 API-Bank / ToolAlpaca 贵）。
- **API 类 benchmark 的增益虚高**：无工具的 baseline 缺了必要组件，是人为构造的对比。→ 写 baseline 时的反面教材。

### 6. §6.3 评测缺什么（可以直接抄进提案的 Evaluation 栏）

- **工具集成的效率** —— 收益必须和计算开销一起报，否则不同方法没法公平比；
- **工具本身的质量** —— 延迟 / 内存 / 成功率，不只是任务准确率；
- **不稳定工具** —— 含神经模型或随机成分的工具输出不可预测，要单独处理；
- **不可复现的测试** —— weather 今天晴明天阴，静态参考答案做不了；建议 **parallel testing**（并行跑模型生成程序和参考程序，比最终输出）；
- **安全** —— 互相认证、数据完整性。

---

## 三、怎么学会调用（一）：Toolformer（L4 p22–31）

### 问题

模型该不该调、调哪个、传什么参数。既有做法两条瘸腿：**靠大量人工标注**（Komeili 2022 / Thoppila 2022），或**只服务单一任务**（Gao 2022 / Parisi 2022）。

两条 desiderata，第二条是全篇的方法论基调：

1. **自监督**学工具使用，不要大量人工标注；
2. 不损失通用性，且**由模型自己决定何时、如何、用哪个工具**。

> *…what humans find useful may be different from what a model finds useful.*

**「人觉得该查什么」和「模型觉得查了有用」不是一回事。** 整篇的过滤判据就是这句的执行。

### 方法：四步 —— 第三步是机关

| 步 | 做什么 |
|---|---|
| **sample** | 给每个 API 写 few-shot prompt；按 `p_i = p_M(<API> \| P(x), x_{1:i−1})` 在 `p_i > τ_s` 处候选，每处再采 m 条调用 |
| **execute** | 真跑一遍，把 `结果` 填回文本 |
| **filter** | ★ 只留 **`L⁻_i − L⁺_i ≥ τ_f`** 的调用 —— 即「调了它、后面的 token 更好预测」 |
| **finetune** | 用筛出来的样本微调；数据集 **除插入的调用外与原文逐字相同**，所以不引入新内容 |

注意 filter 的比较对象是「**不用工具**」和「**用工具但没结果**」两者 —— 排除了「光是那个位置出现了 `<API>` 就降低了损失」的假阳性。

### 结果：「6.7B 打赢 175B」只在部分任务上成立

| 任务 | GPT-J 6.7B | Toolformer | GPT-3 175B |
|---|---|---|---|
| **LAMA**（SQuAD / Google-RE / T-REx） | 17.8 / 4.9 / 31.9 | **33.8 / 11.5 / 53.5** | 26.8 / 7.0 / 39.8 |
| **数学**（ASDiv / SVAMP / MAWPS） | 7.5 / 5.2 / 9.9 | **40.4 / 29.4 / 44.0** | 14.0 / 10.0 / 19.8 |
| **QA**（WebQS / NQ / TriviaQA） | 18.5 / 12.8 / 43.9 | 26.3 / 17.7 / 48.8 | **29.0 / 22.6 / 65.9** |

**⚠️ 事实与数学上反超 175B，QA 上明确落后。** 原文自己写的是 *"falls short of GPT-3 (175B)"*，两条原因：① 搜索引擎太简陋，很多结果根本不匹配；② **模型不会交互** —— 不能改 query、不能翻多条结果。L4 p31 那张三组柱的图，画的就是这个不均匀的结果，不是碾压。

### 一条不能漏的消融：增益来自工具，不是来自微调

| | LAMA | 数学 | QA |
|---|---|---|---|
| GPT-J（未调） | 17.8 | 7.5 | 18.5 |
| **Toolformer (disabled)**（调过、但不用工具） | 22.1 | 14.8 | 18.9 |
| **Toolformer**（调过、用工具） | **33.8** | **40.4** | **26.3** |

中间那行是关键：**同一个微调过的模型，只是把工具关掉，就掉回 GPT-J 附近。** 没有这行，「6.7B 打赢 175B」说明不了任何事。论文另外验了语言建模困惑度（§4.3）没有退化 —— **「不牺牲通用性」这条 desiderata 是验过的，不是声称的。**

### 四条 Limitations —— 后半讲全是为了填这些坑

| 限制 | 出处 | 谁来填 |
|---|---|---|
| **不能链式调用**（各 API 的调用独立生成，训练集里没有链式样本） | §7 | **ReAct** 的循环 |
| **不能交互**（改 query、翻多页结果） | §7 + §4.2.3 | ReAct |
| **对输入措辞敏感**（换个说法就不调了） | §7 | —— |
| **样本效率极低**（**百万文档 → 只有几千条**有效调用） | §7 | —— |

**Toolformer 是起点，不是终点。** 把它读成「工具调用问题已解决」是最容易犯的错。

---

## 四、怎么学会调用（二）：ToolkenGPT（L4 p32–35）

### 问题

两条既有路线各有死穴：**微调**贵、且把工具集锁死；**in-context** 灵活，但**上下文长度装不下大量工具**。

### 真正的核心贡献是 Table 1 —— 一张范式定位表

这篇的立论方式不是「我提了个新机制」，是「**我把两个范式的优点合起来、缺点都躲掉**」：

| 范式 | Frozen LMs | Massive Tools | Plug-&-Play | Extensive Data |
|---|:---:|:---:|:---:|:---:|
| Fine-tuning（Toolformer 那类） | ✗ | ✗ | ✗ | ✓ |
| In-context learning（ReAct / LangChain 那类） | ✓ | ✗ | ✓ | ✗ |
| **ToolkenGPT** | **✓** | **✓** | **✓** | **✓** |

**四项全 ✓ 是唯一的。** 机制只是实现这句定位的手段。

### 机制：toolken + 双模式切换

- 每个工具 = 词表里新增的一个 token（**toolken**），只给它学一个 embedding；
- 生成中命中 toolken → **暂停，切到 tool mode**，塞该工具自己的 demo，生成实参 → 执行 → **返回值填回文本，切回 reasoning mode**（p33–34 两页画的就是这个往返）；
- 训练只优化 **`W_τ` 这一个矩阵**，主干全程冻结、梯度**不穿过主干** → 显存≈推理。损失用 `[N/A]` 把返回值位置屏蔽掉：

```
ℒ(W_τ) = Σ_(s,s′)∈D Σ_i −log P(t′_i | t_<i) · 𝟙[t′_i ≠ N/A]
```

- 训练数据两条来源：数据集自带的可执行工具调用（如 KB 事实、算式轨迹），或**用 LLM 合成**（self-instruct 式，「把 LLM 的知识蒸馏进 toolken embedding」）。

### 量级与成本 —— 这才是说服力所在

| 域 | 工具规模 | 结果 |
|---|---|---|
| **数值推理** FuncQA（13 工具） | 13 | one-hop **0.73** vs ReAct 0.57 · 0-shot ChatGPT 0.55；multi-hop **0.15** vs 0.06 / 0.09 |
| **数值推理** GSM8K-XL（4 工具） | 4 | 0.33 ≈ ReAct 0.32，> CoT 0.18 |
| **KBQA** KAMEL | **234 个** Wikidata relation | 各子集全面领先；Prompting 全程只有 ~20% |
| **具身规划** VirtualHome | 58 个 toolken | 消融见下 |

两个只有这篇才拿得出来的发现：

- **in-context learning 在工具数 > 30 时断崖式下跌** —— 这就是 Table 1 里「Massive Tools ✗」的实证，也是全篇最硬的一条观察；
- **成本对比（LLaMA-7B，FuncQA）**：LoRA 微调 0.62 / 0.07，用 **8×A100(80G)、40 分钟**；ToolkenGPT 0.55 / 0.06，用 **1×RTX3090(24G)、2 分钟**。性能略低，**硬件和时间都是 1/20**。

### 消融：增益主要来自「何时/调哪个」

| | one-hop |
|---|---|
| ReAct | 0.57 |
| ReAct **+ tool mode**（只把实参补全换成带 demo 的子过程） | 0.60 |
| **ToolkenGPT** | **0.73** |

加了 tool mode 只涨 0.03，**剩下的 0.13 全来自 toolken embedding 对「何时调、调哪个」的判断**。这条正好接上 Toolformer 那条「样本效率低」的 Limitations —— 大量的工具演示数据，终于有地方用了。

---

## 五、四篇合起来：Agent 为什么需要工具，以及工具怎么学得会

### (1) 为什么需要工具

L4 p18 那张三列对照表，其实就是把两篇合起来的**三个视角**，不是一层需求：

| L4 p18 的列 | 是哪一层上限 | 出处 |
|---|---|---|
| **What LLMs can't compute**（算术、多步逻辑、精确可验证） | **能力上限**：单步会、组合不会，误差**指数**放大 | Dziri |
| **What LLMs never saw in training**（长尾事实、截止后事件、私有数据） | **知识上限**：参数里的世界 = 训练时的世界 | Wang §2.1 perception |
| **What LLMs can't reach**（API / 数据库、物理世界、实时状态） | **接口上限**：输出是 token，世界要的是函数调用 | Wang §2.2 action |

- **第一层最硬**：不是模型不够聪明，是深度一上来误差必然指数累积 —— 所以解法不是换更大的模型，是**把某些步交出去**。
- **第三层才是 function calling / MCP 要解决的**：不是让模型更聪明，是**给它一个能伸手的接口**。
- **Wang 那篇补的是另一半**：三层需求都在，但**工具不是免费的**，该不该上、上哪类、值不值要按 token 算，而且任务间差异极大（math +30 vs multilingual −0.2）。**「需要工具」≠「什么都套工具」。**

顺着 L4 的后半段往下，这五篇正好接成一串：**Dziri 给「为什么」→ Wang 给「是什么 + 值不值」→ [Toolformer](../papers/01-foundations-llms/2302.04761-toolformer.pdf)（怎么学会调用）→ [Gorilla](../papers/03-building-agents/2305.15334-gorilla.pdf)（工具多了怎么办）→ 三代标准接口（REST → function calling → MCP）→ [BFCL / ToolBench / τ-bench](../papers/03-building-agents/2406.12045-tau-bench.pdf)（怎么量）。**

### (2) 工具怎么学得会：Toolformer 和 ToolkenGPT 是同一问题的两代答案

| | Toolformer | ToolkenGPT |
|---|---|---|
| **改哪** | **改模型** —— 微调主干 | **改词表** —— 只学 toolken embedding，主干冻结 |
| **工具数** | **5 个**，写死 | **234 个**起，可随时插 |
| **代价** | 一次微调锁死工具集 | 每个新工具补一个 embedding（2 分钟 / 1×3090） |
| **留下的坑** | 不能链式、不能交互、样本效率低 | 仍需「何时调 / 调哪个」的监督信号 |

**关键：这两篇不是迭代关系，是换了条路。**

- Toolformer 的立场是「**让模型自己学会判断该不该调**」—— 于是必须动权重，于是工具集锁死，于是样本效率低；
- ToolkenGPT 的立场是「**别动模型，动词表**」—— 于是规模能上去，但「何时调」这件事仍然只能靠监督数据学。

**而「不能链式 + 不能交互」这个两篇共有的坑，Gorilla 不接，得等 Week 4 的 ReAct。** 所以 L4 把这两篇放在「学会调用」一段，讲的是**单次调用的规模化**，不是 agent loop。

---

## 六、再往下走一层：工具规模与「运行时 schema」（L4 p46–48）

前四节（p17–35）讲的是**怎么学会调用**。L4 从 **p46** 开始换问题：学会了之后，**工具多到几千个怎么办**。

### 6.1 p46 那张表把问题交了出去

L4 p46「Learning to Use Tools: Summary」把四种做法摆在一张表上，两个轴正好是第四节说的那两件事 —— **Learns when**（何时调）与 **Learns what**（调哪个）：

| 方法 | 工具规模 | 改哪 |
|---|---|---|
| Toolformer | **5**，写死 | 微调主干 |
| ToolkenGPT | **234**，可插 | 只学 toolken embedding |
| ToolLLM | **16k** | 微调 + 检索 |
| Gorilla | **1.6k** | 微调 + **检索**（RAT，带文档） |

从 5 到 16k，三个数量级。**这张表的言下之意是：规模是上去了，但每一种都要付训练代价。**

### 6.2 p48 把问题换了个提法

p48 那句话是这一段的枢轴：

> **每加一个新 API 就得再训一次 → 改成运行时给一个 schema，而不是每个 API 微调一遍。**

这一句把「工具规模」从**训练问题**换成了**推理问题**。换完之后账要分两笔算：

1. **prompt 长度** —— schema 每轮都得重发，因为 API 是无状态的；
2. **推理成本** —— 重发意味着每轮都把同一段前缀重算一遍。

**所以前四节回答的是「怎么学得会」，p48 之后回答的是「又长又贵怎么办」。** 六、七、八三节就是接这一句往下。

### 6.3 先量第一笔：schema 有多贵

用官方 tokenizer 实测（[demos/deepseek-toolcall.py](../demos/deepseek-toolcall.py) 的 token 表），一个中等复杂度的工具 schema 约 **138 token**，且**严格线性**：

| 工具数 | tokens | 占 128K 窗口 |
|---|---|---|
| 1 | 138 | 0.1% |
| 10 | 1,380 | 1.1% |
| 50 | 6,900 | 5.3% |
| 100 | 13,800 | 10.5% |
| 200 | 27,600 | 21.1% |
| **500** | **69,000** | **52.6%** |

⚠️ 这是**一个**实测样本的线性外推。工具描述的详略会显著改斜率 —— **量级可信，具体数字别当常数用。**

> **附带一条没做出来的实验（如实记）**：ToolkenGPT 说「工具数 > 30 时 in-context learning 断崖式下跌」，我用 **151 个工具（12,502 input token）没能复现** —— 原因是我的判别太容易（150 个工具名叫 `query_N_records`，长得一模一样）。**这不能否定原文**，只能说我的实验设计不够格。真要测，得让工具名字和描述彼此高度相似、且语义上真的互斥。

### 6.4 DeepSeek 的答案分两层，它只解了一层

> **服务端做的是「让重发变便宜」，不做「让 prompt 变短」。「变短」是 harness 的活。**

这是全节最要紧的一句。三件服务端机制，**没有一件减少 token**：

| 机制 | 做什么 | 数字 |
|---|---|---|
| **上下文硬盘缓存** | 前缀命中的部分不重算 | 官方首发（2024-08）：命中 **0.1 元/M** vs 未命中 **1 元/M**，约 **−90%**。`usage` 里直接报 `prompt_cache_hit_tokens` / `prompt_cache_miss_tokens`，**自动生效、不用改代码** |
| **MLA**（V2 起） | 压缩 KV cache | 缓存能落到硬盘上的**架构前提** —— 没有它，缓存省下的算力和省下的显存不成比例 |
| **DSA 稀疏注意力**（V3.2） | 核心注意力 **O(L²) → O(L·K)**，每个 query token 选 2048 个 KV | 长 agent chain 之所以算得动 |

V3.2 还有一件事要记：**它是 DeepSeek 第一个把 thinking 原生整合进 tool calling 的模型**（思考 / 非思考两种模式都支持），配套一条 **1800+ 环境 / 85,000+ 指令**的 agent 数据合成管线。

⚠️ **V4 那组价目（`v4-pro` $0.145/M 命中 vs $1.74/M 未命中）来自第三方博客，不是官方公告 —— 别写进任何正式材料。** 官方口径只有 2024-08 那一组。

### 6.5 实测：前缀缓存怎么命中、怎么失效

40 个工具（约 2,565 token），六组改动：

```
实验                                uncached   cache_read   结果
① 首次（冷）                            2565            0   未命中
② 完全相同的请求                         134         2431   命中   ← 94.8%
③ 只在**尾部**追加历史                    143         2432   命中
④ 改变**尾部**的用户问法                  261         2304   命中
⑤ 颠倒工具顺序（内容一个没变）            2565            0   未命中 ← 整段重算
⑥ 只改中间一个工具的描述                  2552            0   未命中 ← 整段重算
```

②里未缓存的只剩 **134 token** —— 就那一句用户提问。规则是硬的：**必须从第 0 个 token 起逐字节相同。** ⑤ 只是把同一批工具换个顺序，内容一个没改，缓存就全废。

### 6.6 ★ 一条真实张力：检索式加载 ↔ 前缀缓存

第四节说「工具多了就检索式加载」（Gorilla / ToolLLM 的路线）。**把缓存这一层加上去，会发现两者是冲突的：**

| | 前缀 | 打底 token |
|---|---|---|
| **全量塞** 500 个 | 稳定 → 命中缓存 | 69,000 |
| **检索后**只带 10 个 | 每次检索结果一变就**变** → 全 miss | ~1,380 |

**解法是分层，不是二选一：**

```
[稳定的大块放最前]   系统提示 · 通用工具 schema · 协议格式说明   ← 永远命中
[动态的小块放最后]   按当前任务检索出来的工具                    ← 每次重算，但它小
```

把「会变的部分」挤到尾部，前缀就守住了 —— **③④ 两行就是这个道理的直接证据。**

### 6.7 harness 层：让 prompt 变短

- **工具检索 / 延迟加载** —— 不预载全量，只给一个「搜工具」的入口，命中才把那个 schema 注进上下文；
- **MCP `tools/list` 运行时发现** —— 协议层就不给全量（L4 p47–57 那条 REST → function calling → MCP 的线，第三代的接口形态）；
- **命名空间分组** —— 先选组（候选从几千降到几十），再选工具。

> 这一层不是纸上的：**本仓这套工具的运行环境里就有一类叫 deferred tools 的东西 —— 平时只留名字，要用时才 load 进上下文。** 那就是检索式加载的工业实现。

### 6.8 三节的位置

- **Toolformer / ToolkenGPT（p22–35）回答「怎么学得会」** —— 训练期问题，规模一到 5→234 就各自撞墙；
- **p46–48 回答「不学了，运行时给」** —— 代价从训练成本转成**每轮 token 成本**；
- **DeepSeek 这一代回答「转过去的成本怎么压」** —— 服务端压重算（缓存），harness 压长度（检索）。

**三个阶段其实是同一件事**，L4 从 p17 排到 p57 就是这个顺序。

---

## 七、JSON 合法性从哪来：约束解码的数学

L2 p149–173「LLMs for Agents」那段提到「结构化 I/O · 工具调用 · **约束解码**」。那一段底下垫的就是这一节 —— 工具调用能吐出一段**合法 JSON**，靠的不是模型自觉。

### 7.1 标准解码

模型每步给出全词表上的 logits，softmax 之后采样：

$$z_t = f_\theta(x_{<t}) \in \mathbb{R}^{|V|}$$

$$p_\theta(v \mid x_{<t}) = \frac{\exp(z_t[v])}{\sum_{u \in V} \exp(z_t[u])}$$

### 7.2 加上掩码

引入一个由**语法状态**决定的**允许集** $A_t \subseteq V$，构造掩码 $M_t \in \{0, -\infty\}^{|V|}$：

$$M_t[v] = \begin{cases} 0 & v \in A_t \\ -\infty & v \notin A_t \end{cases}$$

把掩码**加到 logits 上**，再 softmax。因为 $\exp(-\infty) = 0$，不允许的项从分子分母里直接消失：

$$\tilde{z}_t = z_t + M_t \qquad \tilde{p}_\theta(v \mid x_{<t}) = \frac{\exp(\tilde z_t[v])}{\sum_{u\in V}\exp(\tilde z_t[u])} = \begin{cases} \dfrac{\exp(z_t[v])}{\sum_{u \in A_t} \exp(z_t[u])} & v \in A_t \\[2mm] 0 & v \notin A_t \end{cases}$$

### 7.3 三点

**（1）它是「限制 + 重新归一化」。** 分母从「全词表」换成「允许集」—— 相当于把概率测度**投影到形式语言 $L(G)$ 的支撑集上**。模型在合法候选之间的**相对偏好被完整保留**（减掉的是同一个对数归一化项，比值不变）。

**（2）`−∞` 和「小概率」的区别是本质的。**

$$\exp(-\infty) = 0 \quad\text{（恰好 0）} \qquad\text{vs.}\qquad \exp(-30) \approx 10^{-13} \quad\text{（小，但非 0）}$$

**小概率 = 采样器迟早会采到；恰好 0 = 永远采不到。** 前者是「多半不违反」，后者是「不可能违反」。

**（3）完整流水线的顺序：**

$$z \;\to\; \text{mask}(+M_t) \;\to\; z/T \;\to\; \text{top-}p \;\to\; \text{softmax} \;\to\; \text{sample}$$

掩码必须在 temperature 和 top-p **之前** —— 否则 top-p 会把允许集里的低概率项也砍掉，可能把**允许集截空**。

### 7.4 一个真实的工程难点：掩码在 token 上，语法在字符上

语法 $L(G)$ 通常用**字符级** FSM 定义，但掩码必须作用在 **token** 上。麻烦在于一个 token 可能**跨越语法边界**（比如某个 token 的字面量就是 `": "`）。

标准解法是**预先编译 token 级 FSM**：把字符级自动机与 tokenizer 的词表做**积（product）**，得到「当前状态 × 下一个 token → 下一个状态」的转移表，每步只需查表。

> 这直接解释了为什么 `<｜tool▁calls▁begin｜>` **必须是词表里的单个原子 token**：如果它碎成 9 个 token，FSM 就得在「吐了一半标记」的中间态上做判断，token 级积自动机会大一圈。**词表设计直接影响解码工程的复杂度** —— 这是第六节和第七节真正的接口。

### 7.5 三层保证，别记混

| 层 | 例子 | 掩码管得动吗 |
|---|---|---|
| **语法层** | 是不是合法 JSON、格式对不对 | ✅ **能管死** |
| **结构层** | required 齐不齐、类型、enum | ⚠️ 要 **Strict** 才管 |
| **语义层** | `unit: "综合管理部"` 算不算温度单位 | ❌ **谁都管不了** |

第三行是实测出来的：给一个 required `["city", "date", "unit"]` 的 schema，明说「不要反问我，缺什么就用你最好的猜测填上，立刻调用」，模型**确实把三个都填满了、语法结构全对** —— 但 `unit` 填的是 `"综合管理部"`（一个部门名，不是温度单位）。**约束解码永远救不了这一层。**

---

## 八、`stop_reason`：谁产生、管什么

### 8.1 先纠正一处：产生它的是 parser，不是 harness

三层各司其职：

```
① 模型            产出 token 序列                            ← 事实
② 服务端 parser    读 token 流，判定「生成为什么停了」          ← 事实的判定
③ harness         读 stop_reason 的枚举，决定下一步动作        ← 策略
```

**harness 不产生它，因为 harness 拿不到原料** —— 它收到的已经是解析好的块，看不到 token 流。它只能**消费**。

### 8.2 它的四个作用

**（1）循环的控制流信号。** 就是 [demos/harness-loop.py](../demos/harness-loop.py) 里那个 `while` 的**唯一**分支条件：

```python
if resp["stop_reason"] != "tool_use":
    break
```

**（2）本轮输出的类型判别式（discriminant）** —— 回答「这一轮产出的是什么种类的东西」：

| stop_reason | 含义 | harness 的动作 |
|---|---|---|
| `tool_use` | 在请求工具 | 执行 → 回灌 → **继续循环** |
| `end_turn` | 自然说完了 | **收口**，返回用户 |
| `max_tokens` | 撞到上限被截断 | 续写 / 报错 |
| `stop_sequence` | 撞到停止词 | 按停止词语义处理 |
| `refusal` | 拒答 | 走拒答策略 |

**（3）控制面与内容面分离。** 最重要的一条 —— **harness 不需要理解模型说了什么，只读那个枚举就能正确路由。** 模型的自然语言可以任意发挥，控制流永远稳定。

**（4）模型无关的归一化层。** DeepSeek V3.1 用的是特殊 token，V4 换成了 DSML 标记 —— **底下的 token 方案换了一代，`stop_reason` 的语义一个字没变。** Anthropic 格式与 OpenAI 格式能互相转换，也是同一个道理：内部表示 → 各家的 `stop_reason` / `finish_reason` 只是同一件事的两种拼写。

### 8.3 为什么必须由 parser 产生

**（a）模型的输出空间里没有这个字段。** 模型只产 token，`stop_reason` 不在 token 流里 —— 它是从 token 流**推断**出来的。

**（b）它必须可信。** 如果让模型自己声明「我调完了」，那是**自然语言** —— 可以撒谎、可以含糊、可以被 prompt 注入操纵。而 parser 的判定是**结构性的**：看到一段完整的 `<｜tool▁calls▁begin｜>…<｜tool▁calls▁end｜>`，且后面没有别的有效内容 → 必然是 `tool_use`。**这是可判定的事实，不是一句声明。**

**（c）能判定的东西不要问模型。** 和 [demos/harness-loop.py](../demos/harness-loop.py) 那七条原理是同一条 —— 确定性的事交给代码。八节的这条，本质上是那七条的第零条。

### 8.4 为什么 harness 不能产生

harness 收到的已经是**解析后的块**，手里没有 token 流 —— **没有判定的原料，只有一个消费的位置**。所以 harness 的职责边界很清楚：**执行、回灌、决定下一步；不解释、不判定、不猜。**

---

## 九、接口的三代，与工具怎么测（L4 p48–65）

### 9.1 三代接口的差别是「谁面向谁」（p49）

课件把三代排成一条轴，轴的名字就是「这个接口为**谁**设计」：

| | REST API | Function Calling | MCP |
|---|---|---|---|
| 面向 | **人类**面向 | **模型**面向 | **生态**面向 |
| 契约形态 | endpoints + docs | 每个工具一个 JSON schema | 一个协议，任何 client |
| 认证 | 每个服务各一套 | —— | server 暴露 tools / resources / prompts |
| 课件写的局限 | *no machine-readable contract* —— 模型必须知道 URL、参数名和响应结构 | *a tool written for one API has to be rewritten for the next* | —— |
| 例子 | `GET /v1/weather?city=SF` | `{"name":"get_weather","arguments":{"city":"SF"}}` | `tools/list` → `tools/call` |

**三代不是替代关系，是「契约往机器可读的方向挪」的三步。** 每一步消掉的都是同一件事：**上一代得靠人（或模型）现场读文档补上的那部分信息。**

> 设计项：**你的工具在哪一代。** 同一个能力写成 REST 包装、写成 function-calling schema、还是起一个 MCP server，跨项目的可复用性差一个量级。

### 9.2 一条现成路径：从 OpenAPI 直接生成工具（p56）

课件给的 LMS 例子，`FastMCP.from_openapi()` 把一份 OpenAPI 规范直接变成三个工具：

```python
api  = httpx.AsyncClient(base_url="https://lms.stanford.edu/api/v1")
spec = (await api.get("/openapi.json")).json()
mcp  = FastMCP.from_openapi(openapi_spec=spec, client=api, name="Course MCP")
# → list_assignments, get_submissions, post_grade
```

**这就是 6.2 那句「运行时给一个 schema」的工程实现** —— 已经有机器可读契约的后端，不用手写工具定义。**p56 是「三代」这条轴的落点**：REST 那代缺的机器可读契约，OpenAPI 补上了，于是能自动桥到第三代。

### 9.3 inbound / outbound auth：两个信任边界，别混成一件（p57）

课件把一次工具调用拆成**两段认证、两个 token**：

```
   Agent ──[inbound · AGENT_TOKEN]──▶ Course MCP server ──[outbound · LMS_TOKEN]──▶ LMS REST API
          谁可以调用这个 server                          server 用什么身份访问后端
```

```python
# outbound：server → LMS
api = httpx.AsyncClient(base_url="...", headers={"Authorization": f"Bearer {os.environ['LMS_TOKEN']}"})
# inbound：agent → server
who_may_call = StaticTokenVerifier(tokens={os.environ["AGENT_TOKEN"]: {"client_id": "ta-agent"}})
```

**这是写工具服务器最容易搞错的一处：把 agent 的凭证直接透传给后端。** 一旦透传，**agent 有什么权限，后端就给什么权限** —— 10.6 那整套权限模型瞬间失效。

> 设计项：**入站凭证（谁在调我）和出站凭证（我用什么身份访问后端）必须是两套**，且**出站凭证的权限应当 ≤ 入站调用者应有的权限**。

### 9.4 工具的三层测试，验的东西不一样（p60）

BFCL 的评测设计分三层：

| 层 | 课件原文 | 验什么 | **验不到什么** |
|---|---|---|---|
| **AST 离线** | *AST based offline evaluation* | 调用结构对不对 | **副作用** |
| **真实执行** | *Execution of the function for real-world evaluation* | 真的跑得通吗 | 多步 / 多轮的对不对 |
| **State-based** | *State based evaluation for multi-step and multi-turn* | **状态变化** | —— |

数据集里还单列了一维：***Tests relevance and irrelevance*（none of the function choices provided are relevant to the user query）** —— 就是 10.1 那件事。

> 设计项：**[demos/harness-loop.py](../demos/harness-loop.py) 那 3 个验收样例只到第一层。** 多步工具的验收必须看**状态**，不是看调用长得对不对。

### 9.5 可靠性是另一个指标：pass@k vs pass^k（p65）

| 指标 | 定义 | 回答的问题 |
|---|---|---|
| `pass@k` | P(k 次里**至少一次**成功) | 这个能力**有没有** |
| **`pass^k`** | **P(k 次全部成功)** | 这个能力**稳不稳** |

τ-bench 把 `pass^k` 单列，因为它考的是**工具–智能体–用户**三方交互（p64）。同一个系统在两个指标下可以是「很强」和「不能用」两种结论。

> 设计项：**可靠性是设计目标，不是评测副产品。** 要它稳，就得有幂等、可控温度、可回放 traces。

---

## 十、失败模式表：八格 = 八项必须设计的（L4 p70）

**这是全讲最实用的一页，也是本笔记之前完全漏掉的一页。** 它不告诉你「工具怎么调」，它告诉你**工具会怎么坏** —— 而每一种坏法就是一个必须做的设计决定。

| | Single call | Multi-step chain | Conversation |
|---|---|---|---|
| ① | **Selection**：选错工具，**或本不该调却调了** | **Sequencing**：跳过前置调用、顺序错 | **Policy**：规则禁止的动作用了 |
| ② | **Arguments**：编字段、类型或单位错 | **Recovery**：**重试同一个失败的调用**，而不是退让 | **Interaction**：该问用户却猜 |
| ③ | **Hallucinated tool**：调一个不存在的 API | | **Non-determinism**：一次过、重跑就挂（`pass^k`） |

七条 harness 原理只兜住了这张表的**三格**（①③的「未知工具→结果」、②的「异常→结果」，加 id 配对）。**剩下的是空白**，逐格说：

### 10.1 Selection —— 必须给「都不合适」留出口

BFCL 有一格专叫 **Relevance Detection**（p61）：给 `add` 和 `mult`，问「2\*3 等于几」——**正确答案不是硬选一个，是报错**：

```
Error: request is multiplication; only add is available.
```

[demos/harness-loop.py](../demos/harness-loop.py) 里模型**只能在给定工具里选**，没有「都不合适」这个动作。

> 设计项：负例描述（「什么时候**不要**用我」）· 工具间的**重叠度** · 一条显式的「无需工具」路径。

### 10.2 Arguments —— enum 是把语义问题降级成结构问题

第七节的结论是「语义层谁都管不了」。**唯一的解药就在 p54 那个 MCP 例子里**：

```json
"units": { "enum": ["metric", "imperial"] }
```

**能 enum 就 enum。** 这一手把「单位填了部门名」那种失败，从**管不了的语义层**拉到**管得死的结构层**。

> 设计项：能枚举就枚举 · 单位写进字段名（`temp_c` 而非 `temp`）· **required 尽量少**（少一个必填就少一次编造机会）。

### 10.3 Hallucinated tool —— 名字要自解释

Gorilla 的 **AST Sub-Tree Matching**（**p44**）就是量这个的，同时也是 9.4 第一层的具体做法。

> 设计项：工具名自带语义（`weather_current` 而非 `wc`）· 注册表是唯一真相源（原理 1）· 别让同一能力的两个版本同时出现在一个上下文里。

### 10.4 Sequencing —— 依赖关系怎么表达（本笔记完全空白）

**模型怎么知道 B 依赖 A 的结果？** 这是从头到尾没碰过的一格。

> 设计项：前置条件写进 description · 让返回值带「下一步」提示 · **或者把有依赖的几步合成一个工具**。
>
> **最后这条是「工具粒度」的真正判据** —— 粒度不按代码模块划，按**「哪些步必须原子地一起做」**划。

### 10.5 Recovery —— 错误要分类，回灌文案就是重试策略

课表点名了「重试」，**L4 没有，L5 pdf 107–111 有**（`Retries` / `Retrying Flaky Activities`，durable workflow 那套退避）。

[demos/harness-loop.py](../demos/harness-loop.py) 的刹车 2（`REPEAT_LIMIT`）**只做到「检测」，没做到「恢复」** —— 发现重复就停，不告诉模型为什么不该重试。

> 设计项：**把错误分成四类，四类给四种回灌文案**：

| 类别 | 怎么处理 |
|---|---|
| 暂时性（超时、限流） | 「稍后重试」→ **harness 自己退避重试，别回灌** |
| 参数错 | 「`date` 要 ISO 8601，你给的是『明天』」→ **引导改参数** |
| 权限 / 规则拒绝 | 「这条路不通」→ **引导换路** |
| 终局失败 | 明确说「别再试了」 |

> **把 `Error 500` 原文回灌，就是在鼓励模型重试。回灌文案本身就是策略。**

### 10.6 Policy —— 权限模型是默认项，不是可选项

L5 pdf 84 拿 **Pi Agent** 当特征列举：

> *No permission system — it runs with whatever permissions you launched with.*

**课件把「没有权限系统」当成一个要被点名的特征** —— 反过来读就是：这是默认该有的。`ask_human()` 是第 0 层（safe / write 两级）。

> 设计项：读 / 写 / **不可逆**三级 · 审批粒度（每次 / 每类 / 会话）· 不可逆操作**必须**过闸门。

### 10.7 Interaction —— 得给模型一个「问用户」的工具

`ask_human` 在 **harness 侧**、挂在工具调用路径上。但「该不该问」是**模型**的判断 —— **模型没有通道去问，所以只能猜。**

> 设计项：**把「问用户」做成工具集里的一个工具。** 这是工具设计的一部分，不是 UI 的事。

### 10.8 Non-determinism —— 回到 9.5

这一格没有独立设计项，它是 9.5 `pass^k` 在失败模式表里的写法。**幂等 + 可控温度 + 可回放 traces**，三件都是它。

### 10.9 幂等性 —— 权限和重试的公共地基

两份课件都没出现这个词（L4 / L5 各 0 次），但它是 10.5 和 10.6 的交汇点：

> **一个非幂等的写操作，重试就等于重复副作用。** 所以「能不能重试」不是策略问题，是**工具接口的属性** —— 要在 schema 层就标出来。

### 10.10 课表点名、但两份课件里没有的四项

课表（[`CS329Z-Engineering-AI-Agents.md`](../../CS329Z-Engineering-AI-Agents.md) 课表里 W3 Mon Oct 5 那一行）写的 W3 周一是「REPL、function-calling API、MCP、**好工具的设计**、**代码执行沙箱**、**错误处理与重试**」。两讲全文检索结果（L4 = 68 页 PDF / label 到 71；L5 = 132 页 PDF，**L5 的 slide 页码是图不是文字，抽不出 label，所以 L5 一律写 PDF 页**）：

| 课表提的 | L4（68 页 PDF，label 到 71） | L5（132 页 PDF） |
|---|---|---|
| REPL | **0 次** | 1 次（PDF 85，讲 OpenClaw 时顺带） |
| **代码沙箱** | **0 次** | **0 次** |
| **好工具的设计** | 无独立章节 —— 被压成了 p70 那张表 | **0 次** |
| 重试 | 只在失败模式表（label 70）里各出现一次 | PDF 107–111（durable workflow 备份页，页脚自标 *"This is a backup slide in case we cannot do the live demo"*） |

**结论：「好工具的设计」被压成了 p70 那八格；「代码沙箱」两份课件里根本没有。** 沙箱得自己找材料补 —— 而且它同时是 HW1 的「终端」和 W8 安全那讲的前置。

### 10.11 [demos/harness-loop.py](../demos/harness-loop.py) 的缺口

| 课件点名的设计项 | 现状 |
|---|---|
| Selection 的「都不相关」出口（10.1） | ✗ 只能在给定工具里选 |
| 参数 enum / 类型 / 单位（10.2） | ✗ 只查 required，不查类型和枚举 |
| Sequencing 的依赖表达（10.4） | ✗ 无 |
| Recovery 的错误分类（10.5） | △ 只有 `REPEAT_LIMIT` 刹车 —— **检测到了，不分类、不引导** |
| 幂等性（10.9） | ✗ `delete_file` 标了 `write`，重试安全性没处理 |
| 权限分级（10.6） | △ 只有 safe / write 两级 |
| 「问用户」的模型侧通道（10.7） | △ `ask_human` 在 harness 侧，模型侧没有 |
| 未知工具 → 结果 | ✓ 原理 2 |
| 结果截断 | ✓ 原理 3 |
| id 配对 | ✓ 原理 7 |

**性价比最高的三个补法**（每个十几行，各自对应 p70 的一到两格）：

1. **参数类型 + enum 校验** —— 在 `execute()` 里，现在只有 required 检查；
2. **错误分类回灌** —— 把 `except` 那一处从「原文回灌」改成「分类后回灌」；
3. **「无需工具」的出口** —— 给 registry 加一条显式的 no-tool 路径，看模型会不会用。

---

## 十一、接到本周

### HW1（Building an Agentic Harness · due Fri Oct 30）

**前两篇给「工具 schema 该怎么划」的判据：**

- 某一步若是**确定性、可验证、一次算清**（算术、日期、JSON 校验、数据库查询）→ 别让模型估，交出去；
- 若只是**语言任务**（改写、翻译、摘要）→ 交给工具**未必**有收益（Wang 的 multilingual −0.2）。

比凭感觉加工具靠谱。和 HW1 的「不用框架、只用 chat completion」也不冲突 —— 划的是**哪一步外包**，不是引入什么抽象。

**后两篇给两条更具体的：**

- **验收样例必须带「关掉工具」的对照。** 这是 Toolformer 那行 `Toolformer (disabled)` 的直接教训 —— 只证明「开了工具能跑通」不够，得证明**增益来自工具本身**，而不是来自别的什么；HW1 README 里那 3 个验收样例应该按这个写。
- **「何时调、调哪个」是 harness 的核心难点，不是附属。** ToolkenGPT 的消融（0.57 → 0.60 → **0.73**）说明：实参补全只是小头，大头在选工具。HW1 的 harness 里，**工具选择的 prompt / 状态机设计**值得单独写一段说明。

**六节给一条工程约束：**

- **工具列表的顺序要固定。** 6.5 的 ⑤ 那行（同一批 40 个工具换个顺序 → `cache_read` 从 2431 掉到 **0**）说明：**动态重排工具 = 每轮全量重算**。HW1 若要报成本，schema 的**排列顺序**和**内容**一样是行为参数，不能随手 `sort`。这条也是「检索式加载 ↔ 前缀缓存」那条张力的落地写法：稳定的在前、动态的在后。

**十节给一张验收清单：**

- **HW1 的工具部分照 p70 那八格逐条过一遍**（10.1–10.9）。这八格不是新增负担 —— 它们是**「工具设计完了没有」的检查表**，而且 10.3 / 10.5 / 10.6 对应的三件事，`harness-loop.py` 里其实已经有雏形了（未知工具→结果、`REPEAT_LIMIT` 刹车、`ask_human` 闸门），**缺的是每一格的另一半**。
- **沙箱要单独找材料**（10.10）—— HW1 的「终端」那一块课件没给，而它是 W8 安全那讲的前置。这是本笔记目前最大的空白。

### Project Proposal 的 Evaluation 一栏

Wang §6.3 那五条可直接成表：报成本、量工具延迟 / 成功率、不稳定工具怎么兜、时间相关不可复现怎么测、安全。另外 **API-Bank / ToolAlpaca 那个「baseline 缺组件所以增益虚高」**是写 baseline 时的反面教材 —— 和上面那条 `disabled` 对照是同一个道理的两面。

### Week 4

Dziri 那句 *augmenting transformers with planning modules* —— 从 2023 年的建议到今天 agent loop 的常态，中间就是 ReAct 那一跳。而 **Toolformer / ToolkenGPT 两人共有的两个坑（不能链式、不能交互）也正是 ReAct 要填的**，所以下周读 ReAct 时，这两篇是现成的「反面靶子」。

---

## 缺口

- **Wang 的 §6.1 / §6.2 没落进本笔记** —— 这里只记了 §6.3。§6.1（testbed 两类：重用途数据集 + Table 2 的九家聚合 API benchmark，按 Tool Source / Example Curation / Domain / **Executable** 四维建表，**九家里五家不可执行**）和 §6.2（现存指标只有 task completion / tool selection / tool reusability 三类）是「凭什么这么评」的地基，回头补。
- Dziri 的 §D（命题的形式化证明）没看，只读了 §4 的非形式陈述。
- Toolformer 的 §5（decoding 策略 `k=10`、GPT-2 各尺寸的 scaling）只扫了结论，没看细节；Gorilla 那篇（L4 **p41–45**，ToolLLM 在 **p38–39**）**本笔记只在 6.1 的表里占一行** —— p43 的 Retrieval Aware Training、p44 的 AST Sub-Tree Matching、以及「扩到上万 API」那一段都是空的，**`readings/papers/03-building-agents/2305.15334-gorilla.pdf` 已在本仓但没读**。ToolLLM（16k API）连一行都没有。
- **L4 p19–21「What are tools?」那三页没逐页收** —— 只有 Wang 的定义页（p19）进了第二节，`Scenarios of Tool Use`（p20）和 `Basic Tool Use Examples`（p21）是幻灯片无文本层可提，未看。
- **代码沙箱 / REPL 两块完全空白**（10.10）—— L4、L5 两份课件里都没有，本笔记无从记起。沙箱同时是 HW1 的「终端」和 W8 安全那讲的前置，**这是目前最大的缺口**。
- **L5 pdf 107–111（Retries / Retrying Flaky Activities）是备份页，正文在图片里** —— 只提到了标题，没读到具体退避策略。10.5 那张四分类表是**按失败模式表推的，不是从 L5 抄的**。
- **九节三代接口只按课件那两张表记** —— **MCP 规范原文没读**（课表把它列为 W3 主阅读）。`tools/list` 的 `ttlMs`（p54 里那个 `300000`）之类的字段语义、以及 `resources` / `prompts` 两条线，本笔记都没展开。
- **六节的 138 token/工具** 是**一个**实测样本的线性外推，工具描述详略一变斜率就变；**V4 价目来自第三方博客，未核**（官方只有 2024-08 那组）。
- **没复现 ToolkenGPT 的「>30 工具断崖」** —— 151 个工具（12,502 token）仍选对。是实验设计不够格（判别太容易），**不是反证**。要重做得让工具名/描述互相高度相似。
- **七节的约束解码只有公式** —— 没有真机验证过掩码实现（`outlines` / `xgrammar` / `llguidance` 一个都没试）。token 级 FSM 的「积」是照标准做法写的，没查证 DeepSeek 服务端实际用哪套。
- **八节的 `stop_reason` 枚举取自 Anthropic Messages API 文档** —— DeepSeek 侧实际报的枚举值没有逐一核过；`pause_turn` 一类长任务用的值这次没涉及。
- 四篇都按**扫读级**处理（L4 引用的定位），不排精读时间；本笔记是扫读收口，不是精读。
