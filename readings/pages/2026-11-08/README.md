# 2026-11-08 课程来源快照

本轮只为两件事：**L12 / L13 讲义已挂出**，以及 **Final Report 截止日期落定为 Fri Dec 11 11:59 p.m.**

抓取方式与 11-04 不同，先记下来：`github.com`（`git ls-remote`）与 `raw.githubusercontent.com` 本轮**都不可达**（TLS 中断／连接超时），所以没有按源码仓库的 commit 钉版本，只保存渲染后的首页。首页本身是学生实际看到的内容，作为「课上发了什么」的证据足够；但**不能**用它反推仓库 `data/*.json` 的当前状态。

`cs329z.stanford.edu` 用浏览器 UA 直连 200；不带 UA 的 `curl` 会挂住（120 s 无响应），11-04 那次能直连，属网络漂移，不是站点改版。

## 相对 [2026-11-04 快照](../2026-11-04/README.md) 的差异

首页从 39,828 → 40,236 字节。逐行 diff 只有四处：

| 变化 | 2026-11-04 | 2026-11-08 |
|---|---|---|
| L12（Week 7 · Mon Nov 2 · Data Selection & Quality） | 无 slides 链接 | 挂 `slides/lecture12.pdf` |
| L13（Week 7 · Wed Nov 4 · Evaluation Fundamentals & Benchmark Design） | 无 slides 链接 | 挂 `slides/lecture13.pdf` |
| Andrew Ng 简介 | "a Professor of Computer Science" | "an **Adjunct** Professor of Computer Science" |
| `#deadlines` Final Report Due | Dec 7–11 · TBA | **Fri Dec 11 · 11:59 p.m.** |

课表结构本身**没有**变化：Week 8 起的条目（11/9 Andrew Ng 炉边谈话、11/11 LLM-as-Judge、11/16 SWE-bench 客座、11/18 Safety、11/30 Coding Agents、12/2 Proactive Agents、12/9 Demo Day）在 11-04 快照里就已经存在，本轮只是把其中两讲的 slides 补上了。

## 文件

| 文件 | 内容 |
|---|---|
| [source-manifest.json](source-manifest.json) | 三个来源的 URL、字节数、SHA-256；含 commit 未能解析的说明 |
| [index.html](index.html) | 2026-11-08 首页（HTTP 200，40,236 字节，SHA-256 `9ff0611a…ffaf9`） |

## 配套讲义

两份 slides 已落盘到 [slides/](../../../slides/)：

| 文件 | 页数 | 字节 | SHA-256 |
|---|---:|---:|---|
| [lecture12.pdf](../../../slides/lecture12.pdf) | 70 | 5,718,520 | `53e43ffd…5ee3` |
| [lecture13.pdf](../../../slides/lecture13.pdf) | 71 | 13,232,118 | `d5c3b6da…e114` |

**下载方式值得记一笔**：`web.stanford.edu` 单连接只有约 9 KB/s，`curl --max-time 180` 在两份文件上都截断（1.6 MB / 1.3 MB，但 `http=200`，看上去像成功）。服务器有 `Accept-Ranges: bytes`，改用 8 路并发 Range 请求后几秒内取完。两份都过了「`%PDF` 头 + `%%EOF` 尾 + `pdfinfo` 页数」三连。脚本已留在课程根目录：[`_fetch_slides_ranged.py`](../../../_fetch_slides_ranged.py)（只用标准库，用法 `python3 _fetch_slides_ranged.py <url> <输出路径> [并发数]`）；2026-11-08 用它对 `lecture12.pdf` 重跑一次，产出 SHA-256 与仓内文件一致。

课程整理笔记：[L12 Data Selection & Quality](../../../readings/notes/w7-lecture12-data-selection-quality.md) · [L13 Evaluation Fundamentals & Benchmark Design](../../../readings/notes/w7-lecture13-eval-fundamentals.md)。
