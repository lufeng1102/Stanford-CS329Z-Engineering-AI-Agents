# Slides 内联引用覆盖审计

审计日期：2026-12-20。范围是本地 lecture PDF 可提取的 arXiv 编号，以及官网课表 readings 的链接覆盖。课程课表 required / additional 与讲义页内 image credit / case reference 分开核对。

## 当前课程材料

- 官网 slide 目录为 L1–L13、L15、L17–L19，共 17 份。与本地 `slides/` 文件名集合一致，没有新 PDF。
- 官网课表有 38 个唯一 arXiv reading ID，38 个都匹配本地 PDF。课表的非 arXiv 博客／工程阅读 URL 均能在本地材料中找到对应页面或访问记录。
- 官网当前列出 19 个 Video 链接，与 12/13 已记录集合相同。链接存在不代表已验证可播放。
- 截至本轮，官网讲座／readings 行没有新增论文或博客。Project 页本轮 TLS 握手超时，项目作业内容仍以 12/04 快照为最近可用本地依据。

## Slides 引用补齐

先扫描四份含明确 arXiv 引用的讲义。L1、L2、L4、L17 的正文引用现都能对应本地 PDF。L2 的 Nemotron-CC-Math 与 L4 的 What Are Tools 原已存在，本轮新增 18 篇论文 PDF。随后用 `pdftotext` 扫描全部 17 份讲义，又检出 11 个只出现在 Image Credit 页脚的额外 arXiv 来源。本轮也将这 11 篇下载归档，使所有可提取的 74 个唯一 arXiv ID 均有本地 PDF。完整来源、页数、字节数与 SHA-256 见 [2026-12-20 来源清单](../pages/2026-12-20/source-manifest.json)。

| Lecture | 讲义引用 | 本地材料 |
|---|---|---|
| L1 | Attacking Vision-Language Computer Agents via Pop-ups, arXiv:2411.02391 | [PDF](../papers/06-safety/2411.02391-vl-agent-popups.pdf) |
| L2 | DataComp-LM, arXiv:2406.11794 | [PDF](../papers/01-foundations-llms/2406.11794-datacomp-lm.pdf) |
| L2 | Nemotron-CC-Math, arXiv:2508.15096 | 已在 [PDF](../papers/01-foundations-llms/2508.15096-nemotron-cc-math.pdf) |
| L4 | What Are Tools Anyway?, arXiv:2403.15452 | 已在 [PDF](../papers/03-building-agents/2403.15452-what-are-tools-anyway.pdf) |
| L17 | R-Judge, Generative AI Misuse, AgentDojo, EIA, PoisonedRAG, AgentHarm | 见下方 L17 引文汇总 |
| L17 | How Do AI Agents Do Human Work?, overclaiming, multi-turn conversation, adaptive attacks, collusion, monitoring reasoning, prompt-injection defenses | 见下方 L17 引文汇总 |

L17 页内可定位的 arXiv 引用现在共 17 篇：

| arXiv ID | 讲义工作 | 本地 PDF |
|---|---|---|
| 2302.12173 | Not what you’ve signed up for: indirect prompt injection | [PDF](../papers/06-safety/2302.12173-indirect-prompt-injection.pdf) |
| 2309.15817 | Identifying the Risks of LM Agents with an LM-Emulated Sandbox | [PDF](../papers/06-safety/2309.15817-lm-emulated-agent-sandbox.pdf) |
| 2401.10019 | R-Judge | [PDF](../papers/06-safety/2401.10019-r-judge.pdf) |
| 2402.07867 | PoisonedRAG | [PDF](../papers/02-rag/2402.07867-poisonedrag.pdf) |
| 2406.13352 | AgentDojo | [PDF](../papers/06-safety/2406.13352-agentdojo.pdf) |
| 2406.13843 | Generative AI Misuse | [PDF](../papers/06-safety/2406.13843-generative-ai-misuse-taxonomy.pdf) |
| 2409.11295 | EIA | [PDF](../papers/06-safety/2409.11295-eia-environment-injection.pdf) |
| 2410.09024 | AgentHarm, matching the slide’s “Do Agents Comply with Harmful Requests?” section and Andriushchenko et al. attribution | [PDF](../papers/06-safety/2410.09024-agentharm.pdf) |
| 2411.02391 | Attacking Vision-Language Computer Agents via Pop-ups | [PDF](../papers/06-safety/2411.02391-vl-agent-popups.pdf) |
| 2503.11926 | Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation | [PDF](../papers/06-safety/2503.11926-monitoring-reasoning-misbehavior.pdf) |
| 2503.18813 | Defeating Prompt Injections by Design / CaMeL | [PDF](../papers/06-safety/2503.18813-camel-prompt-injection-defense.pdf) |
| 2505.06120 | LLMs Get Lost in Multi-Turn Conversation | [PDF](../papers/06-safety/2505.06120-multiturn-conversation.pdf) |
| 2506.08837 | Design Patterns for Securing LLM Agents against Prompt Injections | [PDF](../papers/06-safety/2506.08837-prompt-injection-defense-patterns.pdf) |
| 2510.09023 | The Attacker Moves Second: stronger adaptive attacks against jailbreak and prompt-injection defenses | [PDF](../papers/06-safety/2510.09023-adaptive-jailbreak-attacks.pdf) |
| 2510.22780 | How Do AI Agents Do Human Work? | [PDF](../papers/07-applications/05-general-agent-benchmarks/2510.22780-ai-agents-human-workflows.pdf) |
| 2609.20812 | Quantifying Overclaiming Propensity in Frontier LLM Agents | [PDF](../papers/06-safety/2609.20812-overclaiming-propensity.pdf) |
| 2609.24967 | Emergent Collusion in Long-Horizon LLM Agent Interaction | [PDF](../papers/06-safety/2609.24967-emergent-agent-collusion.pdf) |

## Web 与书籍引用

- L17 的 METR OpenAI / Hugging Face incident 页面已保存并整理成 [本地阅读笔记](../blogs/w9-metr-openai-huggingface-incident.md)。原始网页在 [快照目录](../pages/2026-12-20/web/metr-openai-huggingface-incident.html)。
- Anthropic “Agentic misalignment: LLMs as insider threats” 页面已保存并整理成 [本地阅读笔记](../blogs/w9-anthropic-agentic-misalignment.md)。原始网页在 [快照目录](../pages/2026-12-20/web/anthropic-agentic-misalignment.html)。
- Adam Shostack 的 *Threat Modeling: Designing for Security* 是书籍引用，没有复制书本 PDF。讲义中的 “Do Agents Comply with Harmful Requests?” 对应 AgentHarm 的归属根据题名和 Andriushchenko et al. 标注核对。
- YouTube 链接没有在这次文件审计中做播放测试。

## 全部讲义扫描的额外页脚来源

这些编号来自 L8、L9 的图片来源页脚。它们是确实存在的 arXiv 论文，不属于官网课表的 required / additional reading 清单，但为完整保留讲义引用，本轮已归档 PDF。这里记录来源和覆盖状态，不代表这些论文都是课程要求的阅读材料。

| arXiv ID | 论文 | 讲义位置／主题 |
|---|---|---|
| 2005.14165 | Language Models are Few-Shot Learners | L9 few-shot prompting · [PDF](../papers/01-foundations-llms/2005.14165-gpt3-few-shot-learners.pdf) |
| 2203.14465 | STaR: Bootstrapping Reasoning With Reasoning | L9 bootstrapped reasoning · [PDF](../papers/01-foundations-llms/2203.14465-star-bootstrapping-reasoning.pdf) |
| 2309.03409 | Large Language Models as Optimizers | L9 prompt optimization · [PDF](../papers/04-multi-agent-optimization/2309.03409-llms-as-optimizers.pdf) |
| 2310.05915 | FireAct: Toward Language Agent Fine-tuning | L9 agent fine-tuning · [PDF](../papers/03-building-agents/2310.05915-fireact-agent-finetuning.pdf) |
| 2406.07496 | TextGrad: Automatic “Differentiation” via Text | L9 optimization · [PDF](../papers/04-multi-agent-optimization/2406.07496-textgrad.pdf) |
| 2410.17127 | PAPILLON: Privacy Preservation from Internet-based and Local Language Model Ensembles | L9 privacy · [PDF](../papers/06-safety/2410.17127-papillon-privacy-preservation.pdf) |
| 2501.12948 | DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning | L9 reasoning / RL · [PDF](../papers/01-foundations-llms/2501.12948-deepseek-r1.pdf) |
| 2505.22954 | Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents | L9 self-improving agents · [PDF](../papers/07-applications/04-proactive-agents/2505.22954-darwin-godel-machine.pdf) |
| 2510.01171 | Verbalized Sampling: How to Mitigate Mode Collapse and Unlock LLM Diversity | L8 diversity · [PDF](../papers/01-foundations-llms/2510.01171-verbalized-sampling.pdf) |
| 2510.22954 | Artificial Hivemind: The Open-Ended Homogeneity of Language Models (and Beyond) | L8 model homogeneity · [PDF](../papers/05-data-evaluation/2510.22954-artificial-hivemind.pdf) |
| 2606.24855 | OpenThoughts-Agent: Data Recipes for Agentic Models | L9 agent training data · [PDF](../papers/01-foundations-llms/2606.24855-openthoughts-agent.pdf) |

## 尚未补齐的非 arXiv 书目

L15（`lecture15.pdf`，LLM-as-Judge）还引用 11 篇未镜像论文，原始缺口表与页码在 [L15 论文索引](w8-data-evaluation-paper-index.md)。其中一些课表／其他讲义里已有重合项目，需按 DOI、题名和本地文件逐篇去重；其余尚未下载。本轮扫描 arXiv ID 的 74/74 覆盖结论只针对可从讲义提取的编号，不能代表 L15 这组无编号书目已齐。

此外，L12 讲义中的 CWM、EEF、Orchard 等材料在现有笔记里仍标为未落盘；它们不是本轮 arXiv 编号扫描的对象。L19 的 Horvitz 1999、Conant & Ashby 1970 与 Card / Moran / Newell 1983 也保留原先的闭源或书籍状态。以上均是已知的 slides 引用／案例材料缺口。
