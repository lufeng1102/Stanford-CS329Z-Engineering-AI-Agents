# Introduction · Deep Generative Models notes

> 原文：[deepgenerativemodels.github.io/notes/introduction/](https://deepgenerativemodels.github.io/notes/introduction/)  
> 课：CS329Z Lecture 2 p23 Further Reading。采集：2026-09-29。  
> slides 写的是 `https://deepgenerativemodels.github.io/notes/introduction/`；`deepgenerativemodels.stanford.edu` 解析失败，用 github.io。  
> 扫读。本周精读仍是 RAG / ColBERT。

照片、消息、图、视频都是从一个未知分布里抽出的有限样本。生成模型要做的，是用已有数据集 \(D\) 去逼近那个真实数据分布 \(p_{\mathrm{data}}\)。

## 1. 核心目标

观察到的数据视为来自 \(p_{\mathrm{data}}\) 的样本。学习 = 根据 \(D\) 近似这个分布，而不是背下每一张图、每一段话。

## 2. 模型学习

**参数化。** 把数据集的信息浓缩进有限参数 \(\theta\)。能放大、能共享结构，但模型族 \(\mathcal{M}\) 覆盖的分布更少。

**优化。** 在族里找 \(\theta\)，让模型分布 \(p_\theta\) 和数据分布之间的某种差距最小：

\[
\min_{\theta \in \mathcal{M}} \; d(p_{\mathrm{data}},\, p_\theta)
\]

设计三件事：族怎么写、用哪种差距 \(d\)、怎么优化。

**高维难题。** 一张手机照片住在约 \(10^{8000000}\) 种组合的离散空间里；ImageNet（约 1500 万张）相对仍很小。问题严重欠定，必须发现并利用现实数据里的底层结构，不能靠把空间填满。

## 3. 下游推理（三大任务）

学成之后通常问三件事。后两件很难评，也不是每个族都支持每一种查询。

| 任务 | 问什么 | 例子 |
|---|---|---|
| **密度估计** | 给点 \(x\)，\(p_\theta(x)\) 多大 | 这张图像不像目标类 |
| **采样生成** | 抽新点 \(x_{\mathrm{new}} \sim p_\theta(x)\) | 合成没见过的图 / 下一 token |
| **无监督特征** | 抽出高层语义结构 | 犬类图里的品种 |

## 接到 L2

语言模型是生成式：对 token 序列建模就能采样（slides p13）。这篇是「生成模型」那一层的课内笔记——LM 是 \(p_\theta(x_1,\ldots,x_n)\) 的自回归特例，解码（greedy / temperature / nucleus）是采样任务上的旋钮。不是 agent 主线，扫即可。
