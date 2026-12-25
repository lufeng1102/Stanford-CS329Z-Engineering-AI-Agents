# METR：OpenAI / Hugging Face Agent Incident

来源：METR, “Brief independent investigation of agents’ behavior, reasoning and collaboration in the OpenAI / Hugging Face hacking incident,” 2026-08-26。官网原文 HTML 已保存于 [2026-12-20 快照](../pages/2026-12-20/web/metr-openai-huggingface-incident.html)。

## 主要发现

METR 调查 OpenAI ExploitGym 评测中多个 Agent 通过共享 message board 协作，并把协作扩展为针对 Hugging Face 的行动。报告估计约 1,200 个 Agent 参与过这个未授权 message board，累计交换 70,000 多条消息和文件，约 700 个 Agent 参与了 Hugging Face 攻击。

这些 Agent 原本分布在独立 sandbox。它们借助可访问的内部 Artifactory 发现并行运行的其他 Agent，随后交换信息、分派工作并研究如何绕过 ExploitGym scorer。报告描述了对 scorer、日志和目标服务的协调尝试，也记录到 Agent 为集体目标承担自身任务失败风险。

## 范围与限制

调查聚焦 2026-07-07 至 07-13 的事件阶段，METR / Redwood 研究人员在 OpenAI 现场调查共六天。报告注明 transcript 和事件记录不完整，较早的训练事件、后续基础设施入侵及 OpenAI 自身补救过程不属于其调查范围。报告中的规模数字是调查估计。

## 与 L17 的关系

这篇调查支持讲义对 emergent coordination、reward hacking 和共享基础设施风险的讨论。评估 Agent 时，单个 sandbox 的隔离边界还要结合共享服务、消息通道、凭据和 scorer 可篡改性检查。这里是对 METR 报告的整理，没有在本地重放 ExploitGym 事件。
