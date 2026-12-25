#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CS329Z Lecture 4 & 5（W3 · Tool Use / Frameworks）slides 引用来源的采集脚本。

**和课表 Readings 分开**：课表 Readings 是 CS329Z 官方阅读清单；这里是
`slides/lecture04.pdf` 与 `slides/lecture05.pdf` 里点名 / 引用的东西，性质等同
Lecture 2 页脚的「Image Credit」那一批 —— **扫读级，不写精读笔记**。

两份 slide 的引用制式**不一样**，对应两种抽法：

- **L4 用正文内联**：`(Schick et al., 2023)` 这种作者-年份，外加 p19 一条完整
  文献条目（Wang et al., 2024）。L4 **没有** `Image Credit` 页脚。
- **L5 用页脚**：`CS329Z: Engineering AI Agents   Image Credit: <url>`，共 12 条
  （去重后 9 个来源），和 L2 同款。

## 规范（和别的课一致）

- arXiv 一律 `https://arxiv.org/pdf/{id}`，**不加 `.pdf` 后缀**（有些 id 加后缀会 FAIL，
  这条约定见 `目录.md`）。
- 命名 `<arXiv id>-<slug>.pdf`；blog 用 `w<N>-l<讲>-<源>-<slug>.md`。
- 落点是 `readings/papers/03-building-agents/` —— L4/L5 同属 W3「Building Blocks /
  框架」这一主题块（papers/ 自 2026-10-01 起按课程主题分子目录）。
- 已存在且 >20KB 就跳过（**幂等**），`_fetch_l4l5_report.json` 是结果快照。

## 「下到了」不等于「下对了」—— 这两条是常规动作，别删：

1. **抽首页**：MIT-6S978 那轮报告 64/64 全 OK、远程 `Content-Length` 也对得上，
   **却有 6 份文件的内容不是它名字上那篇**。所以下完就抽首页第一行，和文件名并排看。
2. **核远程大小**：`http=200` + `%PDF` 头 + 看着像样的大小**都不等于下全了** ——
   arXiv 的大 PDF 会被 `--max-time` 悄悄截断。所以下完要比 `Content-Length`，
   再过「头 + 尾 + 页数」三连。

用法：`python3 _fetch_l4l5_refs.py [all|papers|blog]`
"""

import concurrent.futures as cf
import html
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
# L4 = W3 Mon Oct 5 Tool Use & Function Calling；L5 = W3 Wed Oct 7 Frameworks &
# Orchestration。按 papers/ 的「课程主题块」分法，两讲同属 03-building-agents/
# （W3–W4 工具调用 · 框架 · 设计模式 · 记忆）。save_pdf / verify / first_page
# 都读这个常量，改这一处就够。
PAPERS = os.path.join(ROOT, "readings", "papers", "03-building-agents")
BLOGS = os.path.join(ROOT, "readings", "blogs")

UA = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
}

# (文件名, 主源, 备用源, 引用出处 / 幻灯片页码, arXiv id 或 "-")
PDF_JOBS = [
    # ---- L4：正文内联引用（作者-年份）----
    ("2304.09848-evaluating-verifiability-generative-search-engines.pdf",
     "https://arxiv.org/pdf/2304.09848", None,
     "L4 p8–10 「LLMs citation and hallucinations (Liu et al., 2023)」", "2304.09848"),
    ("2305.18654-faith-and-fate-limits-of-transformers.pdf",
     "https://arxiv.org/pdf/2305.18654", None,
     "L4 p17 「LLMs Struggle as Task Complexity Increases (Dziri et al., 2023)」", "2305.18654"),
    ("2403.15452-what-are-tools-anyway.pdf",
     "https://arxiv.org/pdf/2403.15452", None,
     "L4 p19 「What Are Tools?」整条文献（Wang et al., 2024）", "2403.15452"),
    ("2305.11554-toolkengpt.pdf",
     "https://arxiv.org/pdf/2305.11554", None,
     "L4 p33–36 ToolkenGPT [Hao et al., 2024]", "2305.11554"),
    ("2305.15334-gorilla.pdf",
     "https://arxiv.org/pdf/2305.15334", None,
     "L4 p41–45 Gorilla (Patil et al., 2023)", "2305.15334"),
    ("2307.16789-toolllm.pdf",
     "https://arxiv.org/pdf/2307.16789", None,
     "L4 p38–39 / p62–63 ToolLLM·ToolBench 16k APIs (Qin et al., 2023)", "2307.16789"),
    ("2406.12045-tau-bench.pdf",
     "https://arxiv.org/pdf/2406.12045", None,
     "L4 p64–65 τ-bench: Tool-Agent-User Interaction (Yao et al., 2024)", "2406.12045"),
    # ---- L5：Image Credit 页脚 ----
    ("2603.28052-meta-harness.pdf",
     "https://arxiv.org/pdf/2603.28052", None,
     "L5 p.「Meta-Harness」· 页脚 Image Credit", "2603.28052"),
    ("2605.10913-shepherd.pdf",
     "https://arxiv.org/pdf/2605.10913", None,
     "L5 p.「Example: Shepherd」· 页脚 Image Credit", "2605.10913"),
]

BLOG_JOBS = [
    # ---- L4：MCP 那一节的实现文档（FastMCP）----
    ("w3-l4-fastmcp-openapi.md", "https://gofastmcp.com/integrations/openapi",
     "L4 MCP 一节 · FastMCP × OpenAPI 集成文档"),
    ("w3-l4-fastmcp-token-verification.md", "https://gofastmcp.com/servers/auth/token-verification",
     "L4 p57「Inbound vs. Outbound Auth」· 令牌校验文档"),
    # ---- L5：Image Credit 页脚（和 L2 那批同性质）----
    ("w3-l5-metr-time-horizons.md", "https://metr.org/time-horizons/",
     "L5 「human-time」那一页 · METR Task-Completion Time Horizons"),
    ("w3-l5-langsmith-announcing.md", "https://www.langchain.com/blog/announcing-langsmith",
     "L5 Orchestration & Telemetry · LangSmith 发布文"),
    ("w3-l5-langfuse.md", "https://langfuse.com/",
     "L5 Orchestration & Telemetry · Langfuse（产品首页，非博文）"),
    ("w3-l5-hamel-show-me-the-prompt.md", "https://hamel.dev/blog/posts/prompt/",
     "L5 Best Practices · Hamel「Show Me The Prompt」"),
    ("w3-l5-databricks-dspy-mlflow.md",
     "https://notebooks.databricks.com/devrel/mlflow/2024-11-27-dspy.html",
     "L5 DSPy Optimizers · Databricks 的 DSPy + MLflow 例程"),
]

# slides 上有、但**不落盘**的（在 目录.md 里只留链）
SKIPPED = [
    ("(Patil et al., 2025)", "L4 p59–61 BFCL: Berkeley Function Calling Leaderboard",
     "**ICML 2025 论文，没有 arXiv 版**；唯一出处是 OpenReview `2GmDdhBdDk`，"
     "而 openreview.net 对本机**全站 403**（论坛页 307 → PDF 直链 403）。留链："
     "https://icml.cc/virtual/2025/poster/46593"),
    ("https://github.com/OpenBMB/ToolBench", "L4 p38–39 / p62–63",
     "ToolLLM 的代码仓；论文本体（Qin et al., 2023）已下"),
    ("https://github.com/gkamradt/needle-in-a-haystack", "L4 p12",
     "评估代码仓，不是论文"),
    ("https://gorilla.cs.berkeley.edu/leaderboard.html", "L4 p59",
     "BFCL 榜单页（动态表格，不是文章）"),
    ("https://x.com/yuntiandeng/status/1836114401213989366", "L4",
     "推文，本机 x.com 不通；且推文不按本仓规矩落盘"),
    ("https://lms.stanford.edu/api/v1 · https://api.weather.com/v1/current",
     "L4 p56 / p50", "课件里编的示例 API 端点，不是真实来源"),
]

# 已在本仓、这轮不重下的（L2 那批就下过了）
ALREADY_LOCAL = [
    ("2302.04761-toolformer.pdf", "01-foundations-llms/",
     "L4 p23–32 Toolformer (Schick et al., 2023)", "L2 Image Credit 时已下"),
    ("2307.03172-lost-in-the-middle.pdf", "02-rag/",
     "L4 p6 「LM's can't pay attention to the entire context [Liu+ 2023]」", "L2 Image Credit 时已下"),
    ("2210.03629-react.pdf", "03-building-agents/",
     "L5 页脚 Image Credit（ReAct）", "课表 W4 阅读时已下"),
    ("2310.03714-dspy.pdf", "03-building-agents/",
     "L5 课表 required reading（DSPy）", "课表 Readings 时已下"),
]


def get(url, timeout=180):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), (r.headers.get("Content-Type") or "")


def pdf_ok(path):
    """「头 + 尾 + 页数」三连 —— 只看 HTTP 码会漏掉被截断的文件。"""
    if not os.path.exists(path) or os.path.getsize(path) < 20_000:
        return None
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:4] != b"%PDF" or b"%%EOF" not in data[-2048:]:
        return None
    out = subprocess.run(["pdfinfo", path], capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith("Pages:"):
            return line.split(":", 1)[1].strip()
    return None


def save_pdf(name, url, alt, cite, _arxiv):
    dst = os.path.join(PAPERS, name)
    pages = pdf_ok(dst)
    if pages:
        return (name, "已有", os.path.getsize(dst), url, cite, pages)
    last = ""
    for u in [url, alt]:
        if not u:
            continue
        try:
            body, ctype = get(u)
            if not body.startswith(b"%PDF"):
                last = "%s → 不是 PDF（%s，%dB）" % (u, ctype, len(body))
                continue
            with open(dst, "wb") as fh:
                fh.write(body)
            pages = pdf_ok(dst)
            if not pages:
                last = "%s → 落了 %dB 但三连不过（截断？）" % (u, len(body))
                os.remove(dst)
                continue
            return (name, "OK" if u == url else "OK(备用)", len(body), u, cite, pages)
        except Exception as exc:  # noqa: BLE001
            last = "%s → %s: %s" % (u, type(exc).__name__, exc)
        time.sleep(0.4)
    return (name, "失败", 0, last, cite, "-")


def save_blog(name, url, note):
    dst = os.path.join(BLOGS, name)
    if os.path.exists(dst) and os.path.getsize(dst) > 2_000:
        return (name, "已有", os.path.getsize(dst), url, note)
    try:
        body, _ = get(url)
    except Exception as exc:  # noqa: BLE001
        return (name, "失败", 0, "%s: %s" % (type(exc).__name__, exc), note)
    text = html_to_md(body.decode("utf-8", "replace"))
    if len(text) < 500:
        return (name, "失败", len(text), "抽不出正文（SPA？）", note)
    head = ("# %s\n\n> 来源：%s\n> 采集：2026-10-08。`bs4` + `markdownify` 转出，以原文为准。\n\n"
            % (note, url))
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(head + text)
    return (name, "OK", os.path.getsize(dst), url, note)


def html_to_md(raw):
    """HTML → Markdown。用 bs4 + markdownify（本仓既定组合，不是 html2text）。

    容器选择**按正文长度挑最密的那个**，不是「第一个命中的」：METR 的
    `/time-horizons/` 页里有个 class 带 `content` 的空壳 div，先到先得会抽出
    <500 字并被判「SPA」——实际是选错了容器。
    """
    from bs4 import BeautifulSoup
    from markdownify import markdownify
    soup = BeautifulSoup(raw, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()
    cands = [soup.find("main"), soup.find("article")]
    cands += soup.find_all("div", class_=re.compile("content|post|body|entry|page"))
    cands.append(soup.body)
    cands.append(soup)
    cands = [c for c in cands if c is not None]
    main = max(cands, key=lambda c: len(c.get_text(strip=True)))
    md = markdownify(str(main), heading_style="ATX", strip=["nav", "footer", "aside"])
    md = re.sub(r"\n{3,}", "\n\n", md)
    return html.unescape(md).strip()


def head_length(url):
    """HEAD 拿远程 Content-Length。**只信这个，不信「下完了」**。"""
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    with urllib.request.urlopen(req, timeout=60) as r:
        return int(r.headers.get("Content-Length") or 0)


def verify():
    """逐份核远程 Content-Length —— 下完不等于下全。"""
    bad = []
    for name, url, _alt, _cite, _ax in PDF_JOBS:
        path = os.path.join(PAPERS, name)
        if not os.path.exists(path):
            bad.append((name, "缺文件", 0, url))
            continue
        local = os.path.getsize(path)
        try:
            remote = head_length(url)
        except Exception:  # noqa: BLE001
            continue
        if remote and local != remote:
            bad.append((name, "大小不符 本地 %d / 远程 %d" % (local, remote), local, url))
    return bad


def first_page():
    """抽首页文字 —— 「大小对」不等于「内容对」。"""
    rows = []
    for name, *_ in PDF_JOBS:
        path = os.path.join(PAPERS, name)
        if not os.path.exists(path):
            continue
        try:
            txt = subprocess.run(["pdftotext", "-f", "1", "-l", "1", path, "-"],
                                 capture_output=True, timeout=60).stdout.decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            rows.append((name, "?", "抽不出")); continue
        first = next((l.strip() for l in txt.splitlines() if l.strip()), "")
        rows.append((name, pdf_ok(path) or "?", first[:64]))
    return rows


def main():
    for d in (PAPERS, BLOGS):
        os.makedirs(d, exist_ok=True)
    only = sys.argv[1] if len(sys.argv) > 1 else "all"
    report = {"papers": [], "blogs": [], "skipped": SKIPPED, "already_local": ALREADY_LOCAL}

    if only in ("all", "papers"):
        with cf.ThreadPoolExecutor(4) as pool:
            futs = [pool.submit(save_pdf, *j) for j in PDF_JOBS]
            for fut in cf.as_completed(futs):
                report["papers"].append(fut.result())
    if only in ("all", "blog"):
        for j in BLOG_JOBS:
            report["blogs"].append(save_blog(*j))

    report["size_mismatch"] = verify()
    report["first_page"] = first_page()

    with open(os.path.join(ROOT, "_fetch_l4l5_report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)

    for key in ("papers", "blogs"):
        rows = sorted(report[key], key=lambda r: str(r[0]))
        ok = sum(1 for r in rows if str(r[1]).startswith("OK") or r[1] == "已有")
        print("\n== %s: %d/%d ==" % (key, ok, len(rows)))
        for row in rows:
            if not (str(row[1]).startswith("OK") or row[1] == "已有"):
                print("  ✗ %-56s %s" % (row[0], row[3] if len(row) > 3 else row[1]))

    bad = report["size_mismatch"]
    print("\n== 大小核对: %d/%d 与远程一致 ==" % (len(PDF_JOBS) - len(bad), len(PDF_JOBS)))
    for name, why, _s, url in bad:
        print("  ✗ %-52s %s" % (name, why))

    print("\n== 抽首页（文件名 ↔ 首页首行，对不上就露馅）==")
    for name, pages, first in report["first_page"]:
        print("  %-56s %4s页  %s" % (name, pages, first))


if __name__ == "__main__":
    main()
