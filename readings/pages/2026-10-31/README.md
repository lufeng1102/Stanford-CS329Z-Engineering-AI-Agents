# 2026-10-31 课程来源与采集证据

官方仓库：<https://github.com/cs329z/cs329z.github.io>。
固定 commit：`0525178b508b833fa943e688ef1f690cefdd1ce5`，2026-10-30 00:03:27 UTC。

课站首页和 Logistics 直连超时，本轮以官方仓库源码核对。此处 `data/`、`pages/`、`templates/` 是固定版本源文件，不是伪造的在线页面渲染。外部 HTML 位于 `web/`；老的上级 `index.html` 等历史快照未覆盖。

| 文件／目录 | 用途 |
|---|---|
| [source-manifest.json](source-manifest.json) | 固定版本原始来源、字节数、SHA-256 |
| [data/schedule.json](data/schedule.json) | 当前各讲标题、description、主／补 readings 与公开 slides |
| [data/deadlines.json](data/deadlines.json) | 当前截止日期及正式 handout 链接 |
| [reading-coverage.json](reading-coverage.json) | 57 条当前 readings 的本地映射与检查 |
| [lecture-audit.json](lecture-audit.json) | 11 份 slides 的本地指纹、页数和远程元数据 |
| [new-pdf-manifest.json](new-pdf-manifest.json) | 新 PDF／复用 OpenCUA 的来源与完整性核验 |
| [web-manifest.json](web-manifest.json) | 8 份网页内容与 HTTP 403 缺口 |
| [paper-html-manifest.json](paper-html-manifest.json) | 6 篇完整 HTML／Markdown 的来源与版本限制 |
| [lecture11-reference-manifest.json](lecture11-reference-manifest.json) | L11 19 项引用；区分 PDF、HTML、仅摘要 |
| [reference-discovery.json](reference-discovery.json) | arXiv API 返回的元数据；含检索候选，不全部视为课程引用 |
| `extracted/` | 新 lecture、handout 与两篇新主阅读的逐页文本；PDF 仍是布局依据 |
| `local-before/` | 本轮编辑前的主笔记与目录备份；其中的相对链接按原位置解释 |

`paper-audit.json` 只记录了服务器 HEAD 响应、广告式 SHA-256 ETag 与本地指纹。**没有下载全部远程论文做字节比较；ETag 不一致不能单独证明论文修订内容变化**，不可据此宣称存量 PDF 已全部更新。

截断的 PDF／HTML 残件留在临时目录，未作为课程材料落盘。采集结论与缺口见[完整报告](../../notes/course-material-update-2026-10-31.md)。

