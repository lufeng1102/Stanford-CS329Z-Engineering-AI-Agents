# L18 Coding & Software Agents

采集日期：2026-12-04。来源为 [lecture18.pdf](../../slides/lecture18.pdf)，84 页，`pdfinfo` 题名为 **`[15] Coding & Software Agents`**、作者字段为空，首页署名 Diyi Yang / Michael Ryan / John Yang。课程行是 2026-11-30 的 **Coding & Software Agents**。

> ⚠️ **编号口径**：文件名是 `lecture18.pdf`，讲义内部题名却写 **`[15]`**，与 [L15 讲义](../../slides/lecture15.pdf) 的 `lecture15.pdf` / 题名 `[13]` 属于同一类「文件序号 ≠ deck 内部编号」现象。引用时用文件名 `lecture18.pdf`，不要据 `[15]` 改写课表讲次。

## 讲义结构

1. **What's a coding agent?**（p3–p11）。先把 coding agent 定义成 ReAct 的一个具体实例：模型在终端环境里写代码、执行、读 stdout、再修改。任务限定为能在终端完成的事，核心是 write → execute → revise 的 action-observation 循环。
2. **Machines that Code：简史**（p12–p25）。1950s 编译器 → 1960s program synthesis → inductive synthesis（从例子学程序）→ 1980s deductive synthesis（从形式规约推导）→ 2010s 自然语言当规约 → 2020s 神经方法接上早期语言模型组件。
3. **Evaluation Pt. 1：三个观察**（p26–p50）。
   - 代码相似度不重要：HumanEval 改用执行与单元测试，而不是比对参考实现；同一任务不同次生成可以写法完全不同。
   - Coding 是交互式的：HumanEval / APPS / MBPP 都是函数补全式任务；套上 ReAct 的写—跑—改循环后，模型在各任务上普遍更好。
   - 现成题目不反映真实 SWE：真实工作是 issue–PR 对和大仓库；把 issue–PR 转成任务就是 SWE-bench 的来路，而模型在这类任务上明显吃力。
4. **Agents**（p51–p73）。SWE-bench 最早的 baseline 是 RAG；直接「把 GPT-4 接进终端」不行，因为 LM 与人类/软件用户的操作习惯不同。SWE-agent 引入 Agent-Computer Interface（ACI），并说明 harness / scaffold / agent 在课上基本同义。随后是 harness 消融、trajectory 分析，以及 2024 年后的 scaffold 爆发：AutoCodeRover、OpenHands、Agentless、SWE-search、mini-SWE-agent、live-SWE-agent。结尾指出 SWE-bench 分数与模型能力提升高度相关。
5. **Evaluation Pt. 2：评测与能力共生**（p74–p82）。SWE-bench 后续扩展语言、仓库与功能覆盖；再往外是 Terminal-Bench（终端任务）、MLE-bench / PaperBench / PostTrainBench（ML 工程与研究复现）、Commit0 / NL2Repo / ProgramBench（从零写代码库）、CyBench / CyberGym（安全 CTF）、SWE-sweep / SWEeper-bench（让模型自己找 bug）。
6. **Summary**（p83–p84）。早期自动编程是符号方法，现在是「评测设计 ↔ agent 设计」共同演化。

## 与课表 readings 的对应

- [SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](../papers/07-applications/02-coding-agents/2405.15793-swe-agent.pdf) 是主阅读，对应 p56–p63 的 ACI、harness 消融与 trajectory 分析。
- [OpenHands: An Open Platform for AI Software Developers](../papers/03-building-agents/2407.16741-openhands.pdf) 是主阅读，对应 p67 的 scaffold 对比。
- [Claude Code: Best Practices for Agentic Coding](../blogs/w9-anthropic-claude-code-best-practices.md) 与 [Effective Harnesses for Long-Running Agents](../blogs/w9-anthropic-effective-harnesses.md) 是补充工程材料。
- [SWE-bench](../papers/07-applications/03-coding-benchmarks/2310.06770-swe-bench.pdf) 是 11/16 guest lecture 的阅读，本讲 p42–p49、p53 反复用到。

## 讲义额外引用

以下工作出现在讲义页内，属于讲义引用或案例，不是 11/30 课表新增的 required/additional readings。**2026-12-06 已把能找到公开 PDF 的 24 篇补到 [`readings/papers/07-applications/`](../papers/07-applications/)**，并按主题分进 `01-code-models/`、`02-coding-agents/`、`03-coding-benchmarks/`；分类表见 [`07-applications/README.md`](../papers/07-applications/README.md)，逐项指纹见 [`lecture18-19-papers-2026-12-06.json`](lecture18-19-papers-2026-12-06.json)。

| 工作 | 讲义页 | 本地文件 |
|---|---:|---|
| code2vec（Alon et al. 2018） | p188 | `1803.09473-code2vec.pdf` |
| NL2Bash（Lin et al. 2018） | p196 | `1802.08979-nl2bash.pdf` |
| CodeBERT（Feng et al. 2020） | p205 | `2002.08155-codebert.pdf` |
| CodeBLEU（Ren et al. 2020） | p214 | `2009.10297-codebleu.pdf` |
| CodeXGLUE（2021） | p28 | `2102.04664-codexglue.pdf` |
| CodeT5（2021） | p28 | `2109.00859-codet5.pdf` |
| PLBART（2021） | p28 | `2103.06333-plbart.pdf` |
| HumanEval（Chen et al. 2021） | p31 | `2107.03374-humaneval.pdf` |
| APPS（Hendrycks et al. 2021） | p302 | `2105.09938-apps.pdf` |
| InterCode（Yang et al. 2023） | p58–p61 | `2306.14898-intercode.pdf` |
| AutoCodeRover（Zhang et al. 2024） | p66 | `2404.05427-autocoderover.pdf` |
| Agentless（Xia et al. 2024） | p68 | `2407.01489-agentless.pdf` |
| SWE-Search（Antoniades et al. 2024） | p69 | `2410.20285-swe-search.pdf` |
| live-SWE-agent（Xia et al. 2025） | p71 | `2511.13646-live-swe-agent.pdf` |
| MLE-bench（Chan et al. 2024） | p78 | `2410.07095-mle-bench.pdf` |
| PaperBench（Starace et al. 2025） | p78 | `2504.01848-paperbench.pdf` |
| PostTrainBench（Rank et al. 2026） | p78 | `2603.08640-posttrainbench.pdf` |
| Commit0（Zhao et al. 2024） | p80 | `2412.01769-commit0.pdf` |
| NL2Repo-Bench（Yang et al. 2026） | p80 | `2512.12730-nl2repo-bench.pdf` |
| ProgramBench（Ding et al. 2025） | p80 | `2605.03546-programbench.pdf` |
| Cybench（Zhang et al. 2025） | p81 | `2408.08926-cybench.pdf` |
| CyberGym（Wang et al. 2025） | p81 | `2506.02548-cybergym.pdf` |
| SWE-sweep（2026） | p82 | `2611.35250-swe-sweep.pdf` |
| SWEeper-Bench（2026） | p82 | `2610.14096-sweeper-bench.pdf` |

已在其它讲次落盘、这里不重复下载的：ReAct `03-building-agents/2210.03629-react.pdf`、CoALA `general/2309.02427-cognitive-architectures-for-language-agents.pdf`、SWE-agent `07-applications/02-coding-agents/2405.15793-swe-agent.pdf`、SWE-bench `07-applications/03-coding-benchmarks/2310.06770-swe-bench.pdf`、OpenHands `07-applications/02-coding-agents/2407.16741-openhands.pdf`、Terminal-Bench `04-multi-agent-optimization/2601.11868-terminal-bench.pdf`。

没有单独论文、只留说明或入口的：**mini-SWE-agent**（Lieret et al. 2025，项目没有 arXiv 论文，README 已存 [`w10-mini-swe-agent-readme.md`](../blogs/w10-mini-swe-agent-readme.md)）；**LLMStats**（p64，benchmark 排行榜站点）；**DeepSWE**（只在 Summary 提到，未给引用）。

讲义中的分数、百分比与时间线都是 deck 报告值，本地未复现，不能当作独立实验结果。
