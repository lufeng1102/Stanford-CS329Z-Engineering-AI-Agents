# CS329Z 最新课程材料采集 · 2026-10-31

## 结果与来源

官方课表公开的 **11 份 lecture PDF 已全部在本地**。当前 **57 条 readings** 已逐项映射：43 条主阅读、14 条补充；其中 40 条论文均有本地 PDF，15 条网页有文章正文或入口内容，1 条保留代码仓入口，1 条因 HTTP 403 未获取正文。[完整逐项对照](course-readings-2026-10-31.md) · [机器可读覆盖清单](../pages/2026-10-31/reading-coverage.json)。

本轮课站首页／Logistics 直连超时，实际核对的是**官方课站源码仓库** `cs329z/cs329z.github.io` 的固定 commit `0525178b508b833fa943e688ef1f690cefdd1ce5`，提交于 **2026-10-30 00:03:27 UTC**。保存了 schedule、deadlines、Coursework、Logistics、Project 和首页模板；不把以前的 HTML 快照冒称本轮在线页面。[来源 manifest](../pages/2026-10-31/source-manifest.json)。

“有本地内容”不等于已精读或已复现实验；MCP、LangGraph、Harbor 等只采入口／概览页，未镜像所有文档子页。40 篇论文的覆盖核验也不代表对所有存量论文重新下载了最新修订版。

## 本轮新增材料

| 材料 | 实际内容 | 本地入口 |
|---|---|---|
| L10 | Terminal-Bench / Harbor，64 页 | [PDF](../../slides/lecture10.pdf) · [按页笔记](w6-lecture10-terminal-bench-harbor.md) |
| L11 | What Data Do Agents Need?，75 页 | [PDF](../../slides/lecture11.pdf) · [按页笔记](w6-lecture11-agent-data.md) |
| W1 新主阅读 | AI Agents That Matter，arXiv v1，33 页 | [PDF](../papers/01-foundations-llms/2407.01502-ai-agents-that-matter.pdf) |
| W5 新主阅读 | Towards a Science of Scaling Agent Systems，arXiv v3，44 页 | [PDF](../papers/04-multi-agent-optimization/2512.08296-scaling-agent-systems.pdf) |
| L11 引用复用 | OpenCUA，44 页；复用 CMU-11-768 已采集全文 | [PDF](../papers/05-data-evaluation/2508.09123-opencua.pdf) |
| 网页正文／入口 | Weng、LangGraph、MCP、Terminal-Bench、Harbor 产品／文档、两篇 Anthropic 研究文章，共 8 份 | [网页 manifest](../pages/2026-10-31/web-manifest.json) |
| 全文 HTML／Markdown | AI Agents That Matter、Scaling Agent Systems、Mind2Web、SWE-rebench、SWE-RL、DreamGym，共 6 篇 | [全文 manifest](../pages/2026-10-31/paper-html-manifest.json) |
| 正式 handout | Paper Video，6 页 | [paper_video.pdf](../assignments/paper_video.pdf) |

两篇新增主阅读的内容整理见[成本、泛化与多 Agent 边界](latest-required-agent-papers-2026-10-31.md)。L11 共整理 **19 项论文引用**：3 项有 PDF，4 项有完整 HTML，12 项目前仅取得元数据／摘要；这些是讲义引用，不统一提升为课表必读。[引用与摘要索引](w6-lecture11-reference-index.md)。

## 课表与要求变化

| 日期 | 当前安排 | 与旧笔记的差异 |
|---|---|---|
| 11/9 | Fireside Chat with Andrew Ng，Diyi Yang 主持 | 原评测安排调整 |
| 11/11 | LLM-as-Judge & Evaluation Infrastructure | 原安全课调整至后周 |
| 11/16 | Guest Lecture: SWE-bench，Carlos Jimenez / Alexander Wettig | 新 guest lecture |
| 11/18 | Agent Safety & Guardrails | 安全课在本日 |
| 11/30 | Coding & Software Agents | 编码课移至感恩节后 |
| 12/2 | Proactive Agents | 原 Frontiers & Open Problems 不是当前该行标题 |

早期讲次 readings 也有调整：W1 新增 Weng 与 AI Agents That Matter；L7 将 CoALA、MemGPT、Generative Agents 列为主阅读；L8 新增 Scaling Agent Systems；L9 主阅读为 GEPA、MIPRO、DeepSeekMath。Shankar Data Flywheels 当前为 W6 主阅读，annotation survey 为补充。完整分组与原始 description 已保存在逐项对照，不再沿用旧的“只有周三才有 theme”假设。

**Paper Video**：新 handout 要求 10–15 分钟，11/13 23:59 Pacific 截止；70 分 rubric 为解释 20、批判／洞见 20、实作 extension 20、呈现 10。论文资格排除截至 10/19 的 required／additional readings 和此前课上按名称讨论的论文，除非 staff 批准；须有超出阅读的实际 extension。handout 另规定 AI 不得制作 slides，slides、script、analysis、narration 必须由本人完成。本轮只摘录要求，没有生成提交材料。

**AI 使用规则**：最新 Logistics 明确允许能验证、解释的 AI 生成代码并通过口试检查；项目报告不得由 AI 撰写，允许构思与写作反馈。已同步课程主笔记，完整原文保留在[Logistics 快照](../pages/2026-10-31/pages/logistics.md)。

**HW2**：官方 Coursework 仍只有预构建 agent、code graders、至少一个 LLM judge、四元组 benchmark 和错误分析的概要。当前官方源码／deadlines 无公开 handout 或仓库链接；内部渠道未核验。未将此概要冒称完整正式题面。

## 版本与未获取项

1. **Scaling 论文镜像落后**：ar5iv 全文仍写 180 个配置／4 个 benchmark／R²=0.524；本次实际下载的 v3 PDF 首页为 **260 个配置／6 个 benchmark／R²=0.373**，另一 capability 指标下为 0.413。后续引用以确切修订版为准，旧 HTML 仅作历史来源，不能混写数字。
2. **Terminal-Bench 版本不同**：当前项目首页显示 4.0；本地论文和课程例子讨论各自时期的任务与结果。本轮没有采集完整动态榜单或运行当前 benchmark。
3. **三篇 OpenAI 文章返回 403**：课表的 [Understanding Prompt Injections](https://openai.com/index/prompt-injections/)，以及 L11 引用的 [Chain-of-thought monitoring](https://openai.com/index/chain-of-thought-monitoring/)与 [Why we no longer evaluate SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)。保留链接和响应记录，未保存挑战页冒充正文。
4. **12 项 L11 引用尚无全文**：逐项名称、arXiv 版本和摘要列在引用索引；下载超时、TLS 失败及 PDF 截断均未计作成功。正式课表中的论文 reading 已有 PDF，这个缺口属于额外讲义引用。
5. **未来讲义与录像**：11/2 及以后在当前课表尚未挂 PDF；录像需要 Canvas 登录，本轮未访问。

## 核验与交付位置

- 新下载 PDF 检查了 HTTP 总字节／分段范围、`%PDF`、`%%EOF`、解析页数和首页题名；L10、L11、两篇新增主阅读与 handout 的首页已渲染检查。新资料的 SHA-256、版本与来源见[PDF manifest](../pages/2026-10-31/new-pdf-manifest.json)。
- L1–L9 本轮做了远程大小／修改时间与本地解析核对；大小全部一致，没有声称做过全文件远程哈希比对。[lecture audit](../pages/2026-10-31/lecture-audit.json)。
- HTML 仅在传输完整、长度与正文检查通过后计作全文；原始页面和 Markdown 分别保存。全文镜像中的公式／图片以原论文为准，不保证所有资源均离线可用。
- 已更新[课程主笔记](../../CS329Z-Engineering-AI-Agents.md)与[材料目录](../../目录.md)，保留编辑前快照；当前论文目录共 **120 份 PDF**，其中包含既有的跨主题重复文件，不将文件数当独立论文数。

索引链接与来源／成品指纹核验结果见[verification.json](../pages/2026-10-31/verification.json)。本轮没有运行课程实验、训练模型、调用付费评测、制作或提交课程报告，也没有启动完整平台。

