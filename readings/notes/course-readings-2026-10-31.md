# CS329Z 最新课表与 readings 完整对照

> 采集日期：2026-10-31；官方源码 commit `0525178b508b833fa943e688ef1f690cefdd1ce5`。
> 下列主／补分组、lecture title 与 description 直接取自当前课表；“已有全文”不表示本轮重新下载或已精读，也不表示所有存量论文都与远程最新修订逐字节相同。

## W1 · Wed Sep 23 · Introduction — What Are Agentic Systems?

Course logistics, a brief history of agents, and the anatomy of an agent: LLM core, reasoning, memory, tools, and environment. Compound AI systems and workflows vs. agents, plus the key challenges of reliability, training, safety, and evaluation.

模块：Foundations & Landscape。

讲义：[lecture01.pdf](../../slides/lecture01.pdf)。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Zaharia et al. "The Shift from Models to Compound AI Systems." BAIR Blog (2024).](https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/) | [已有正文／入口内容](../../readings/blogs/w1-zaharia-compound-ai-systems.md) |
| 主阅读 | [Weng. "LLM Powered Autonomous Agents." Lil'Log (2023).](https://lilianweng.github.io/posts/2023-06-23-agent/) | [已有正文／入口内容](../../readings/blogs/w1-weng-llm-powered-autonomous-agents.md) |
| 主阅读 | [Kapoor et al. "AI Agents That Matter." TMLR (2025).](https://arxiv.org/abs/2407.01502) | [PDF 全文](../../readings/papers/01-foundations-llms/2407.01502-ai-agents-that-matter.pdf) |

## W2 · Mon Sep 28 · LLMs for Builders

Language model internals for agent builders: decoding strategies, transformer attention (including linear and hybrid) and context length, the pretraining-to-post-training pipeline, inference and test-time scaling, structured I/O and constrained decoding, and context engineering.

模块：Foundations & Landscape。

讲义：[lecture02.pdf](../../slides/lecture02.pdf)。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Vaswani et al. "Attention Is All You Need." NeurIPS (2017).](https://arxiv.org/abs/1706.03762) | [PDF 全文](../../readings/papers/01-foundations-llms/1706.03762-attention-is-all-you-need.pdf) |
| 主阅读 | [Katharopoulos et al. "Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention." ICML (2020).](https://arxiv.org/abs/2006.16236) | [PDF 全文](../../readings/papers/01-foundations-llms/2006.16236-transformers-are-rnns-linear-attention.pdf) |
| 主阅读 | [Rajasekaran et al. "Effective Context Engineering for AI Agents." Anthropic (2025).](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | [已有正文／入口内容](../../readings/blogs/w2-anthropic-effective-context-engineering.md) |

## W2 · Wed Sep 30 · Retrieval-Augmented Generation (RAG)

Why retrieval helps, then the RAG pipeline end to end: indexing (chunking, contextual retrieval, RAPTOR, HNSW), retrievers from BM25 and DPR to hybrid search, reranking, and ColBERT, agentic RAG (Self-RAG, Search-R1), and common failure modes. Plus a course project overview.

模块：Building Blocks。

讲义：[lecture03.pdf](../../slides/lecture03.pdf)。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Lewis et al. "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks." NeurIPS (2020).](https://arxiv.org/abs/2005.11401) | [PDF 全文](../../readings/papers/02-rag/2005.11401-rag.pdf) |
| 主阅读 | [Karpukhin et al. "Dense Passage Retrieval for Open-Domain Question Answering." EMNLP (2020).](https://arxiv.org/abs/2004.04906) | [PDF 全文](../../readings/papers/02-rag/2004.04906-dpr-dense-passage-retrieval.pdf) |
| 主阅读 | [Khattab & Zaharia. "ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT." SIGIR (2020).](https://arxiv.org/abs/2004.12832) | [PDF 全文](../../readings/papers/02-rag/2004.12832-colbert.pdf) |

## W3 · Mon Oct 5 · Tool Use & Function Calling

Why LLMs need tools and how they learn to use them: Toolformer, scaling to thousands of APIs with Gorilla and ToolLLM, standard interfaces from REST to function calling to MCP, evaluating tool use with BFCL, ToolBench, and τ-bench, and common failure modes.

模块：Building Blocks。

讲义：[lecture04.pdf](../../slides/lecture04.pdf)。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Schick et al. "Toolformer: Language Models Can Teach Themselves to Use Tools." NeurIPS (2023).](https://arxiv.org/abs/2302.04761) | [PDF 全文](../../readings/papers/01-foundations-llms/2302.04761-toolformer.pdf) |
| 主阅读 | [Patil et al. "Gorilla: Large Language Model Connected with Massive APIs." NeurIPS (2024).](https://arxiv.org/abs/2305.15334) | [PDF 全文](../../readings/papers/03-building-agents/2305.15334-gorilla.pdf) |
| 主阅读 | [Model Context Protocol Specification, revision 2025-06-18. modelcontextprotocol.io (2025).](https://modelcontextprotocol.io/specification/2025-06-18) | [规范入口页正文；未镜像全部子页](../../readings/blogs/w3-mcp-specification-2025-06-18.md) |

## W3 · Wed Oct 7 · Frameworks & Orchestration

The data, system, and evals pillars of agent engineering, with live demos of DSPy (signatures, modules, optimizers) and LangGraph (state, nodes, edges). A tour of open-source agent harnesses (mini-SWE-agent, OpenHands, Pi), durable orchestration with Temporal, observability tooling, and best practices.

模块：Frameworks & Agent Design。

讲义：[lecture05.pdf](../../slides/lecture05.pdf)。

官方课堂代码（保留入口）：https://github.com/cs329z/lecture5-frameworks

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Khattab et al. "DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines." ICLR (2024).](https://arxiv.org/abs/2310.03714) | [PDF 全文](../../readings/papers/03-building-agents/2310.03714-dspy.pdf) |
| 主阅读 | [LangChain. "LangGraph Overview." LangChain Docs.](https://docs.langchain.com/oss/python/langgraph/overview) | [已有正文／入口内容](../../readings/blogs/w3-langgraph-overview.md) |
| 主阅读 | [Arena.ai. "HarnessTax: How Much Does the Harness Matter for Coding Agents?" Arena Blog (2026).](https://arena.ai/blog/coding-agents-harness-tax) | [已有正文／入口内容](../../readings/blogs/w2-l2-arena-harness-tax.md) |

## W4 · Mon Oct 12 · Agent Design Patterns & Scaffolds

Workflows vs. agents and the design patterns for each: five composable workflow patterns, reasoning and acting patterns (ReAct, Reflexion, CodeAct, ReWOO), and context-management patterns (event logs, compaction, observation masking, context isolation). Case study of the Pi harness.

模块：Frameworks & Agent Design。

讲义：[lecture06.pdf](../../slides/lecture06.pdf)。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Yao et al. "ReAct: Synergizing Reasoning and Acting in Language Models." ICLR (2023).](https://arxiv.org/abs/2210.03629) | [PDF 全文](../../readings/papers/03-building-agents/2210.03629-react.pdf) |
| 主阅读 | [Schluntz & Zhang. "Building Effective AI Agents." Anthropic (2024).](https://www.anthropic.com/engineering/building-effective-agents) | [已有正文／入口内容](../../readings/blogs/w2-anthropic-building-effective-agents.md) |
| 主阅读 | [LangChain. "Context Engineering." LangChain Blog (2025).](https://www.langchain.com/blog/context-engineering-for-agents) | [已有正文／入口内容](../../readings/blogs/l6/l6-langchain-context-engineering.html) |
| 补充 | [Shinn et al. "Reflexion: Language Agents with Verbal Reinforcement Learning." NeurIPS (2023).](https://arxiv.org/abs/2303.11366) | [PDF 全文](../../readings/papers/03-building-agents/2303.11366-reflexion.pdf) |
| 补充 | [Wang et al. "Executable Code Actions Elicit Better LLM Agents." ICML (2024).](https://arxiv.org/abs/2402.01030) | [PDF 全文](../../readings/papers/03-building-agents/2402.01030-codeact.pdf) |

## W4 · Wed Oct 14 · Agent Memory Architectures

Why agents need memory and the four types (working, episodic, semantic, procedural). Four architecture patterns: skill libraries, tiered hierarchies like MemGPT, reflective consolidation, and memory maintenance. Memory benchmarks and open problems in forgetting, privacy, and over-personalization.

模块：Memory & Multi-Agent Systems。

讲义：[lecture07.pdf](../../slides/lecture07.pdf)。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Sumers et al. "Cognitive Architectures for Language Agents." TMLR (2024).](https://arxiv.org/abs/2309.02427) | [PDF 全文](../../readings/papers/general/2309.02427-cognitive-architectures-for-language-agents.pdf) |
| 主阅读 | [Packer et al. "MemGPT: Towards LLMs as Operating Systems." arXiv (2023).](https://arxiv.org/abs/2310.08560) | [PDF 全文](../../readings/papers/03-building-agents/2310.08560-memgpt.pdf) |
| 主阅读 | [Park et al. "Generative Agents: Interactive Simulacra of Human Behavior." UIST (2023).](https://arxiv.org/abs/2304.03442) | [PDF 全文](../../readings/papers/03-building-agents/2304.03442-generative-agents.pdf) |

## W5 · Mon Oct 19 · Multi-Agent Systems

When to use single vs. multi-agent systems and how to build them: orchestration patterns (orchestrator, swarm, hybrid), communication through handoffs, message boards, and the A2A protocol, and coordination infrastructure (task ledgers, shared memory, worktree isolation). Why multi-agent systems fail.

模块：Memory & Multi-Agent Systems。

讲义：[lecture08.pdf](../../slides/lecture08.pdf)。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Wu et al. "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation." COLM (2024).](https://arxiv.org/abs/2308.08155) | [PDF 全文](../../readings/papers/04-multi-agent-optimization/2308.08155-autogen.pdf) |
| 主阅读 | [Cemri et al. "Why Do Multi-Agent LLM Systems Fail?" NeurIPS Datasets & Benchmarks (2025).](https://arxiv.org/abs/2503.13657) | [PDF 全文](../../readings/papers/04-multi-agent-optimization/2503.13657-why-multi-agent-fail.pdf) |
| 主阅读 | [Kim et al. "Towards a Science of Scaling Agent Systems." arXiv (2025).](https://arxiv.org/abs/2512.08296) | [PDF 全文](../../readings/papers/04-multi-agent-optimization/2512.08296-scaling-agent-systems.pdf) |

## W5 · Wed Oct 21 · Optimization

When optimization pays off and how to do it: context optimization (bootstrapped few-shot, MIPROv2, OPRO, TextGrad, GEPA), weight optimization (SFT on agent rollouts, RL with PPO and GRPO, on-policy distillation), agents as optimizers (Darwin Gödel Machine, autoresearch), and when to optimize prompts vs. weights.

模块：Optimization。

讲义：[lecture09.pdf](../../slides/lecture09.pdf)。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Agrawal et al. "GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning." ICLR (2026).](https://arxiv.org/abs/2507.19457) | [PDF 全文](../../readings/papers/04-multi-agent-optimization/2507.19457-gepa.pdf) |
| 主阅读 | [Opsahl-Ong et al. "Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs." EMNLP (2024).](https://arxiv.org/abs/2406.11695) | [PDF 全文](../../readings/papers/04-multi-agent-optimization/2406.11695-mipro.pdf) |
| 主阅读 | [Shao et al. "DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models." arXiv (2024).](https://arxiv.org/abs/2402.03300) | [PDF 全文](../../readings/papers/01-foundations-llms/2402.03300-deepseekmath.pdf) |

## W6 · Mon Oct 26 · 📺 Guest Lecture: Terminal-Bench

Ryan Marten and Alex Shaw (Laude Institute), co-creators of Terminal-Bench, on benchmarking how well AI agents accomplish real-world tasks in a terminal environment.

讲义：[lecture10.pdf](../../slides/lecture10.pdf)。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Terminal-Bench project site (leaderboard, tasks, and harness).](https://www.tbench.ai/) | [静态首页；动态榜单行未采集](../../readings/blogs/w6-terminal-bench-project.md) |
| 主阅读 | [Merrill et al. "Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces." ICLR (2026).](https://arxiv.org/abs/2601.11868) | [PDF 全文](../../readings/papers/04-multi-agent-optimization/2601.11868-terminal-bench.pdf) |

## W6 · Wed Oct 28 · What Data Do Agents Need?

Traces, demonstrations, and feedback, data for optimization vs. evaluation, data flywheels, synthetic data generation, and collecting data from human-agent interaction.

模块：Data for Agentic Systems。

讲义：[lecture11.pdf](../../slides/lecture11.pdf)。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Shankar. "Data Flywheels for LLM Applications." (2024).](https://www.sh-reya.com/blog/ai-engineering-flywheel/) | [已有正文／入口内容](../../readings/blogs/w6-shankar-data-flywheels.md) |
| 补充 | [Tan et al. "Large Language Models for Data Annotation and Synthesis: A Survey." EMNLP (2024).](https://aclanthology.org/2024.emnlp-main.54/) | [PDF 全文](../../readings/papers/05-data-evaluation/2024.emnlp-main.54-llm-annotation-survey.pdf) |

## W7 · Mon Nov 2 · Data Selection & Quality

Finding maximally informative data, filtering and selection strategies, tiny-but-targeted benchmarks, annotation practices, quality assessment, and building datasets from agent traces.

模块：Data for Agentic Systems。

讲义：当前快照未列出。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Yang et al. "SWE-smith: Scaling Data for Software Engineering Agents." NeurIPS D&B (2025).](https://arxiv.org/abs/2504.21798) | [PDF 全文](../../readings/papers/05-data-evaluation/2504.21798-swe-smith.pdf) |
| 主阅读 | [Shankar et al. "Who Validates the Validators? Aligning LLM-Assisted Evaluation with Human Preferences." UIST (2024).](https://arxiv.org/abs/2404.12272) | [PDF 全文](../../readings/papers/05-data-evaluation/2404.12272-who-validates-validators.pdf) |
| 补充 | [Zhou et al. "LIMA: Less Is More for Alignment." NeurIPS (2023).](https://arxiv.org/abs/2305.11206) | [PDF 全文](../../readings/papers/05-data-evaluation/2305.11206-lima.pdf) |

## W7 · Wed Nov 4 · Evaluation Fundamentals & Benchmark Design

Why evals are hard, the 4-tuple framework (request, environment, stopping criteria, scorer), designing each component, properties of good benchmarks, realistic scaffolding, and reliability dimensions.

模块：Evaluation for Agentic Systems。

讲义：当前快照未列出。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Zhu et al. "Establishing Best Practices for Building Rigorous Agentic Benchmarks." (2025).](https://arxiv.org/abs/2507.02825) | [PDF 全文](../../readings/papers/05-data-evaluation/2507.02825-agentic-benchmarks.pdf) |
| 补充 | [Press. "How to Build Good Language Modeling Benchmarks." (2024).](https://ofir.io/How-to-Build-Good-Language-Modeling-Benchmarks/) | [已有正文／入口内容](../../readings/blogs/w7-press-good-lm-benchmarks.md) |
| 补充 | [Polo et al. "tinyBenchmarks: Evaluating LLMs with Fewer Examples." ICML (2024).](https://arxiv.org/abs/2402.14992) | [PDF 全文](../../readings/papers/05-data-evaluation/2402.14992-tinybenchmarks.pdf) |

## W8 · Mon Nov 9 · 📺 Fireside Chat with Andrew Ng

A fireside chat with Andrew Ng, hosted by Diyi Yang. Professor Ng is the founder of DeepLearning.AI, co-founder of Coursera, founding lead of Google Brain, and a Professor of Computer Science at Stanford.

讲义：当前快照未列出。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| — | 当前未列出 readings | 不从旧课表补造 |

## W8 · Wed Nov 11 · LLM-as-Judge & Evaluation Infrastructure

The three grader types, designing judge prompts, known biases, pairwise vs. pointwise evaluation, non-determinism metrics (pass@k vs. pass^k), harness design, and Anthropic's 8-step roadmap.

模块：Evaluation for Agentic Systems。

讲义：当前快照未列出。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Grace et al. "Demystifying Evals for AI Agents." Anthropic (2026).](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) | [已有正文／入口内容](../../readings/blogs/w8-anthropic-demystifying-evals.md) |
| 主阅读 | [Zheng et al. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena." NeurIPS (2023).](https://arxiv.org/abs/2306.05685) | [PDF 全文](../../readings/papers/05-data-evaluation/2306.05685-llm-as-judge.pdf) |
| 主阅读 | [Ryan et al. "AutoMetrics: Approximate Human Judgements with Automatically Generated Evaluators." ICLR (2026).](https://arxiv.org/abs/2512.17267) | [PDF 全文](../../readings/papers/05-data-evaluation/2512.17267-autometrics.pdf) |
| 补充 | [Zhu et al. "AutoLibra: Agent Metric Induction from Open-Ended Human Feedback." ICLR (2026).](https://openreview.net/forum?id=4BjGVZ7Bxn) | [PDF 全文（AutoLibra 使用已核对的 arXiv 对应版本）](../../readings/papers/05-data-evaluation/2505.02820-autolibra.pdf) |

## W9 · Mon Nov 16 · 📺 Guest Lecture: SWE-bench

Carlos Jimenez and Alexander Wettig (Anthropic), creators of SWE-bench, on the evolution and future of evaluations for coding capabilities and beyond.

讲义：当前快照未列出。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Jimenez et al. "SWE-bench: Can Language Models Resolve Real-World GitHub Issues?" ICLR (2024).](https://arxiv.org/abs/2310.06770) | [PDF 全文](../../readings/papers/07-applications/03-coding-benchmarks/2310.06770-swe-bench.pdf) |

## W9 · Wed Nov 18 · Agent Safety & Guardrails

Privacy risks of tool access, prompt injection (including indirect injection), red-teaming, sandboxing and permission models, output guardrails, liability considerations, responsible deployment, and human-in-the-loop patterns.

模块：Safety。

讲义：当前快照未列出。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Shao et al. "PrivacyLens: Evaluating Privacy Norm Awareness of LMs in Action." NeurIPS D&B (2024).](https://arxiv.org/abs/2409.00138) | [PDF 全文](../../readings/papers/06-safety/2409.00138-privacylens.pdf) |
| 主阅读 | [Zhang & Yang. "Searching for Privacy Risks in LLM Agents via Simulation." arXiv (2025).](https://arxiv.org/abs/2508.10880) | [PDF 全文](../../readings/papers/06-safety/2508.10880-privacy-risks.pdf) |
| 主阅读 | [Li. "Agentic LLMs as Powerful Deanonymizers." arXiv (2026).](https://arxiv.org/abs/2601.05918) | [PDF 全文](../../readings/papers/06-safety/2601.05918-deanonymizers.pdf) |
| 补充 | [Wen et al. "Contextualized Privacy Defense for LLM Agents." arXiv (2026).](https://arxiv.org/abs/2603.02983) | [PDF 全文](../../readings/papers/06-safety/2603.02983-contextualized-privacy-defense.pdf) |
| 补充 | [OpenAI. "Understanding Prompt Injections: A Frontier Security Challenge." (2025).](https://openai.com/index/prompt-injections/) | HTTP 403，未获取正文（旧占位不计全文） |
| 补充 | [Anthropic. "Anthropic's Responsible Scaling Policy." (2023).](https://www.anthropic.com/news/anthropics-responsible-scaling-policy) | [已有正文／入口内容](../../readings/blogs/w8-anthropic-responsible-scaling-policy.md) |

## W10 · Mon Nov 23 · No Class — Thanksgiving Recess



讲义：当前快照未列出。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| — | 当前未列出 readings | 不从旧课表补造 |

## W10 · Wed Nov 25 · No Class — Thanksgiving Recess



讲义：当前快照未列出。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| — | 当前未列出 readings | 不从旧课表补造 |

## W11 · Mon Nov 30 · Coding & Software Agents

How coding agents work end to end: the SWE-agent, Claude Code, and OpenHands architectures, scaffolds as design decisions, SWE-bench and the 4-tuple framework in practice, and the future of software development with agents.

模块：Coding Agents & Proactive Agents。

讲义：当前快照未列出。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Yang et al. "SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering." NeurIPS (2024).](https://arxiv.org/abs/2405.15793) | [PDF 全文](../../readings/papers/07-applications/02-coding-agents/2405.15793-swe-agent.pdf) |
| 主阅读 | [Wang et al. "OpenHands: An Open Platform for AI Software Developers." ICLR (2025).](https://arxiv.org/abs/2407.16741) | [PDF 全文](../../readings/papers/03-building-agents/2407.16741-openhands.pdf) |
| 补充 | [Anthropic. "Claude Code: Best Practices for Agentic Coding." (2025).](https://www.anthropic.com/engineering/claude-code-best-practices) | [已有正文／入口内容](../../readings/blogs/w9-anthropic-claude-code-best-practices.md) |
| 补充 | [Young. "Effective Harnesses for Long-Running Agents." Anthropic (2025).](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | [已有正文／入口内容](../../readings/blogs/w9-anthropic-effective-harnesses.md) |

## W11 · Wed Dec 2 · Proactive Agents

From reactive to proactive agents: General User Models (GUM), Next Action Prediction, open-source proactive personal agents, privacy and trust implications, and when agents should initiate vs. wait (mixed initiative).

模块：Coding Agents & Proactive Agents。

讲义：当前快照未列出。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| 主阅读 | [Shaikh et al. "Creating General User Models from Computer Use." UIST (2025).](https://arxiv.org/abs/2505.10831) | [PDF 全文](../../readings/papers/07-applications/04-proactive-agents/2505.10831-general-user-models.pdf) |
| 补充 | [Shaikh et al. "Learning Next Action Predictors from Human-Computer Interaction." arXiv (2026).](https://arxiv.org/abs/2603.05923) | [PDF 全文](../../readings/papers/07-applications/04-proactive-agents/2603.05923-next-action-predictors.pdf) |
| 补充 | [Steinberger. "OpenClaw: Open-source proactive AI agent." (2025).](https://github.com/openclaw/openclaw) | 官方代码仓入口；本轮不镜像整仓 |

## W— · Finals Week (Dec 7–11) · Final Project Demo Day

Held during the end-quarter examination period. Exact time and location TBA.

模块：Open Problems & Final Demos。

讲义：当前快照未列出。

| 类型 | 原始 reading | 本地状态／内容 |
|---|---|---|
| — | 当前未列出 readings | 不从旧课表补造 |
