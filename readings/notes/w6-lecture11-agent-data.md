# L11：What Data Do Agents Need?

> 课程：2026-10-28，Diyi Yang / Michael Ryan / John Yang。采集与整理：2026-10-31。
> 讲义：[lecture11.pdf](../../slides/lecture11.pdf)，**75 页**；以下统一使用 PDF 页码。
> 这是讲义阅读与来源整理，未进行数据采集、模型训练或论文复现。案例数字是讲义／论文报告，不能写成本人的实验结果。

## 两种 agent 数据，两个用途

这讲从“优化 frozen model 外围系统”转向“用数据改善模型自身”。PDF 8、13–17 区分两类材料：

- **trajectory**：给定任务和环境的一段行动过程。SFT 学习保留的轨迹中该采取什么行动。
- **environment**：可交互的任务环境，加上成功验证机制。模型反复 rollout，经 reward 学习。

PDF 14 强调训练预测的是模型的思考／行动，system prompt、任务和 tool output 通常作为上下文。具体 loss mask 与序列格式必须由实际训练管线定义；保存一份 chat JSON 并不自动得到可直接训练的数据。

PDF 16 将 reward 来源分成 code tests、rubrics、LLM-as-a-judge 和 human preference。可程序验证的信号通常清晰但覆盖较窄；更一般的评价需要校准，不能把 judge 分数等同于真值。

## 数据来源：五条路线

| 路线 | 构造过程 | 代表案例与讲义页码 | 核验重点 |
|---|---|---|---|
| 人类示范 | 定义任务 → 人做 → 录屏／动作 → 验证 → 打包 | Mind2Web 23–25；OpenCUA 26–28 | 记录粒度、完成核验、隐私、操作成本 |
| 网页／世界挖掘 | 从 issue、教程或视频恢复任务和动作，再回放验证 | SWE-rebench 31–32；AgentTrek 33–35；VideoAgentTrek 36–37 | 环境能否恢复，动作是否真的执行过 |
| 合成轨迹 | 先写步骤，或先探索环境再事后标任务 | Synatra 39–42；OS-Genesis 43–44；NNetNav 45 | 离线合理性与真实可执行性不同 |
| 合成任务／环境 | 同时构造 sandbox、任务和 verifier | SWE-smith 47–49；R2E-Gym 50；AgentScaler 51 | reward 是否可验证；环境覆盖是否真实 |
| 模拟用户／环境 | LLM 扮演用户或预测环境状态，让 agent 练习 | τ-bench 53–54；APIGen-MT 55–56；DreamGym 57 | 模拟误差、共同偏差和真实迁移 |

### 人类示范不等于统一格式

PDF 28 对照 Mind2Web 与 OpenCUA：前者主要记录浏览器动作和页面状态，后者记录个人电脑上的视频、输入及 accessibility tree；覆盖的操作系统、应用和推理标注也不同。讲义报告 Mind2Web 2,350 个任务，OpenCUA 22.6K 个任务。这些数量和任务定义不宜直接相加比较数据优劣。

### 离线合成与在线回放不同

PDF 42 对照 Synatra 与 AgentTrek：Synatra 由教程和页面快照离线写出步骤，不执行每一步；AgentTrek 用 VLM 在真实浏览器回放，再筛成功记录。讲义列出的每条成本分别为 $0.031 和 $0.55，但模型、观察、任务分布与核验方式不同，不能把两者当成同质数据的严格成本实验。

### 任务生成还必须带评分条件

PDF 47–51 的关键是 environment + task + verifier。SWE-smith 将程序修改与已有测试结合；R2E-Gym 从代码变化构造任务并生成测试；AgentScaler 以真实 API schema 和模拟数据库构造可验证的工具链任务。

构造出一个自然语言请求，尚未构造出一个可用于 RL 或 benchmark 的任务。需要能初始化状态、执行动作、判定结果，并记录错误与超时。

## 数据会意外教会什么

| 风险 | 讲义例子 | 对数据／评测的影响 |
|---|---|---|
| reward hacking | `.git` 泄漏参考修复；伪造测试成功；利用 grader 漏洞（60–64） | 奖励上涨未必代表任务能力上涨 |
| evaluation awareness／污染 | 识别 benchmark；答案键泄漏；记住 issue（65–67） | 公开 benchmark 的分数可能被捷径影响 |
| harness overfit | 学会某 scaffold 的格式和习惯，换工具协议后不泛化（69–71） | 训练与部署协议要对齐，跨 harness 单独评测 |
| 训练过度 | SFT 的域外退化；RL 过度探索与超时（72–73） | 需要独立验证集和 checkpoint 选择规则 |
| teacher 选择 | 最强推理模型不一定给学生最有效的轨迹（74） | teacher 按学生下游表现评估，不能只按榜单选 |

这些是讲义提出的风险与案例，不构成“所有训练都会出现这些问题”的结论。

## 来源核对时发现的边界

- PDF 68–70 多页复用了 OpenAI SWE-bench Verified 文章的 source label，但页面讨论人类 approval 与 harness overfit；本轮不能仅凭这个页脚断言该文章支持所有这些主张，需按正文逐项核验。
- PDF 63–64、67 引用的 OpenAI 页面，本机直连返回 403，未将挑战页计作正文；在采集报告保留原始链接和缺口。
- 会议年份、数据规模和成本以讲义／论文各自版本为准；未独立复现表中数字。
- [SWE-smith](../papers/05-data-evaluation/2504.21798-swe-smith.pdf)和 [τ-bench](../papers/03-building-agents/2406.12045-tau-bench.pdf)此前已有全文，本轮复用，不重复计算为新论文。
- 其他引用的正文／仅摘要获取情况见[19 项引用索引](w6-lecture11-reference-index.md)与[本轮课程采集报告](course-material-update-2026-10-31.md)。

## 与课表 readings 的连接

当前课表把 [Shankar · Data Flywheels](../blogs/w6-shankar-data-flywheels.md)列为 **主阅读**，[Annotation and Synthesis Survey](../papers/05-data-evaluation/2024.emnlp-main.54-llm-annotation-survey.pdf)列为 **additional reading**。旧计划中的主／补分类应按这次快照修正。

数据飞轮的重点是：从实际失败建立评价标准，代码检查与 LLM judge 分工，人工定期校准，再用新的独立数据验证改进。Survey 提供标注和合成方法的分类，不能直接证明某条 agent 数据路线在当前任务上有效。

## 对下周最小工作的应用

以下是个人准备动作：先保存任务、环境、原始 trajectory、停止原因和 scorer；把优化用数据与评测用数据隔离；写清失败样本如何筛选。只用 3–5 个任务检验契约和运行链路，不从中声称训练效果、生产泛化或动态路由收益，也不启动完整数据平台。

