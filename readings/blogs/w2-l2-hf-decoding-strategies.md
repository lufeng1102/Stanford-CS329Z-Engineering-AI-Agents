# Decoding Strategies in Large Language Models

> Maxime Labonne（mlabonne），Hugging Face Community，2024-10-29。  
> 原文：[huggingface.co/blog/mlabonne/decoding-strategies](https://huggingface.co/blog/mlabonne/decoding-strategies)  
> 课：CS329Z Lecture 2 p23 Further Reading。采集：2026-09-29。

架构、数据和训练占了大部分注意力。怎么选下一个 token——greedy、beam、top-k、nucleus——同样重要。旋钮：`temperature`、`num_beams`、`top_k`、`top_p`。

## 背景

GPT-2 在 prompt「I have a dream,」上再写五个 token，得到类似「I have a dream of being a doctor.」模型不是一次吐整句。它对词表打 logits，softmax 成概率，解码器挑下一个。

分词（BPE）把文本映成 ID。GPT-2 估计 \(P(w_i \mid w_1,\ldots,w_{i-1})\)（词表 50,257）。整句概率是条件概率的乘积。解码就是把这份分布变成文本的策略。

## Greedy

每步只留最高概率 token。便宜（只存一条路），短视：局部差一点的选择可能打开更好的整句。演示树里 “being” (~9.68%)、“doctor” (~2.86%) 都弱，说明先选 “of” 带偏了。

## Beam

保留 \(n\) 条最好前缀直到最大长度或 EOS，再取总分最高的完整 beam。分数是 log-prob 之和，常除以长度，避免偏爱长句。两 beam、五个 token 时，胜出句是重复的「I have a dream. I have a dream」（叶分数约 −0.69），打败 greedy（约 −1.16）。候选多不等于有趣。

## Top-k

从 \(k\) 个最可能的 token 里随机抽（其余丢掉），再归一化。**Temperature** \(T\) 在 softmax 前除 logits：\(T=1\) 是原分布；小 \(T\)（如 0.1）削尖峰、少「创意」。同一棵树上得到「I have a dream job and I want to」——比重复梦境更像人话，即使分数更差（约 −1.01 vs −0.69）。高分 ≠ 更好的英语。

## Nucleus（top-p）

按概率排序，取累计质量刚超过 \(p\) 的最短前缀。集合大小每步可变，往往更多样。\(p=0.5\) 时演示输出「I have a dream. I'm going to」。过滤后的 logits 要再 softmax，否则质量不归一。

## 收口

| 策略 | 特点 |
|---|---|
| Greedy | 快，局部最优，全局常弱 |
| Beam | 多条路，仍可能平淡循环 |
| Top-k | 固定宽度随机 |
| Nucleus | 按累计质量动态宽度 |

按任务在多样 vs 可控之间选。课上 p22：数学/代码更可预测（低温）；创意写作要多样；beam 更贵（时间和内存）。

Notebook：[GitHub](https://github.com/mlabonne/llm-course/blob/main/Decoding_Strategies_in_Large_Language%C2%A0Models.ipynb) · [Colab](https://colab.research.google.com/drive/19CJlOS5lI29g-B3dziNn93Enez1yiHk2)
