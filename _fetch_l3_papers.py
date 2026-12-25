#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CS329Z Lecture 3（Wed Sep 30 · RAG + Agents）slides 引用论文的采集脚本。

**和课表 Readings 分开**：课表 Readings 是 CS329Z 官方阅读清单（已下 60 份）；
这里是 `slides/lecture03.pdf` 里点名 / 引用的论文，性质等同 Lecture 2 页脚的
「Image Credit」那一批 —— 是**扫读级**，不写精读笔记。

## 规范（和别的课一致）

- arXiv 一律 `https://arxiv.org/pdf/{id}`，**不加 `.pdf` 后缀**（有些 id 加后缀会 FAIL，
  这条约定见 `目录.md`）。
- 命名 `<标识>-<slug>.pdf`；非 arXiv 的用 `<venue><year>-<author>-<slug>.pdf`，
  对齐 MIT-6S978 的 `pmlr-v37-…` / `neurips2012-…` / `cvpr2018-…`。
- 落点是 `readings/papers/02-rag/` —— papers/ 自 2026-10-01 起按课程主题分子目录。
- 已存在且 >20KB 就跳过（**幂等**），`_fetch_l3_report.json` 是结果快照。

## 「下到了」不等于「下对了」—— 这条是常规动作，别删：

MIT-6S978 那一轮，报告显示 64/64 全 OK、远程 `Content-Length` 也对得上，
**却有 6 份文件的内容不是它名字上那篇**。所以这个脚本**下完就抽首页**，
把第一行非空文字打出来，和文件名并排看 —— 对不上立刻能看见。

用法：`python3 _fetch_l3_papers.py [all|papers|blog]`
"""

import concurrent.futures as cf
import html
import json
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
# 2026-10-01 起 papers/ 按课程主题分了子目录（见 目录.md）。本脚本解的全是
# Lecture 3 引用的 RAG 系论文，所以落在 02-rag/ —— save_pdf / verify / first_page
# 都读这个常量，改这一处就够。**别改回平铺的 papers/**，那会在根目录里重新下一份。
PAPERS = os.path.join(ROOT, "readings", "papers", "02-rag")
BLOGS = os.path.join(ROOT, "readings", "blogs")

UA = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
}

# (文件名, 主源, 备用源, 引用出处 / 幻灯片页码, arXiv id 或 "-")
PDF_JOBS = [
    # ---- A 档：slides 明确引用（作者-年份 / 小节标题 / 图注）----
    ("1704.00051-drqa-reading-wikipedia.pdf", "https://arxiv.org/pdf/1704.00051", None,
     "p12 · Chen et al., 2017, Reading Wikipedia to Answer Open-domain Questions (DrQA)", "1704.00051"),
    ("2002.08909-realm.pdf", "https://arxiv.org/pdf/2002.08909", None,
     "p14 · 「See also works like REALM, DPR」· Guu et al., 2020", "2002.08909"),
    ("2004.04906-dpr-dense-passage-retrieval.pdf", "https://arxiv.org/pdf/2004.04906", None,
     "p18/43/44/47 · Karpukhin et al., 2020, Dense Passage Retrieval", "2004.04906"),
    ("1910.13461-bart.pdf", "https://arxiv.org/pdf/1910.13461", None,
     "p19 · Generator: BART · Lewis et al., 2020", "1910.13461"),
    ("2312.10997-rag-survey.pdf", "https://arxiv.org/pdf/2312.10997", None,
     "p21 · Gao et al., 2024, Different Variants of RAG", "2312.10997"),
    ("2409.04701-late-chunking.pdf", "https://arxiv.org/pdf/2409.04701", None,
     "p30 · Günther et al., 2024, Late Chunking", "2409.04701"),
    ("2401.18059-raptor.pdf", "https://arxiv.org/pdf/2401.18059", None,
     "p32/33 · Sarthi et al., RAPTOR", "2401.18059"),
    ("2404.16130-graphrag-local-to-global.pdf", "https://arxiv.org/pdf/2404.16130", None,
     "p34 · Edge et al., 2024, GraphRAG query-focused summarization", "2404.16130"),
    ("2501.00309-graphrag-survey.pdf", "https://arxiv.org/pdf/2501.00309", None,
     "p35 · Han et al., 2025, GraphRAG: More Variants", "2501.00309"),
    ("1603.09320-hnsw.pdf", "https://arxiv.org/pdf/1603.09320", None,
     "p37/38 · HNSW (Malkov & Yashunin)", "1603.09320"),
    ("ftir2009-robertson-zaragoza-bm25.pdf",
     "https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf", None,
     "p41 · BM25 公式的规范出处（Robertson & Zaragoza, 2009）", "-"),
    ("1905.01969-poly-encoders.pdf", "https://arxiv.org/pdf/1905.01969", None,
     "p50 · Humeau et al., 2020, Cross-Encoders and Reranking", "1905.01969"),
    ("sigir2009-cormack-rrf.pdf",
     "https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf", None,
     "p49 · Reciprocal Rank Fusion（Cormack et al., SIGIR 2009）", "-"),
    ("2310.11511-self-rag.pdf", "https://arxiv.org/pdf/2310.11511", None,
     "p57 · Asai et al., 2024, Self-RAG", "2310.11511"),
    ("2401.15884-crag-corrective-rag.pdf", "https://arxiv.org/pdf/2401.15884", None,
     "p58 · Yan et al., 2024, CRAG", "2401.15884"),
    ("2503.09516-search-r1.pdf", "https://arxiv.org/pdf/2503.09516", None,
     "p59–61 · Jin et al., 2025, Search-R1", "2503.09516"),
    # ---- B 档：页内点名的方法 / 失败模式（扫读级）----
    ("2307.03172-lost-in-the-middle.pdf", "https://arxiv.org/pdf/2307.03172", None,
     "p63 失败模式「Lost in the middle / Position bias」· Liu et al.", "2307.03172"),
    ("1908.10084-sentence-bert.pdf", "https://arxiv.org/pdf/1908.10084", None,
     "p23 表格 Passage 行 · Sentence-BERT", "1908.10084"),
    ("2212.03533-e5-text-embeddings.pdf", "https://arxiv.org/pdf/2212.03533", None,
     "p23 表格 Passage 行 · E5", "2212.03533"),
    ("2103.00020-clip.pdf", "https://arxiv.org/pdf/2103.00020", None,
     "p23 表格 Multimodal 行 · CLIP", "2103.00020"),
    ("1301.3781-word2vec.pdf", "https://arxiv.org/pdf/1301.3781", None,
     "p23 表格 Static word 行 · word2vec", "1301.3781"),
    ("1607.00653-node2vec.pdf", "https://arxiv.org/pdf/1607.00653", None,
     "p23 表格 Graph 行 · node2vec", "1607.00653"),
    ("1702.08734-faiss-billion-scale-gpu.pdf", "https://arxiv.org/pdf/1702.08734", None,
     "p36 Vector Search / ANN 的工程底座 · FAISS", "1702.08734"),
]

BLOG_JOBS = [
    ("w2-anthropic-contextual-retrieval.md",
     "https://www.anthropic.com/engineering/contextual-retrieval",
     "p27–29 · Contextual Retrieval 原文（含那两处提升数字）"),
]

# 课表 / slides 上只留链、不下 PDF 的
SKIPPED = [
    ("https://github.com/facebookresearch/DrQA", "DrQA 代码仓",
     "是仓库不是论文；论文本体（Chen et al., 2017）已下"),
    ("https://community.databricks.com/t5/technical-blog/"
     "the-ultimate-guide-to-chunking-strategies-for-rag-applications/ba-p/113089",
     "p24 chunking 策略图", "厂商博客，不是论文"),
    ("https://mbrenndoerfer.com/writing/bm25-search-algorithm-elasticsearch-implementation",
     "p42 IDF 对比图", "图注来源，不是论文"),
    ("GloVe / BERT / RoBERTa", "p23 嵌入表里的通用例子",
     "表格背景项，不是这讲的方法；BERT 系在 11-768 / CS224N 那边已有上下文"),
]


def get(url, timeout=180):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), (r.headers.get("Content-Type") or "")


def save_pdf(name, url, alt, cite, _arxiv):
    dst = os.path.join(PAPERS, name)
    if os.path.exists(dst) and os.path.getsize(dst) > 20_000:
        return (name, "已有", os.path.getsize(dst), url, cite)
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
            return (name, "OK" if u == url else "OK(备用)", len(body), u, cite)
        except Exception as exc:  # noqa: BLE001
            last = "%s → %s: %s" % (u, type(exc).__name__, exc)
        time.sleep(0.4)
    return (name, "失败", 0, last, cite)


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
    head = ("# %s\n\n> 来源：%s\n> 采集：2026-10-01。`bs4` + `markdownify` 转出，以原文为准。\n\n"
            % (note, url))
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(head + text)
    return (name, "OK", os.path.getsize(dst), url, note)


def html_to_md(raw):
    """HTML → Markdown。用 bs4 + markdownify（本仓既定组合，不是 html2text）。"""
    from bs4 import BeautifulSoup
    from markdownify import markdownify
    soup = BeautifulSoup(raw, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()
    main = (soup.find("main") or soup.find("article")
            or soup.find("div", class_=re.compile("content|post|body")) or soup.body or soup)
    md = markdownify(str(main), heading_style="ATX", strip=["nav", "footer", "aside"])
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip()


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
    import subprocess
    rows = []
    for name, *_ in PDF_JOBS:
        path = os.path.join(PAPERS, name)
        if not os.path.exists(path):
            continue
        try:
            txt = subprocess.run(["pdftotext", "-f", "1", "-l", "1", path, "-"],
                                 capture_output=True, timeout=60).stdout.decode("utf-8", "replace")
            pages = subprocess.run(["pdfinfo", path], capture_output=True,
                                   timeout=60).stdout.decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            rows.append((name, "?", "抽不出")); continue
        first = next((l.strip() for l in txt.splitlines() if l.strip()), "")
        m = re.search(r"^Pages:\s+(\d+)", pages, re.M)
        rows.append((name, m.group(1) if m else "?", first[:64]))
    return rows


def main():
    for d in (PAPERS, BLOGS):
        os.makedirs(d, exist_ok=True)
    only = sys.argv[1] if len(sys.argv) > 1 else "all"
    report = {"papers": [], "blogs": [], "skipped": SKIPPED}

    if only in ("all", "papers"):
        with cf.ThreadPoolExecutor(6) as pool:
            futs = [pool.submit(save_pdf, *j) for j in PDF_JOBS]
            for fut in cf.as_completed(futs):
                report["papers"].append(fut.result())
    if only in ("all", "blog"):
        for j in BLOG_JOBS:
            report["blogs"].append(save_blog(*j))

    report["size_mismatch"] = verify()
    report["first_page"] = first_page()

    with open(os.path.join(ROOT, "_fetch_l3_report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)

    for key in ("papers", "blogs"):
        rows = sorted(report[key], key=lambda r: str(r[0]))
        ok = sum(1 for r in rows if str(r[1]).startswith("OK") or r[1] == "已有")
        print("\n== %s: %d/%d ==" % (key, ok, len(rows)))
        for row in rows:
            if not (str(row[1]).startswith("OK") or row[1] == "已有"):
                print("  ✗ %-52s %s" % (row[0], row[3] if len(row) > 3 else row[1]))

    bad = report["size_mismatch"]
    print("\n== 大小核对: %d/%d 与远程一致 ==" % (len(PDF_JOBS) - len(bad), len(PDF_JOBS)))
    for name, why, _s, url in bad:
        print("  ✗ %-50s %s" % (name, why))

    print("\n== 抽首页（文件名 ↔ 首页首行，对不上就露馅）==")
    for name, pages, first in report["first_page"]:
        print("  %-46s %3s页  %s" % (name, pages, first))


if __name__ == "__main__":
    main()
