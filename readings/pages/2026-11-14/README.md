# 2026-11-14 课站快照

> 采集：2026-11-14 15:51（Asia/Shanghai）。来源：`https://cs329z.stanford.edu/index.html`，浏览器 UA，HTTP 200，**41,013 bytes**，SHA-256 `4d11377673bb309aa5cf639dd75c0e60c8c1c4f9b545f606c192882d8c57bae4`。
> 本轮只采首页与讲义目录；**Logistics / Project 页未重拉**，沿用 11-04 快照。未复现任何课程实验。

## 本轮变化

### 1. 新讲义：`lecture15.pdf`（11/11 LLM-as-Judge）

| 项 | 值 |
|---|---|
| URL | `https://web.stanford.edu/class/cs329z/slides/lecture15.pdf` |
| 本地 | [slides/lecture15.pdf](../../../slides/lecture15.pdf) |
| 字节 | 14,070,478（与 `Content-Length` 一致） |
| SHA-256 | `545ac41688dbea919ca471c93ba3dbf89ee71f85fcfd19d0a4ad65fc073f950e` |
| `pdfinfo` | 88 页；题名 **`[13] LLM-as-Judge`**；Creator Google；页面 720×405 pt；`Last-Modified` Wed, 11 Nov 2026 22:28:33 GMT |
| 校验 | `%PDF-1.4` 头 + `%%EOF` 尾 + 页数 + 题名四项通过 |

**下载过程（重要，别踩第二次）**：单连接 `curl --max-time 300` 在 **300 s 时只收了 2,441,216 / 14,070,478 bytes** 就超时截断（进程被 kill，**未返回 200 完成**）。服务器 `Accept-Ranges: bytes`，改 **8 段并发 Range** 一次取完，各段字节数与区间精确吻合。

**编号问题**：官方 slides 目录中**没有 `lecture14.pdf`**；`lecture15.pdf` 挂在课表 **11/11 LLM-as-Judge** 行，但内页与 `pdfinfo` 题名都是 **`[13]`**。推测因 11/9 炉边谈话不产讲义，deck 讲次编号与文件名错开一位。**引用时链接用 `lecture15.pdf`、内页页码沿用 `[13]`，不要回改课表讲次。**

### 2. 首页新增 5 条公开 `Video` 链接（L1–L5）

本仓库此前只记录过「录像在 Canvas」。本轮首页首次出现 `class="video-link"` 指向 YouTube：

| 讲 | 标题 | URL |
|---|---|---|
| L1 | Introduction — What Are Agentic Systems? | https://youtu.be/DGI4vucR71w |
| L2 | LLMs for Builders | https://youtu.be/Vr1NzH8bT44 |
| L3 | Retrieval-Augmented Generation (RAG) | https://youtu.be/psLc-46GqY0 |
| L4 | Tool Use & Function Calling | https://youtu.be/s0S38lz6O7M |
| L5 | Frameworks & Orchestration | https://youtu.be/q0Q-Hy8TTps |

⚠️ **未验证**：采集环境对 `youtube.com` / `www.youtube.com` 与 `oEmbed` 端点**全部连接超时（curl `http=000`）**，属网络不可达而非 404。5 条链接的公开性、有效性**均未确认**，不要让它们成为「本课已公开录像」的证据。L6 及以后（含 11/9、11/11）**仍无 Video 链接**。

### 3. 其他

- `#deadlines` 表有**一处文案变化**：HW2 提交行由 `HW2 Task Submission Due` 改为 **`HW2 Task Submission Due (during Thanksgiving Break)`**（日期 11/23 与时间 11:59 p.m. 不变）。比对基线是本地 11-08 快照；**这与 11-09 那次线上比对结果相反**——11-09 抓取的首页里还没有这个括注，说明它是 11-09 之后才改的。
  - ⚠️ 顺带纠正此前一处记录：11-09 的对话里曾把这个括注说成「11-09 那天就有」，那是**误记**——11-08 与 11-09 两版均无该括注，本地 11-14 快照才是首次记录到它的文件。
- 课表行、readings 分组、日期均无变化；`main.css` 版本号 `c3e8462e` → `2aea47f4`（样式文件，无内容意义）。
- 11/9 Andrew Ng 炉边谈话行**依旧无 Slides / Video / Readings**。

## 文件

| 文件 | 说明 |
|---|---|
| [index.html](index.html) | 首页原始 HTML，41,013 bytes |
| [source-manifest.json](source-manifest.json) | 逐项来源与校验记录 |