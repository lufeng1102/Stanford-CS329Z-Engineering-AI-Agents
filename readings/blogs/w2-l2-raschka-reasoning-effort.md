# Controlling Reasoning Effort in LLMs

> Sebastian Raschka，2026-07-18。  
> 原文：[magazine.sebastianraschka.com/p/controlling-reasoning-effort-in-llms](https://magazine.sebastianraschka.com/p/controlling-reasoning-effort-in-llms)  
> 课：CS329Z Lecture 2 p140–144 Image Credit / 推理档位。采集：2026-09-29。

这篇讲的是：**同一个权重**怎么学会 low / medium / high 几档推理，不是「怎么把基座变成 reasoner」。

Reasoning model 在这篇里的定义：先吐逐步中间痕迹，再给最终答案。训练规模和推理规模是两根杠杆。RLVR（DeepSeek-R1）用可验证的 0/1 奖励（数学求解器、代码测试）；痕迹本身不当更新信号。推理侧：更长输出、self-consistency、self-refine。

`<think>…</think>` 是记账，不是能力来源。Qwen3 用空 think 块做硬开关（off 时生成从答案开始）。GPT-OSS 把 `Reasoning: low/medium/high` 写进系统提示——**只有 post-training 教过这个映射才有效**。

两套常见配方（常叠用）：

1. **Effort-conditioned RLVR**：low 档长度惩罚重，high 档轻或没有。Inkling：\(R(e)=R_{\text{task}}-\lambda(e)N_{\text{tokens}}\)。
2. **SFT after RLVR**：把档位标签和目标痕迹长度配成对。

课上 p144 点名的两条：

- **Inkling**（Thinking Machines）：连续 0–1 预算，系统提示里写 effort，λ 跟着变。
- **Kimi K3**：对了 +1、错了 0、错且超预算 −1；多教师蒸馏（general / agent / coding × high/med/low）。

Nemotron 还加客户端硬预算：到点就关 `</think>` 逼出答案，SFT 里随机截断痕迹，让模型能在外部停止后跳到答案。

接到 L2：选 Luna/Terra/Sol 是换模型规模；改同一模型的 effort 是 test-time compute。小模型 high effort 有时能打大模型 low effort。HW1 里如果用带 reasoning 的模型，档位是成本旋钮，不是默认拉满。
