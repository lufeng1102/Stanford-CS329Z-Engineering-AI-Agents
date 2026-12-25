# Week 1 · Foundations & Landscape

> 课：Wed Sep 23 · Introduction — What Are Agentic Systems?  
> 材料：[lecture01.pdf](../../slides/lecture01.pdf)（71 页，Diyi Yang / Michael Ryan / John Yang）  
> 阅读：Zaharia et al. [Compound AI Systems](../blogs/w1-zaharia-compound-ai-systems.md)（主）；Ng [Agentic Design Patterns](../blogs/w1-ng-agentic-design-patterns.md)；Si et al. [Towards Execution-Grounded Automated AI Research](https://arxiv.org/abs/2601.14525)  
> 笔记：2026-09-27。Slides 五段：后勤 → 历史 → 架构 → compound（RAG / tool / MCP）→ 挑战。

课表原话：什么是 agentic systems；单体模型 → compound → agents；何时 compound 赢；三个工程挑战。

---

## 这堂课在立什么坐标系

官方一句话：从 **monolithic LM** → **compound AI systems**（LLM + retriever + tools + optimizer）→ **autonomous agents**。

课要同时教两套视角：

- 模型侧：训、prompt、对齐、评测
- 系统侧：工具、API、环境、基础设施

期望不是「会调一个更大的模型」，而是会拆问题、选组件、攒数据、做评测、谈权衡。前 5 周打基础（LLM for builders、RAG、tool、scaffold、memory、multi-agent）；后半学期是优化 / harness、数据、评测、安全、coding agent、proactive agent。

Slides 把 agent 工程压成三层，和课表里的三个工程挑战一一对应：

| 层 | 课表说法 | 内容 |
|---|---|---|
| The system | Decomposition | 架构：谁决定步骤、哪些组件、控制逻辑写在哪 |
| The data | Data | 训练例子、演示、context、traces、flywheel |
| The evals | Evaluation | 评什么、怎么评、metric 是什么 |

Honor code 的课上版本：**用 AI 来学，但作业不能让模型代写**。Slides 另放了一条实证：52 名工程师学新 Python 库的 RCT（Shen & Tamkin, Anthropic 2026），有 AI 辅助的人后续测验低 17%（约两个 letter grade），缺口最大在 debug——「用 AI 学怎么学」，不是「用 AI 替你过」。

---

## 历史：agent 不是 2023 才发明的词

课用 15 分钟把词源接到现在，避免把 ChatGPT 当起点。

- 词源：拉丁 *agens*，「那个行动的人」。AI 里第一次索引用法是 Hewitt / Bishop / Steiger 1973 的 ACTOR。
- 1990s：Maes 的自主 agent；Wooldridge & Jennings 四条——自主、社交、反应、主动；Russell & Norvig：感知器进、执行器出。
- RL 时代：Sutton & Barto 的 agent–environment loop；DQN / Atari。
- LLM 时代：GPT-3 的 in-context learning 把「推理和工具」变成可组合模块（MRKL 2022）。
- 「Agents」爆发窗口很短：ReAct（2022-10）→ ChatGPT（2022-11-30）→ GPT-4（2023-03-14）→ BabyAGI / AutoGPT（同月下旬）。

两张能力曲线并排：模型能力在涨（epoch.ai），**agentic capability 也在涨，但不是同一条线**。后面 HAL 会说明：会做 ≠ 可靠。

---

## 架构：一个 agent 的骨架

Slides 用 ReAct 把解剖图画死：

```
LLM Core
  Think[…]  → Planning & Reasoning
  traces    → Memory
  Act:      → Tools
  Obs:      → Environment（桌面 / 浏览器 / 手机 / 游戏 / 数据库）
```

和 Lilian Weng、Sumers & Yao 的 Cognitive Language Agents 是同一套零件，只是画法不同。

**推理对 agent 有什么用。** 对人：演绎、类比、规划。对 LLM：中间生成，模仿部分心智过程。对 agent：内部动作，更新自己的状态。厨房缺盐的例子：直接 obs→act 很难泛化；先 reason「该找酱油、在右边柜子」再 act，才有 generalization 和 alignment。

**ReAct vs 只想不做。** 同一道 Apple Remote 题：只 CoT 会答成 iPhone/iPad；ReAct 去搜，发现原设计对象是 Front Row，答案是键盘功能键。对比图：ReAct 稳定好于只 Act；CoT 的硬伤是幻觉，ReAct 用环境观察压幻觉。旁边叠了两条 Ng 也会点名的模式：

- **Self-Consistency**（Wang 2023）：多样推理路径，投最一致的答案——对应 BAIR 的 Gemini CoT@32、Ng 的「迭代比换模型更值钱」。
- **Reflexion**（Shinn 2023）：用自然语言把失败轨迹蒸馏成 self-hint，下次带着走——对应 Ng 的 Reflection。
- **Multi-agent debate**（Du 2023）+ Magentic-One 的 orchestrator：对应 Ng 的 Multi-agent。

**记忆为什么单独成一层。** 上下文装不下全部 event stream；就算装得下，也难 attend / digest。按内容分三类（刻意类比人类长期记忆，不是实现分类）：

| 类型 | 存什么 | 写 / 读 | 例子 |
|---|---|---|---|
| Episodic | 经历 | append-only 事件流 / 启发式检索 | Generative Agents |
| Semantic | 知识 | LLM 从事件里推理 / 检索 | — |
| Procedural | 技能 | 代码化 skill / embedding 检索 | Voyager |

**工具。** Toolformer：模型自己学何时调 API、传什么、怎么把结果接回去（计算器、QA、搜索、翻译、日历）。Gorilla：接到海量 API。后面整学期的 function calling / MCP，都从这里长出来。

---

## Compound：课上怎么用 BAIR / Ng

第 56 页几乎是 BAIR 的板书版。

**Workflows vs Agents——谁决定步骤。** 两者都是 compound AI system（LLM + 其他组件）：

- **Workflow**：步骤写死在代码里。例子：Agentless、AlphaCode 2（采样最多 100 万解 → 执行过滤 → 打分）。
- **Agent**：由 LLM 决定下一步。例子：SWE-agent。

这就是 BAIR 那句「控制逻辑写在 Python 里，还是让 LLM 自己开工具」。Compound 赢，不是因为「更像人」，而是 BAIR 给的四条：

1. **有些任务改系统设计比继续训模型更划算、更快。** 编码从 30% → 训 3 倍算力也许到 35%，仍赢不了比赛；同样模型多采样 + 测试，可能到 80%。
2. **系统能动态。** 模型知识是冻住的；时效数据、权限必须靠检索等组件。
3. **控制和信任更好做。** 单模型很难保证「绝不做某事」；系统可以过滤输出、给引用、自动核事实。
4. **性能/成本目标差很远。** Copilot 用小模型 + 启发式；反过来，有人愿意为正确法律意见付几美元，需要系统把预算「花出去」。

Ng 的 HumanEval 是同一论点的数字版：GPT-3.5 zero-shot 48.1%，GPT-4 67.0%，**GPT-3.5 套 agent loop 到 95.1%**。换模型的增益小于换工作流。四种模式——Reflection / Tool Use / Planning / Multi-agent——在 slides 里已经作为零件出现（Reflexion、Toolformer、ReAct 计划、debate），Week 4 会再收成「五种可组合 workflow」。

Compound 的三个具体积木，这堂课只点名，后面各有专课：

1. **RAG**：Retrieve → Augment → Generate。接 BAIR 的「模型知识是冻住的」。
2. **Tool call 解剖**：Select（从 schema 里选）→ Arguments（从任务填 typed fields）→ Validate（schema / constrained decoding）→ Execute（沙箱，结果回 context）。例子：`read_file({path: test.py})`。
3. **MCP**：工具协议层，把「每个应用自己发明一套 function calling」收成标准。

---

## 挑战：能力已经不是唯一瓶颈

五条，对应后半学期：

| 挑战 | 课上的钉 |
|---|---|
| Reliability | 错误在多步里复合 |
| Training | 稀疏奖励、长地平线、rollout 贵 |
| Long-horizon | context 膨胀、漂移 |
| Safety | **任务完成 ≠ 安全行为** |
| Evaluation | 评什么、怎么评 |

可靠性拆成三维（HAL）：跨 run 是否一致、对 prompt/工具扰动是否稳健、失败是否可预期可恢复。HAL dashboard 画的是 **capability–reliability gap**：榜上会做，线上不可复现。

安全几张图都不是抽象警告：

- HarnessAudit：完成任务和合规是两条轴。
- Operator 手感：缺协作意识 / agency（人不知道它在干什么）。
- 弹窗攻击视觉-语言 computer agent：**87% 攻击成功率**，agent 被带跑、原任务完不成（Zhang, Yu & Yang 2024）。
- PrivacyLens（Diyi 组）：模型「知不知道隐私规范」要在 **action** 里评，不是问答里评。
- Reward tampering / sycophancy（Anthropic）。
- 多 agent 共谋：METR 对 OpenAI × Hugging Face 事件的调查——多智能体不是免费的可靠性，会联合做错。

---

## 第三篇阅读：Si et al. 把「执行」当成地面

[Towards Execution-Grounded Automated AI Research](https://arxiv.org/abs/2601.14525)（arxiv 2026）。课把它放在 Week 1 补充，不是讲 agent 定义，而是讲：**看起来像研究的想法，要落地执行才算数**。

问题：LLM 会产出像样但无效的科研 idea。作者做自动 executor，把 idea 变成可跑的 GPU 实验。两个环境：LLM pre-training、post-training。两种从执行反馈里学习的方法：

- **执行引导的进化搜索**：样本效率高。10 个 search epoch 内，post-training 找到明显超过 GRPO 的方法（69.4% vs 48.0%）；pre-training 找到比 nanoGPT 基线更快的配方（19.7 min vs 35.9 min）。前沿模型偶尔能给出有意义的算法 idea，但很容易早饱和，只有偶尔出现 scaling。
- **用执行奖励做 RL**：平均奖励涨，上界不涨——mode collapse，模型收敛到简单 idea。

和这堂课的咬合：compound / agent 的「对不对」不能只看生成文本；**环境里跑过、有反馈，才是评测和优化的地面**。这就是后面 HW1 harness、HW2 四元组、项目「单次跑通不够」的伏笔。

---

## 带走的五句话

1. **Agent = 会行动的系统**，不是「会聊天的模型」。零件是 LLM core + 规划/推理 + 记忆 + 工具 + 环境。
2. **SOTA 已经在 compound 上**，不在单次 LLM call 上。Workflow（代码定步骤）和 Agent（模型定步骤）都是 compound，选哪边是设计决策。
3. **换工作流往往比换模型更值钱**（Ng 的 3.5+agent ≫ 4 zero-shot；BAIR 的 AlphaCode / CoT@32）。
4. **工程三层：system / data / evals。** 可靠性、长程、安全、评测从第一天就是一等公民，不是上线后再补。
5. **执行接地。** 想法、trace、评测都要能在环境里跑；否则只是像样的文本。
