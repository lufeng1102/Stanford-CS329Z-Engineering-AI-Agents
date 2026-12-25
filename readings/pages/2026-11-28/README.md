# 2026-11-28 CS329Z 材料快照

本轮重新抓取官网首页和 slides 目录，并和 2026-11-16 快照比较。

## 新增讲义

| 课程 | 文件 | 页数 | 大小 | SHA-256 |
|---|---|---:|---:|---|
| 11/18 Safety | [lecture17.pdf](../../../slides/lecture17.pdf) | 64 | 6,196,614 bytes | `ac04e7032abd2ba9b0393eb179e83154545dffaa3106bdd21667f74c1be974ad` |

PDF 已通过 `%PDF` 头、`%%EOF` 尾、`pdfinfo` 页数和文件大小检查。官网 `Last-Modified` 为 2026-11-20 05:45:10 GMT。讲义题名字段为空，作者为 Diyi Yang，正文标题为 **Safety and Risks**。

讲义分为六段，风险为何因 Agent 改变、自然失效、Prompt Injection 与工具安全、滥用／错位／串谋、设计防御和开放问题。详细内容索引见 [L17 Safety 笔记](../../notes/w9-lecture17-safety.md)。

## readings 状态

官网课表相对 11/16 **没有新增或替换论文、博客**。11/18 Safety 的四篇论文和两个工程材料均已在本地。

| 课表材料 | 本地状态 |
|---|---|
| PrivacyLens | `readings/papers/06-safety/2409.00138-privacylens.pdf` 已在库 |
| Searching for Privacy Risks in LLM Agents via Simulation | `readings/papers/06-safety/2508.10880-privacy-risks.pdf` 已在库 |
| Agentic LLMs as Powerful Deanonymizers | `readings/papers/06-safety/2601.05918-deanonymizers.pdf` 已在库 |
| Contextualized Privacy Defense | `readings/papers/06-safety/2603.02983-contextualized-privacy-defense.pdf` 已在库 |
| OpenAI Understanding Prompt Injections | `readings/blogs/w8-openai-prompt-injections.md` 已保存为页面占位与访问记录 |
| Anthropic Responsible Scaling Policy | `readings/blogs/w8-anthropic-responsible-scaling-policy.md` 已在库 |
| SWE-agent、OpenHands、Claude Code、Effective Harnesses | 11/30 课表材料均已在库 |
| GUM、Next Action Predictors | 12/2 课表论文均已在库 |
| OpenClaw | 课表保留 GitHub 外部入口，未镜像完整仓库 |

## 官网新增录像入口

相对 11/16，官网新增 L8、L9、L10、L11、L12 和 11/9 Andrew Ng 炉边谈话的 YouTube 链接。链接存在已得到官网 HTML 确认，是否公开可播放仍未在本环境验证。

- L8 <https://youtu.be/TlX_ft_PQIM>
- L9 <https://youtu.be/e_m99aR7_3Q>
- L10 <https://youtu.be/7GW-9ug2nvw>
- L11 <https://youtu.be/y2cwbmOy12U>
- L12 <https://youtu.be/_iVIugwpiUI>
- 11/9 Andrew Ng <https://youtu.be/aDHf1r6ZZRA>

## 目录与截止日期

官方 slides 目录现在包含 `lecture01.pdf`–`lecture13.pdf`、`lecture15.pdf` 和 `lecture17.pdf`。`lecture14.pdf` 与 `lecture16.pdf` 仍不存在。11/30 Coding Agents、12/2 Personal Agents 的课表与 readings 未变化。HW2 互评、Demo Day 和 Final Report 的日期未变化。

原始来源见 [index.html](index.html)、[source-manifest.json](source-manifest.json)。
