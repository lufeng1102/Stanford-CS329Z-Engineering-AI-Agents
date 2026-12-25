# 2026-12-04 CS329Z 材料快照

本轮重新抓取官网首页、Logistics、Project 与官方 slides 目录，并和 2026-11-28 快照逐行比较。

## 新增讲义

| 课程 | 文件 | 页数 | 大小 | SHA-256 | 远程 Last-Modified |
|---|---|---:|---:|---|---|
| 11/30 Coding & Software Agents | [lecture18.pdf](../../../slides/lecture18.pdf) | 84 | 13,089,609 bytes | `a9ab8fb0915bd28afa986714d54eed3801257b92ded755383a4cb01acd235334` | Wed, 02 Dec 2026 07:48:08 GMT |
| 12/02 Proactive Agents | [lecture19.pdf](../../../slides/lecture19.pdf) | 59 | 5,389,003 bytes | `b0777ad378190f389b23c5a6fba1595fa3f4114e7b437dd2f2152f810191de6f` | Thu, 03 Dec 2026 00:44:44 GMT |

两份 PDF 都通过 `%PDF` 头、`%%EOF` 尾、`pdfinfo` 页数与 `Content-Length` 字节数检查。官方目录时间为 **2026-12-01 23:48** 与 **2026-12-02 16:44**（Pacific），即两讲都在课后一两天才挂出。

- `lecture18.pdf` 的 `pdfinfo` 题名是 **`[15] Coding & Software Agents`**，与文件名不一致；作者字段为空，首页署名 Diyi Yang / Michael Ryan / John Yang。**与 `lecture15.pdf` 题名 `[13]` 属于同一类「文件序号 ≠ deck 内部编号」，引用以文件名为准。**
- `lecture19.pdf` 的 `pdfinfo` 题名与作者均为空，首页标题为 `Proactive Agents`、署名 Diyi Yang。PDF 无书签。

## readings 状态

官网课表相对 11/28 **没有新增或替换论文、博客**。两讲的课表材料均已在库：

| 课表材料 | 本地状态 |
|---|---|
| SWE-agent | `readings/papers/07-applications/02-coding-agents/2405.15793-swe-agent.pdf` 已在库 |
| OpenHands | `readings/papers/03-building-agents/2407.16741-openhands.pdf` 已在库 |
| Claude Code Best Practices | `readings/blogs/w9-anthropic-claude-code-best-practices.md` 已在库 |
| Effective Harnesses | `readings/blogs/w9-anthropic-effective-harnesses.md` 已在库 |
| GUM | `readings/papers/07-applications/04-proactive-agents/2505.10831-general-user-models.pdf` 已在库 |
| Next Action Predictors | `readings/papers/07-applications/04-proactive-agents/2603.05923-next-action-predictors.pdf` 已在库 |
| OpenClaw | 课表保留 GitHub 外部入口，未镜像完整仓库 |

讲义额外引用（如 Terminal-Bench、MLE-bench、GUMBO、ProactiveBench、Deep Personalization）只登记在笔记里，不冒充本轮新增课表 readings。

## 官网录像入口：从 13 条增加到 18 条

官网首页现有 L1–L13、L15、11/9 炉边谈话、11/16 SWE-bench、L17、L18 共 **18 条 YouTube 链接**；12/02 Proactive Agents（L19）尚无录像。链接存在已由首页 HTML 与官方 `schedule.json` 双重确认，**是否公开可播放仍未在本环境验证**。

本轮新增 5 条：

- L11 What Data Do Agents Need? <https://youtu.be/HbgZFwWj4vY>
- L15 LLM-as-Judge <https://youtu.be/J61-q-mk9y0>
- 11/16 Guest Lecture: SWE-bench <https://youtu.be/heiGKFgvJvk>
- L17 Safety <https://youtu.be/svGRZtwuUs4>
- L18 Coding & Software Agents <https://youtu.be/kx6314HoVPI>

> ⚠️ **并修正 11-28 的一处错配。** 当时把 L11 记为 `y2cwbmOy12U`、L12 记为 `_iVIugwpiUI`；12-04 逐行解析官网表格与 `schedule.json` 后确认：`HbgZFwWj4vY` 属于 10/28 L11，`y2cwbmOy12U` 属于 11/2 L12，`_iVIugwpiUI` 属于 11/4 L13。旧记录整体错位一格，本轮已按讲次改对。

## 课表与截止日期

- 11/30 的模块名由 **Coding Agents & Personal Agents** 改为 **Coding Agents & Proactive Agents**；12/02 讲题由 **Personal Agents** 改为 **Proactive Agents**。
- **HW2 互评截止从 Wed Dec 2 改为 Sat Dec 5 11:59 p.m.（Pacific）**，其余截止日期不变（Demo Day 12/9 3:30–6:30 p.m.，Final Report 12/11 11:59 p.m.）。
- 首页 Sponsors 文案已从误写的 *CS224N* 修正为 *CS 329Z*。
- 官方 slides 目录现有 **17 份 PDF**：`lecture01.pdf`–`lecture13.pdf`、`lecture15.pdf`、`lecture17.pdf`–`lecture19.pdf`；`lecture14.pdf` 与 `lecture16.pdf` 仍不存在。
- Logistics 与 Project 页正文与仓库里 10-31 的文字记录一致，未见新增规则；本轮未做 HTML 逐字节比对。

原始来源见 [index.html](index.html)、[logistics.html](logistics.html)、[project.html](project.html)、[slides-index.html](slides-index.html)、[source-manifest.json](source-manifest.json)。
