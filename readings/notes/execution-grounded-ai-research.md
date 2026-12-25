# Towards Execution-Grounded Automated AI Research

> 论文：[2601.14525-execution-grounded-ai-research.pdf](../papers/01-foundations-llms/2601.14525-execution-grounded-ai-research.pdf)  
> 作者：Chenglei Si、Zitong Yang、Yejin Choi、Emmanuel Candès、Diyi Yang、Tatsunori Hashimoto  
> 版本：arXiv `2601.14525v1`，2026-01-20  
> 课程位置：CS329Z Week 1 补充；Agent P0 项目方法线。笔记重点是**核心贡献及其逻辑**，不逐段翻译。

## 一句话

**把“看起来合理的研究想法”变成可执行的代码实验，用真实实验指标而不是语言上的合理性来驱动下一轮研究搜索。**

论文关心的不是 LLM 能不能生成研究想法，而是：

```text
LLM 生成 idea
→ 自动实现为代码
→ 在固定环境中运行训练 / 评测
→ 获得真实 metric
→ 用 metric 变异、筛选或训练 ideator
→ 生成下一轮 idea
```

## 一、问题：语言上合理，不等于实验有效

LLM 可以提出听起来新颖、完整、专业的方案，但自然语言无法证明方案真的有效。传统的自动研究系统通常有两种不足：

1. 只让 LLM 写 idea 或实验计划，缺少执行后的真实性检查；
2. 把执行结果当成一次性筛选信号，没有研究如何让 ideator 持续从结果中学习。

因此论文把自动研究拆成两个问题：

| 问题 | 要回答什么 |
|---|---|
| **可执行性** | LLM 生成的开放式研究想法，有多少能被自动实现并运行？ |
| **可学习性** | 执行结果能否让下一轮 idea 更有效，而不是只得到一批随机候选？ |

## 二、贡献一：Automated Idea Executor

作者构建了一个可并行运行 GPU 实验的自动执行器。它的输入是一批自然语言 ideas，输出是每个 idea 在 benchmark 上的实际表现。

### 三个组件

```text
Idea
  ↓
Implementer  → 代码 diff / patch
  ↓
Scheduler    → GPU 资源、队列、运行配置
  ↓
Worker       → 训练、验证、日志和指标
  ↓
Execution result
```

- **Implementer**：把 idea 和 baseline codebase 交给代码生成模型，生成多个 diff。若 patch 失败，把 patch log 返回给模型，最多进行两轮修复。
- **Scheduler**：下载代码包，检查资源需求，安排实验队列和 GPU。
- **Worker**：运行实际训练或推理实验，保存完整 metadata、日志和验证指标。

作者特意把候选代码与评测代码隔离，并冻结关键验证逻辑，防止模型通过修改 evaluator、泄漏未来 token 或改变评测超参数来 reward hack。

### 两个研究环境

| 环境 | 任务 | 指标 |
|---|---|---|
| **nanoGPT 预训练** | 在 FineWeb 上训练 124M Transformer，尽快达到目标 validation loss | 达到 loss 3.28 的训练时间；搜索阶段也使用 reciprocal loss |
| **GRPO 后训练** | 在 MATH 上改进 Qwen2.5-Math-1.5B 的 GRPO 训练 | 固定训练预算下的 validation accuracy |

环境的选择有两个条件：问题足够开放，允许产生算法创新；baseline 和 metric 足够明确，能够自动比较。

## 三、贡献二：证明开放式 idea 可以被大规模执行

作者先不训练 ideator，而是测试 Claude、GPT-5、Kimi、Qwen 等模型直接提出和实现 idea 的能力。

主要发现：

- Claude-4.5-Sonnet 和 Claude-4.5-Opus 在预训练环境中有超过 90% 的执行成功率；
- 不同模型分别充当 ideator 和 executor 时，仍然能得到非零的执行率和有效结果；
- best-of-50 的 idea 已能超过 baseline，例如 GRPO 上 Claude-4.5-Sonnet 达到 60.4%，高于 48.0% baseline；
- 模型生成的不只是学习率、batch size 等超参数，也有相当比例的算法性修改。

这一步验证了执行反馈闭环的必要前提：**当前 LLM 已经能生成足够多可落地的研究候选，但“可落地”仍不等于“有效”。**

## 四、贡献三：Execution-Guided Evolutionary Search

作者提出一种结合 exploitation 和 exploration 的搜索 scaffold。

### 算法逻辑

```text
第 0 轮：随机生成一批 ideas
     ↓
执行并记录 (idea, reward)
     ↓
保留超过 baseline 的正向轨迹
     ↓
Exploitation：围绕好 idea 生成变体、组合优势
Exploration：参考历史但要求提出不同的新 idea
     ↓
逐轮减少 exploration、增加 exploitation
```

每一轮的 idea 分成两部分：

- **Exploitation**：把高于 baseline 的 idea 放进上下文，让模型生成变体；
- **Exploration**：从历史轨迹中抽样作为背景，但要求模型产生新的方向。

这比单纯 best-of-N 多了一种能力：模型不只是从一批候选中挑最好，而是利用执行轨迹改变后续候选分布。

### 主要结果

| 环境 | Baseline | Execution-Guided Search | 结论 |
|---|---:|---:|---|
| GRPO 后训练 | 48.0% accuracy | **69.4%** | 超过 baseline，也略高于人类课程最佳 68.8% |
| nanoGPT 预训练 | 35.9 min 达到目标 loss | **19.7 min** | 明显快于 baseline，但仍远慢于人类 speedrun 最佳约 2.1 min |

在相同采样预算下，进化搜索从第二轮开始明显超过 best-of-N，说明它确实使用了历史执行结果，而不是只靠更多随机采样。

## 五、贡献四：揭示“执行奖励 RL”的重要失败模式

作者还把实验指标直接当作 reward，使用 GRPO 训练 Qwen3-30B ideator。

### 表面结果

RL 确实提高了平均 reward：

- GRPO 环境平均 accuracy 从 0.253 上升到 0.343；
- nanoGPT 环境平均 reward 从 0.194 上升到 0.246。

如果只看平均值，会得出“RL 学会提出更好的研究 idea”的结论。

### 更重要的结果：上界没有提升

科学发现更关心的是能否找到一个突破性 idea，也就是 max reward / upper bound。论文发现：

- max reward 没有稳定上升；
- thinking trace 变短；
- idea diversity 下降；
- 模型收敛到少数容易实现、稳定获得正奖励的方案。

nanoGPT 环境中，训练后期一个 batch 的 128 个 idea 里，有 119 个集中在两类简单方案：

1. 把 RMSNorm 换成 LayerNorm；
2. 对中间 checkpoint 使用 exponential moving average。

因此论文给出一个很重要的区分：

```text
提高平均 idea 质量
≠
提高突破性 idea 的上界
```

标准 RL 奖励容易执行、稳定得分的方案，却可能压制高风险、高潜在收益的新方向。这是开放式研究与数学、代码等可验证任务之间的关键差异。

## 六、整篇论文的逻辑

```text
LLM idea 可能只是语言上合理
        ↓
需要真实执行结果作为 grounding
        ↓
先构建 Implementer + Scheduler + Worker
        ↓
证明大量 frontier LLM idea 可以被自动运行
        ↓
用 execution reward 做 evolutionary search / RL
        ↓
进化搜索能有效利用历史轨迹
        ↓
直接 RL 提高平均值，但发生 mode collapse
        ↓
自动研究仍需要探索、多样性、新颖性和泛化机制
```

## 七、核心贡献的准确边界

这篇论文证明了“执行反馈闭环可行”，但没有证明自动研究已经能稳定替代人类研究者：

- 只测试 nanoGPT 预训练和 GRPO 后训练两个环境；
- 小规模收益是否迁移到更大模型、数据集和训练预算，尚未验证；
- 当前执行器主要是代码 diff + 固定环境，不是可以自由安装依赖、调试和设计实验的完整 research agent；
- reward 主要衡量 effectiveness，没有系统衡量 novelty、interestingness 和科学解释力；
- 最好的小规模方案可能不能泛化到更大规模或其他数据集；
- 执行器本身可能失败，生成的 patch 也可能过拟合固定 benchmark。

所以论文的正确定位是：**一项关于自动研究反馈基础设施和搜索动力学的可行性研究，而不是完整的 Automated Scientist。**

## 八、对 Agent Engineering 的启发

### 1. Evaluator 必须尽量连接真实环境

Agent 不应只输出“我认为这个方案有效”。如果任务有可执行的环境，就应让环境返回结果：测试是否通过、准确率是否提升、延迟是否下降、成本是否降低。

### 2. 记录完整 trajectory，而不是只记最终分数

论文保存 idea、代码 diff、patch log、执行日志、训练配置和 validation metric。这样才能分析：

- 是 idea 不好，还是实现失败；
- 是代码能运行但没有效果，还是 evaluator 被污染；
- 哪类历史轨迹真正帮助了下一轮搜索。

### 3. 不要只看平均成功率

对于 Agent 或研究 idea，至少同时看：

- execution / completion rate；
- average reward；
- best-of-N / max reward；
- diversity；
- 跨数据集或跨规模泛化。

只看平均值，可能把系统优化成“稳定但平庸”的策略。

### 4. 提案中的评测要写成四元组

将论文的方法直接翻译到 CS329Z 项目：

```text
Request / task
Environment
Stopping criteria
Scorer
```

其中 scorer 应尽量是 code-based 或任务结果，而不是只让另一个 LLM 判断“看起来是否合理”。这正是 execution-grounding 对项目提案最直接的约束。

## 最后记忆点

> **Execution grounding 把 Agent 的“语言动作”接到真实世界的反馈上；但反馈如果只有单一 reward，可能把探索压成少数容易得分的套路。**

这篇论文的双重贡献因此是：一方面证明 `generate → implement → execute → observe → learn` 闭环有效；另一方面证明闭环中的 reward 和 search 设计决定了系统会走向发现，还是走向 mode collapse。
