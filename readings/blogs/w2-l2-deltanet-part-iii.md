# DeltaNet Explained (Part III)

> Songlin Yang。原文：[sustcsonglin.github.io/blog/2024/deltanet-3](https://sustcsonglin.github.io/blog/2024/deltanet-3/)  
> 课：CS329Z Lecture 2 p26 / 63 / 86 / 88 Figure Credit。采集：2026-09-29。

Softmax attention 留一份增长的 KV 历史；DeltaNet 用有界循环状态，不做全量成对打分。340M 上语言模型 / commonsense 能打平 softmax Transformer，查找任务仍落后。加两个全局 softmax mixer（或局部窗口）能把检索拉回来；1.3B 上这种混合甚至超过纯 softmax，cache 更小。

线性 mixer 去掉权重和的除数，对 mixer 输出做 RMS-norm，对 key 做 L2-norm，更新更像投影而不是 softmax 权重。

接到 L2 p87–90：Full softmax \(O(n^2)\)、能回看所有 token；linear \(O(n)\)、恒定状态、长程更弱。实践是混用（Kimi K3：MHLA + linear attention）。这篇是图的来源，不是本周精读。
