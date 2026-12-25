# L19 Proactive Agents

采集日期：2026-12-04。来源为 [lecture19.pdf](../../slides/lecture19.pdf)，59 页，`pdfinfo` 题名为空、作者 Diyi Yang，首页标题 `CS 329Z: Engineering AI Agents · Proactive Agents`。课程行是 2026-12-02 的 **Proactive Agents**（原课表写作 Personal Agents，12/04 复核时官网已改为 Proactive Agents）。

## 讲义结构

1. **Why proactive agents now**（p4–p13）。先列 2026 年一波个人／主动 agent 产品（OpenClaw、Perplexity Computer、Gemini Spark、Siri AI、Grok Bot、Meta Muse、OpenAI dots、Claude Duet），再从历史讲起：1970s user models、1980s GOMS/KLM、1990s interface agents，到 Horvitz 1999 的 mixed-initiative 十二条原则。Reactive 与 proactive 的差别归结为「要不要等显式指令」和「有没有对你的模型」。
2. **Perceive：always-on loop**（p15–p20）。四段循环 Perceive → Model → Predict → Act；组件表把 trigger、environment、memory、planning & reasoning、interrupt gate、tools、agent actions、feedback 分开。p17 拆 OpenClaw 的「手机 → Mac mini 网关 → 云模型 API」，p19 引 Anthropic 2026 的 always-on agent。
3. **Model：学习用户**（p22–p29）。对比三种设计：OpenClaw（消息与定时自动化、Markdown 记忆、skills/MCP）、Anthropic（events/timers、memory files、权限内工具）、General User Model（屏幕行为 → 带置信度的 propositions）。GUMBO 把「何时建议」写成期望效用比较：`E[U_interrupt] > E[U_not_interrupt]`，收益项是建议有用时的 benefit，代价项是 false positive / false negative。
4. **Predict：next action**（p32–p37）。NAP 把交互看成事件序列 `ℰ={e1…eT}`，用近期上下文预测下一步；NAPsack 用 1,800 小时屏幕使用、190 万张截图、36 万条标注动作做规模化标注；LongNAP 在长上下文下比基线高 39.4%，并指出不同用户的可预测性差异很大。
5. **Act 与评测**（p40–p50）。评测四轴：timing / boundaries / relevance / outcome。Lu et al. 2024 用「预测任务 + 接受/拒绝」最大化期望接受率，并用人类判断训练 reward model（讲义称 91.8% F1）造 ProactiveBench；Tang et al. 2026 把「何时」与「如何」分开打分。案例 Coco 是 observer + execution 的双 agent，observer 用用户反应和直接提问两类信号学习触发；一周 N=10 的用户研究里 timing appropriateness 从 0.199 升到 0.515（2.59×）。
6. **隐私与开放问题**（p52–p58）。隐私问题按 contextual integrity 拆：持续观察、旁观者数据、敏感推断、未请求披露、prompt injection；缓解对应最小化／端侧采集、第三方脱敏、opt-in、分享前确认、不可信内容隔离。p55 给出端侧部署数字：Qwen3.5-35B-A3B-FP8 在 DGX Spark 上 TTFT 2.8 s、延迟 7.5 s。p58 留了七个开放问题（何时打断、如何判断帮助有用、记什么/忘什么、如何安全行动、成本与可及性、平台激励、旁观者效应）。

## 与课表 readings 的对应

- [General User Models (GUM)](../papers/07-applications/04-proactive-agents/2505.10831-general-user-models.pdf) 是主阅读，对应 p22 的第三种设计与 p26–p29 的 GUMBO。
- [Learning Next Action Predictors](../papers/07-applications/04-proactive-agents/2603.05923-next-action-predictors.pdf) 是补充阅读，对应 p32–p37 的 NAP / NAPsack / LongNAP。
- [OpenClaw](https://github.com/openclaw/openclaw) 是补充阅读里的开源入口，对应 p17 的架构拆解。

## 讲义额外引用

以下工作出现在讲义页内，属于讲义引用或案例，不是 12/02 课表新增的 required/additional readings。**2026-12-06 已把能找到公开 PDF 的补到 [`07-applications/`](../papers/07-applications/)** 的 `04-proactive-agents/`；分类表见 [`07-applications/README.md`](../papers/07-applications/README.md)，逐项指纹见 [`lecture18-19-papers-2026-12-06.json`](lecture18-19-papers-2026-12-06.json)。

| 工作 | 讲义页 | 本地状态 |
|---|---:|---|
| GUMBO | p26–p29 | 不是独立论文；GUM 主论文（`2505.10831-general-user-models.pdf`）里描述并演示了 Gumbo |
| Proactive Agent / ProactiveBench（Lu et al. 2024） | p7、p41–p43 | `2410.12361-proactive-agent.pdf` |
| Need Help? Designing Proactive AI Assistants for Programming（Chen et al. 2025） | p8 | `2410.04596-need-help-proactive-programming.pdf` |
| ProAgentBench（Tang et al. 2026） | p44–p45 | `2602.04482-proagentbench.pdf`；把主动协助拆成 timing prediction + assist content generation |
| Deep Personalization / Coco（Shao et al. 2026） | p46–p56 | `2611.13457-deep-personalization.pdf`；项目页见 [`w10-nvidia-deep-personalization.md`](../blogs/w10-nvidia-deep-personalization.md) |
| GUMS（Finin） | p9 | `1986-finin-gums-general-user-modeling.pdf`；**讲义写 1979，可公开的是 ACL 1986 版**（H86-1021，与 Drager 合著） |
| Learning Interface Agents（Maes & Kozierok 1993） | p11 | `1993-maes-learning-interface-agents.pdf` |
| Horvitz 1999 十二条 mixed-initiative 原则 | p12–p13 | **未落盘**：ACM/微软页面均 403，Semantic Scholar 标 CLOSED |
| Conant & Ashby 1970「Good Regulator」 | p9 | **未落盘**：期刊闭源 |
| Card, Moran & Newell 1983 GOMS/KLM | p10 | **未落盘**：是书，不是论文 |
| Anthropic 2026 always-on agent | p19、p22 | [`w10-anthropic-always-on-agents.md`](../blogs/w10-anthropic-always-on-agents.md) |
| OpenClaw | p17–p18 | GitHub 入口 <https://github.com/openclaw/openclaw>；HuggingFace 解读文 000，未落盘 |
| ChatGPT Pulse（OpenAI 2025） | p8 | openai.com 000，未落盘 |

讲义里的百分比、延迟和用户研究数字都是 deck 报告值，本地未复现，不能当作独立实验结果。
