#!/usr/bin/env python3
"""分块 + 逐块重试的 Range 下载器 —— 斯坦福直链在拥塞时会卡住个别长连接。

用法：
    python3 _fetch_slides_chunked.py <url> <输出路径> [块大小，默认 131072] [并发数，默认 32]

为什么还要第二个下载器：`_fetch_slides_ranged.py` 把文件切成 N 段、每段一个长连接，
2026-12-04 拉 lecture18/19 时多数段很快完成，但总有几段在 600 s 读超时后整段重来，
24 段里剩 4 段反复卡住。这个版本改成固定 128 KB 小块，每块单独 `curl --max-time 90`，
失败只重试那一块（最多 8 次），坏连接不会拖垮整份文件。

下完仍然要过「头 + 尾 + 页数 + 字节数」四连：
    head -c 4 out.pdf                # %PDF
    tail -c 32 out.pdf               # 含 %%EOF
    pdfinfo out.pdf | grep Pages
    stat -f%z out.pdf                # 与 Content-Length 相符

只用标准库 + 系统 curl。
"""

import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def remote_size(url):
    out = subprocess.run(
        ["curl", "-sI", "--max-time", "60", url], capture_output=True, text=True
    ).stdout
    for line in out.splitlines():
        if line.lower().startswith("content-length:"):
            return int(line.split(":")[1].strip())
    raise SystemExit("没拿到 Content-Length：\n" + out)


def fetch_chunk(url, start, end, path, tries=8):
    want = end - start + 1
    for _ in range(tries):
        subprocess.run(
            ["curl", "-s", "--max-time", "90", "-r", f"{start}-{end}", "-o", path, url],
            capture_output=True,
        )
        if os.path.exists(path) and os.path.getsize(path) == want:
            return
    raise SystemExit(f"块 {start}-{end} 重试 {tries} 次仍失败")


def fetch(url, out, chunk=131072, workers=32):
    total = remote_size(url)
    jobs = [(a, min(total - 1, a + chunk - 1)) for a in range(0, total, chunk)]

    with tempfile.TemporaryDirectory(prefix="chunkdl-") as tmp:
        paths = [os.path.join(tmp, f"c{i}") for i in range(len(jobs))]
        with ThreadPoolExecutor(workers) as ex:
            list(
                ex.map(
                    lambda jp: fetch_chunk(url, jp[0][0], jp[0][1], jp[1]),
                    zip(jobs, paths),
                )
            )

        written = 0
        with open(out, "wb") as f:
            for path, (start, end) in zip(paths, jobs):
                data = open(path, "rb").read()
                assert len(data) == end - start + 1
                f.write(data)
                written += len(data)

    if written != total:
        raise SystemExit(f"{out}: 拼接后 {written} 字节，远程 {total}")
    print(f"{out}  {written} / {total} bytes  ({len(jobs)} 块)")


if __name__ == "__main__":
    fetch(
        sys.argv[1],
        sys.argv[2],
        int(sys.argv[3]) if len(sys.argv) > 3 else 131072,
        int(sys.argv[4]) if len(sys.argv) > 4 else 32,
    )
