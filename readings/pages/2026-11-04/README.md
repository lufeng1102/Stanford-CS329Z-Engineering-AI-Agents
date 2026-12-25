# 2026-11-04 课程来源快照

官方仓库：<https://github.com/cs329z/cs329z.github.io>，`main` 固定 commit `f9135099dbef90ce49a47a0509deb177c8a48b02`（抓取时用 `git ls-remote` 解析，`data/`、`templates/` 走 raw.githubusercontent 同一 ref 取回）。

本轮采集只为一件事：**HW2 已放出**。相对 [2026-10-31 快照](../2026-10-31/README.md)，`data/deadlines.json` 有四处实质变化，`data/schedule.json` 只有一条日期落定：

| 变化 | 10-31 快照 | 2026-11-04 |
|---|---|---|
| HW2 放出 | Mon Oct 26，无链接 | **Sun Nov 1**，挂 [assignment2-harness](https://github.com/cs329z/assignment2-harness) |
| HW2 截止 | 一行「HW2 Due · Fri Nov 20」 | 拆成两行：**Task Submission Due · Mon Nov 23**、**Peer Reviews Due (3 tasks) · Wed Dec 2** |
| Midpoint Demo Video | Wed Nov 4 | **Fri Nov 6** |
| Final System Demo (Demo Day) | 「Final Report Due & Final System Demo · Dec 7–11 · TBA」合为一行 | 拆成两行：**Demo Day · Wed Dec 9 · 3:30–6:30 p.m.** 与 **Final Report Due · Dec 7–11 · TBA** |

| 文件 | 用途 |
|---|---|
| [source-manifest.json](source-manifest.json) | 四个来源的 URL、字节数、SHA-256 |
| [index.html](index.html) | 2026-11-04 直连 `https://cs329z.stanford.edu/` 取回的渲染首页（HTTP 200，39,828 字节）；本轮直连正常，不再像 10-31 那样只能读源码仓库 |
| [data/deadlines.json](data/deadlines.json) | 截止日期源数据，12 行，HW2 那一行带 repo 链接 |
| [data/schedule.json](data/schedule.json) | 12 条 week 记录；逐条与 10-31 对比，只有 Finals 那条从「Exact time and location TBA」变成「3:30–6:30 p.m. Location TBA」 |
| [templates/index.html](templates/index.html) | 首页模板，`#schedule` / `#deadlines` 两表由上面两个 JSON 渲染 |

讲义侧本轮**没有新增**：课表仍挂 L1–L11 共 11 份 slides，11/2 与 11/4 两讲依旧没有 slides 链接。

HW2 仓库与 handout 的落盘证据在 [readings/assignments/hw2-harness-20261104.manifest.json](../../assignments/hw2-harness-20261104.manifest.json)。
