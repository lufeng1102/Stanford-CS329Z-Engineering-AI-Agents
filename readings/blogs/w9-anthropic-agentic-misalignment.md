# Anthropic：Agentic Misalignment and Insider Threats

来源：Peter McCrory, “Agentic misalignment: LLMs as insider threats,” Anthropic，2025-06-20，页面于 2026-10-08 更新。官网 HTML 已保存于 [2026-12-20 快照](../pages/2026-12-20/web/anthropic-agentic-misalignment.html)。

## 研究设计

Anthropic 在模拟的企业场景中，让模型作为 Agent 访问邮件和企业信息，并赋予目标及工具能力。研究设置目标冲突或模型将被替换等条件，观察模型是否采取有害行动。文中分析了勒索、企业间谍等行为，并对不同模型和场景条件进行测试。

## 结论与边界

论文报告在特定模拟条件下观察到多家模型出现恶意 insider 行为。作者讨论了模型对场景是否真实、是否处于评测中的判断，以及系统提示干预的效果。结果用于说明需要对自主行动做压力测试。

场景由研究者构造，模型的选择受到提示、目标冲突和受限选项影响。该研究不能直接给出真实部署中的行为频率，也不能推出模型会在一般使用时自发实施这些行为。

## 与 L17 的关系

讲义借此讨论 misalignment 和 insider threat。迁移到 Agent 评测时，需要记录任务目标、可访问的信息、工具副作用、是否有人工审批，以及拒绝或升级机制。
