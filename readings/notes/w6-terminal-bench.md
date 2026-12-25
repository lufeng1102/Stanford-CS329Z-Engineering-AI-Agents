# Terminal-Bench：把 terminal agent 放进真实任务环境

## 来源

- 课程 guest lecture：Mon Oct 26，Ryan Marten / Alex Shaw（Laude Institute）
- 论文：[Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces](https://arxiv.org/abs/2601.11868)，Merrill et al.，arXiv v1，2026-01-17；课程官网标为 ICLR 2026
- 项目站：[tbench.ai](https://tbench.ai/)
- 本地论文：[2601.11868-terminal-bench.pdf](../papers/04-multi-agent-optimization/2601.11868-terminal-bench.pdf)

## 核心贡献

Terminal-Bench 2.0 面向命令行环境中的长程 agent 任务，收录 89 个来源于真实工作流的困难任务。每个任务包含独立的容器化环境、人工编写的任务说明与参考解、以及用于验证完成情况的完整测试。论文报告 frontier models / agents 在 benchmark 上的得分低于 65%，并通过错误分析定位 agent 改进方向。

它把“agent 是否完成任务”从主观的最终文本质量，变成可复现的环境状态与测试结果：agent 通过 shell 命令、文件编辑、代码执行和自定义工具改变环境，grader 再检查任务是否满足测试。这个设计与课程的 4-tuple 框架直接对应：request 是任务指令，environment 是预置容器，stopping criteria 是 agent 结束或超时，scorer 是任务测试。

## 对 CS329Z 的启发

1. **真实感来自环境与约束**：任务要有具体依赖、已有文件、工具边界和可验证产物；只给一个问答 prompt 很难测出长程 agent 的工程能力。
2. **评测 harness 是系统的一部分**：容器隔离、超时、日志、重试和测试执行决定了结果是否可复现，也决定了失败能否归因到模型、scaffold 或环境。
3. **难度要能拉开差距**：Terminal-Bench 选择配置 legacy system、复现研究论文、软件工程等高技能任务；课程项目可以采用同样思路，做 tiny-but-targeted benchmark，而不是堆大量简单样例。
4. **错误分析比单一分数更有用**：将失败分解为规划、工具使用、环境理解、调试和验证环节，才能指导 prompt、记忆、multi-agent 编排或 test-time compute 的优化。

## 阅读时关注

- 任务是否真的代表真实工作流，而不是把测试技巧当成能力？
- reference solution 与 tests 是否覆盖多种正确实现？
- 容器、网络、随机性和资源限制是否会引入额外方差？
- 低分来自模型能力、harness 设计，还是 agent 没有获得必要的工具/上下文？

