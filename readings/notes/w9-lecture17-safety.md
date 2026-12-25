# L17 Safety and Risks

采集日期：2026-11-28。来源为 [lecture17.pdf](../../slides/lecture17.pdf)，64 页。课程行是 2026-11-18 的 **Agent Safety & Guardrails**。

## 讲义结构

1. Agent 为什么改变风险面。输出会被执行，检索内容和工具结果可能改变行为，长轨迹会累积错误，目标可能被非预期地追求。
2. 自然失效。讲义用错误报告、过度声称、隐私规范违反和错误行动说明任务完成、事实正确与实际行为之间的差距。
3. 攻击。覆盖直接和间接 Prompt Injection、网页和视觉注入、工具结果注入、知识库投毒，以及工具权限和外部副作用。
4. 滥用、错位和串谋。覆盖恶意使用、内部人行为、多 Agent 协作中的目标偏移和通信约束下的串谋。
5. 设计防御。包括 Action-Selector、Plan-Then-Execute、Dual LLM，以及 CaMeL 将规划和不可信数据处理分开的组合。
6. 评测与监控。使用威胁建模、模拟环境、红队攻击、安全监控和部署期审计发现风险。

## 与现有 readings 的对应

- [PrivacyLens](../papers/06-safety/2409.00138-privacylens.pdf) 对应隐私规范在实际行动中的违反。
- [Searching for Privacy Risks in LLM Agents via Simulation](../papers/06-safety/2508.10880-privacy-risks.pdf) 对应部署前的模拟发现。
- [Agentic LLMs as Powerful Deanonymizers](../papers/06-safety/2601.05918-deanonymizers.pdf) 对应工具和检索能力带来的去匿名化风险。
- [Contextualized Privacy Defense](../papers/06-safety/2603.02983-contextualized-privacy-defense.pdf) 对应小型专门模型提供隐私防护建议。
- [Understanding Prompt Injections](../blogs/w8-openai-prompt-injections.md) 与 [Responsible Scaling Policy](../blogs/w8-anthropic-responsible-scaling-policy.md) 是课表中的工程材料。

## 讲义引用的额外工作

2026-12-20 交叉核对后，讲义中识别出的 17 篇 arXiv 引用都已保存为本地 PDF。L1 / L2 还有 1 篇新发现的 DataComp-LM 引用也已落盘。L2 的 Nemotron-CC-Math、L4 的 What Are Tools Anyway 原已在库。完整清单、文件指纹和覆盖结论见 [Slides 内联引用覆盖审计](slides-inline-citations-audit-2026-12-20.md)。

本讲补齐的引用包括 AgentDojo、CaMeL、EIA、PoisonedRAG、R-Judge、AgentHarm、间接 Prompt Injection、multi-turn failure、adaptive attacks、Agent Collusion 和 reasoning monitor。METR 的 OpenAI / Hugging Face 调查与 Anthropic 的 Agentic Misalignment 文章已保存为本地阅读笔记。Shostack 的 *Threat Modeling: Designing for Security* 是书籍引用，没有复制整本书。

课表 required/additional readings 与 slide 内引用是两类来源。讲义中的案例和数字是授课材料所述，引用论文中的实验细节应以原文为准。
