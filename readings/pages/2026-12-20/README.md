# 2026-12-20 CS329Z 课程材料复核

本轮重新抓取官网首页、slides 目录和 Logistics 页面，并检查课表 readings 与本地文件。官网 Project 页面因 TLS 握手超时未刷新，沿用 12/04 本地快照。

## 复核结果

- 官方 slides 目录有 **17 份 PDF**：L1–L13、L15、L17–L19。文件名集合与本地 `slides/` 一致，没有新讲义。
- 当前课表与 12/13 结课记录一致。**没有新增或替换课程 readings**，课程截止日期也未变化。
- 官网仍列 **19 个 Video 链接**，和 12/13 记录一致。已对照当前首页 HTML 与总览表，链接集合完全匹配；视频播放状态未验证。
- 课表中 38 个唯一 arXiv readings ID 都匹配本地 PDF。课表非 arXiv 博客和工程材料链接都能匹配本地页面或访问记录。
- **Slides 引文确有遗漏**：L1、L2、L4、L17 正文有 18 篇缺失论文，全讲义扫描又找到 L8 / L9 页脚的 11 篇 Image Credit 论文，本轮共补齐 29 篇。74 个可提取的唯一 arXiv ID 均匹配本地 PDF。页脚来源不是课程指定 readings，详细说明和链接见[审计记录](../../notes/slides-inline-citations-audit-2026-12-20.md)。
- L15 有 11 篇不带 arXiv ID 的书目引用此前已登记为缺口，本轮没有补采；L12 的 CWM / EEF / Orchard 与 L19 若干经典来源也有未落盘项。逐项边界见同一审计记录。
- L17 引用的 METR OpenAI / Hugging Face 调查和 Anthropic Agentic Misalignment 页面已保存为本地阅读笔记及网页快照。

完整引文对照和逐篇路径见 [Slides 内联引用覆盖审计](../../notes/slides-inline-citations-audit-2026-12-20.md)。

## 本轮材料

| 内容 | 本地文件 |
|---|---|
| 官网首页 | [index.html](index.html) |
| 官方 slides 目录 | [slides-index.html](slides-index.html) |
| Logistics 页面 | [logistics.html](logistics.html) |
| 原始来源、哈希和复核结果 | [source-manifest.json](source-manifest.json) |
| METR 调查网页 | [web/metr-openai-huggingface-incident.html](web/metr-openai-huggingface-incident.html) |
| Anthropic Agentic Misalignment 网页 | [web/anthropic-agentic-misalignment.html](web/anthropic-agentic-misalignment.html) |

PDF 文件大小、页数、SHA-256 与格式验证记录在 `source-manifest.json`。本轮新采集 29 份论文 PDF 均通过 `%PDF` 头、`%%EOF` 尾及 `pdfinfo` 页数检查。
