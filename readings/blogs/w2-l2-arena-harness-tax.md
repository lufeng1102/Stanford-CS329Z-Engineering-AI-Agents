# HarnessTax: How Much Does the Harness Matter for Coding Agents?

> Arena Team，2026-09-16（18 日修订）。  
> 原文：[arena.ai/blog/coding-agents-harness-tax](https://arena.ai/blog/coding-agents-harness-tax)  
> 课：CS329Z Lecture 2 p166 Image Credit（Avoid bloat / Pi 四工具）。采集：2026-09-29。  
> 扫读。本周精读仍是 RAG / ColBERT。

Harness = 管工具、上下文、任务执行的那一层软件（Claude Code、Codex CLI、Pi）。问的不是「哪个模型更强」，是 **同一模型换包装，成功率和账单怎么变**。

主结论：

> harness choice can significantly impact cost, even when task success rates are similar.

成功率差不多，包装层仍能大幅改成本。这就是 slides 说的 **harness tax**。

## 方法

21 组「模型 × harness」：7 个模型 × 3 个 harness（Claude Code、Codex CLI、Pi）。基准：SWE-bench Lite、Terminal-Bench 2.0。每个组合在 30 个随机任务上跑 3 次。单任务最多 100 轮。Token 成本按 2026-09-01 API 直连价。

## 钉三句

**1. 税主要落在成本，不落在成功率。**

相同成功率下，不同 harness 成本最多差约 **5×**。成功率差距大约只在 ±2% 到 ±5%。

SWE-bench Lite 上 Claude Fable 5：Claude Code 成功率 97.8%、\$1.33；Pi 96.7%、\$0.67。成功率多 1.1 个百分点，成本近乎翻倍。平均看，Claude Code 的 token 成本是 Pi 的 1.5–2.0×、Codex CLI 的 1.6×。

**2. 极简工具集也能停在帕累托前沿。**

Pi 只留四个工具：**read / write / edit / bash**（slides p166 点名；原文摘录没写成清单，以 slides 为准）。SWE-bench Lite 和 Terminal-Bench 2.0 上都在帕累托前沿。开局上下文（系统指令 + 工具 schema）平均长度，Claude Code 是 Pi 的 **10× 以上**——这是税的第一刀：还没开始干活，窗口已经肥了。

**3. 官方 harness 不一定是该模型的最优点。**

厂商会在自家包装上针对优化，但 12 组「模型 × benchmark」里有 **9 组** 的最高成功率落在第三方 harness。例：Sonnet 4.6 在 Codex CLI 上 68.9% > Claude Code 66.7%；GPT-5.6 Sol 在 Pi 上 83.3%、成本大约一半，Codex 78.9%。

## 接到课上

Context Engineering：工具少、不重叠；多余 harness 不只是复杂度，是真金白银。HW1 精神一致——不用框架、只用 chat completion，先自己写最小循环，再决定要不要加包装。检索留给下一讲 RAG，不塞进这四个工具。

Week 9 coding agents（SWE-agent / OpenHands / Claude Code）会再碰到同一把尺子：scaffold 是设计决策，不是默认用官方 CLI。
