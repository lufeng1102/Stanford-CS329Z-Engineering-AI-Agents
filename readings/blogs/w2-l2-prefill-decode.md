# Prefill and Decode for Concurrent Requests

> Benjamin Merkel（TNG），Hugging Face Blog，2025-04-16。  
> 原文：[huggingface.co/blog/tngtech/llm-performance-prefill-decode-concurrent-requests](https://huggingface.co/blog/tngtech/llm-performance-prefill-decode-concurrent-requests)  
> 课：CS329Z Lecture 2 p123 Image Credit。采集：2026-09-29。

服务很多用户时，重叠请求怎么影响延迟、吞吐、GPU。TNG：24 张 H100、50 个应用、每小时 5000+ 次推理、每天千万级 token。

## 两阶段

自回归一次吐一个 token。第一个 token 依赖整段 prompt；后面的还依赖已生成的，单请求不能在生成维上并行。

- **Prefill**：算第一个输出 token；prompt 可以一起算。算力密集。指标 TTFT。
- **Decode**：后面的 token，一步一个。通常内存带宽受限（权重 + KV）。指标 TPOT。

交互目标：TTFT ≤ 3s；TPOT 100–300ms（约 3–10 tok/s）。超过 5s 或 ~1 tok/s 体感坏掉。批处理更在意总 tok/s。输入比输出便宜，是因为 prefill 每个输入 token 比生成一个输出 token 便宜。

## 并发

**静态 batch**：凑满一批跑到全员结束。短请求等最长的。Decode 不被打断（TPOT 好），GPU 浪费、TTFT 可能很大。

**Continuous batching**：做完的立刻走、新的补位，不同请求的 prefill 和 decode 重叠。

**Prefill-first**（vLLM / TGI）：新请求的 prefill 一能塞就跑。Prefill 和在飞的 decode 共用一次 GPU op 时，这次 op 被 prefill 主导，别人那一步几乎只吐一个 token。TTFT 最短，别人的流会顿。

**Chunked prefill**：把 prompt 切块，并发 decode 每块还能吐一个 token，而不是整段 prefill 期间完全停。TTFT 略升。块宽常 512–8192。TNG 观测：均匀请求上 chunked prefill 总吞吐 +50%，现已默认。

接到 L2 p120–135：roofline 上 prefill 算力墙、decode 内存墙。harness 里「先塞一大段系统提示再问」会把 TTFT 打满。
