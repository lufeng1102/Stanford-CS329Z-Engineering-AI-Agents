# 07-applications 论文分类

2026-12-06 将当时 41 篇论文按主题分到 5 个子目录。2026-12-20 补入 L1 / L2 / L4 / L17 明确引用与 L8 / L9 image-credit 来源后，此目录现有 **43 篇**。**目录名前的编号只为排序，不代表课程周次。** 跨讲次复用的论文（SWE-bench、SWE-agent、OpenHands、GUM、NAP）跟着主用途走，不重复放多份。

| 目录 | 篇数 | 收什么 |
|---|---:|---|
| [01-code-models/](01-code-models/) | 6 | 代码表示、代码预训练模型与代码生成指标 |
| [02-coding-agents/](02-coding-agents/) | 6 | 在真实仓库/终端里工作的 coding agent 与 scaffold |
| [03-coding-benchmarks/](03-coding-benchmarks/) | 15 | 函数级、仓库级、ML 工程、安全与 bug 发现 benchmark |
| [04-proactive-agents/](04-proactive-agents/) | 9 | 主动建议、用户建模、下一步预测与评测 |
| [05-general-agent-benchmarks/](05-general-agent-benchmarks/) | 7 | 网页、OS、工具对话与具身文本环境 benchmark |

## 01-code-models（6）

| 文件 | 论文 |
|---|---|
| [1803.09473-code2vec.pdf](01-code-models/1803.09473-code2vec.pdf) | code2vec: Learning Distributed Representations of Code |
| [1802.08979-nl2bash.pdf](01-code-models/1802.08979-nl2bash.pdf) | NL2Bash: A Corpus and Semantic Parser for Natural Language Interface to the Linux OS |
| [2002.08155-codebert.pdf](01-code-models/2002.08155-codebert.pdf) | CodeBERT: A Pre-Trained Model for Programming and Natural Languages |
| [2009.10297-codebleu.pdf](01-code-models/2009.10297-codebleu.pdf) | CodeBLEU: a Method for Automatic Evaluation of Code Synthesis |
| [2109.00859-codet5.pdf](01-code-models/2109.00859-codet5.pdf) | CodeT5: Identifier-aware Unified Pre-trained Encoder-Decoder Models |
| [2103.06333-plbart.pdf](01-code-models/2103.06333-plbart.pdf) | Unified Pre-training for Program Understanding and Generation（PLBART） |

## 02-coding-agents（6）

| 文件 | 论文 |
|---|---|
| [2405.15793-swe-agent.pdf](02-coding-agents/2405.15793-swe-agent.pdf) | SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering |
| [2407.16741-openhands.pdf](02-coding-agents/2407.16741-openhands.pdf) | OpenHands: An Open Platform for AI Software Developers |
| [2404.05427-autocoderover.pdf](02-coding-agents/2404.05427-autocoderover.pdf) | AutoCodeRover: Autonomous Program Improvement |
| [2407.01489-agentless.pdf](02-coding-agents/2407.01489-agentless.pdf) | Agentless: Demystifying LLM-based Software Engineering Agents |
| [2410.20285-swe-search.pdf](02-coding-agents/2410.20285-swe-search.pdf) | SWE-Search: Enhancing Software Agents with Monte Carlo Tree Search |
| [2511.13646-live-swe-agent.pdf](02-coding-agents/2511.13646-live-swe-agent.pdf) | Live-SWE-agent: Can Software Engineering Agents Self-Evolve on the Fly? |

## 03-coding-benchmarks（15）

| 文件 | 论文 |
|---|---|
| [2102.04664-codexglue.pdf](03-coding-benchmarks/2102.04664-codexglue.pdf) | CodeXGLUE: A Machine Learning Benchmark Dataset for Code Understanding and Generation |
| [2107.03374-humaneval.pdf](03-coding-benchmarks/2107.03374-humaneval.pdf) | Evaluating Large Language Models Trained on Code（HumanEval） |
| [2105.09938-apps.pdf](03-coding-benchmarks/2105.09938-apps.pdf) | Measuring Coding Challenge Competence With APPS |
| [2306.14898-intercode.pdf](03-coding-benchmarks/2306.14898-intercode.pdf) | InterCode: Standardizing and Benchmarking Interactive Coding with Execution Feedback |
| [2310.06770-swe-bench.pdf](03-coding-benchmarks/2310.06770-swe-bench.pdf) | SWE-bench: Can Language Models Resolve Real-World GitHub Issues? |
| [2410.07095-mle-bench.pdf](03-coding-benchmarks/2410.07095-mle-bench.pdf) | MLE-bench: Evaluating Machine Learning Agents on Machine Learning Engineering |
| [2504.01848-paperbench.pdf](03-coding-benchmarks/2504.01848-paperbench.pdf) | PaperBench: Evaluating AI's Ability to Replicate AI Research |
| [2603.08640-posttrainbench.pdf](03-coding-benchmarks/2603.08640-posttrainbench.pdf) | PostTrainBench: Can LLM Agents Automate LLM Post-Training? |
| [2412.01769-commit0.pdf](03-coding-benchmarks/2412.01769-commit0.pdf) | Commit0: Library Generation from Scratch |
| [2512.12730-nl2repo-bench.pdf](03-coding-benchmarks/2512.12730-nl2repo-bench.pdf) | NL2Repo-Bench: Towards Long-Horizon Repository Generation Evaluation |
| [2605.03546-programbench.pdf](03-coding-benchmarks/2605.03546-programbench.pdf) | ProgramBench: Can Language Models Rebuild Programs From Scratch? |
| [2408.08926-cybench.pdf](03-coding-benchmarks/2408.08926-cybench.pdf) | Cybench: A Framework for Evaluating Cybersecurity Capabilities and Risks of LMs |
| [2506.02548-cybergym.pdf](03-coding-benchmarks/2506.02548-cybergym.pdf) | CyberGym: Evaluating AI Agents' Real-World Cybersecurity Capabilities at Scale |
| [2611.35250-swe-sweep.pdf](03-coding-benchmarks/2611.35250-swe-sweep.pdf) | SWE-sweep: Can Agents Autonomously Find and Fix Bugs? |
| [2610.14096-sweeper-bench.pdf](03-coding-benchmarks/2610.14096-sweeper-bench.pdf) | SWEeper-Bench: Can Agents Discover Bugs in Interactive Software? |

## 04-proactive-agents（9）

| 文件 | 论文 |
|---|---|
| [2505.10831-general-user-models.pdf](04-proactive-agents/2505.10831-general-user-models.pdf) | Creating General User Models from Computer Use（GUM，含 GUMBO） |
| [2603.05923-next-action-predictors.pdf](04-proactive-agents/2603.05923-next-action-predictors.pdf) | Learning Next Action Predictors from Human-Computer Interaction（NAP） |
| [2410.12361-proactive-agent.pdf](04-proactive-agents/2410.12361-proactive-agent.pdf) | Proactive Agent: Shifting LLM Agents from Reactive Responses to Active Assistance |
| [2410.04596-need-help-proactive-programming.pdf](04-proactive-agents/2410.04596-need-help-proactive-programming.pdf) | Need Help? Designing Proactive AI Assistants for Programming |
| [2602.04482-proagentbench.pdf](04-proactive-agents/2602.04482-proagentbench.pdf) | ProAgentBench: Evaluating LLM Agents for Proactive Assistance with Real-World Data |
| [2611.13457-deep-personalization.pdf](04-proactive-agents/2611.13457-deep-personalization.pdf) | Deep Personalization: Continuous Context Observation for Local Proactive Agents |
| [1986-finin-gums-general-user-modeling.pdf](04-proactive-agents/1986-finin-gums-general-user-modeling.pdf) | GUMS 1: A General User Modeling System（ACL 1986；讲义写 1979） |
| [1993-maes-learning-interface-agents.pdf](04-proactive-agents/1993-maes-learning-interface-agents.pdf) | Learning Interface Agents（Maes & Kozierok, AAAI 1993） |
| [2505.22954-darwin-godel-machine.pdf](04-proactive-agents/2505.22954-darwin-godel-machine.pdf) | Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents |

## 05-general-agent-benchmarks（7）

| 文件 | 论文 |
|---|---|
| [2010.03768-alfworld.pdf](05-general-agent-benchmarks/2010.03768-alfworld.pdf) | ALFWorld: Aligning Text and Embodied Environments for Interactive Learning |
| [2207.01206-webshop.pdf](05-general-agent-benchmarks/2207.01206-webshop.pdf) | WebShop: Towards Scalable Real-World Web Interaction with Grounded Language Agents |
| [2307.13854-webarena.pdf](05-general-agent-benchmarks/2307.13854-webarena.pdf) | WebArena: A Realistic Web Environment for Building Autonomous Agents |
| [2404.07972-osworld.pdf](05-general-agent-benchmarks/2404.07972-osworld.pdf) | OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments |
| [2504.12516-browsecomp.pdf](05-general-agent-benchmarks/2504.12516-browsecomp.pdf) | BrowseComp: A Simple Yet Challenging Benchmark for Browsing Agents |
| [2406.12045-tau-bench.pdf](05-general-agent-benchmarks/2406.12045-tau-bench.pdf) | τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains |
| [2510.22780-ai-agents-human-workflows.pdf](05-general-agent-benchmarks/2510.22780-ai-agents-human-workflows.pdf) | How Do AI Agents Do Human Work? |

## 说明

- 论文文件保持原名（`arXivID-slug.pdf`），移动只改目录，不改文件名。
- 重复副本仍在 `03-building-agents/`（OpenHands、tau-bench）和 `04-multi-agent-optimization/`（Terminal-Bench），那是按讲次分层的旧路径，不随本目录分类移动。
- 历史快照 `readings/pages/2026-10-31/local-before/目录.md` 保留旧平铺路径，作为当时状态的记录；当前路径以本 README 和 `readings/notes/lecture18-19-papers-2026-12-06.json` 为准。
