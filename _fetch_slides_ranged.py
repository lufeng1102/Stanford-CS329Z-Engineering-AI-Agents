#!/usr/bin/env python3
"""并发 Range 下载器 —— web.stanford.edu 的单连接只有 ~9 KB/s 且会静默截断。

用法：
    python3 _fetch_slides_ranged.py <url> <输出路径> [并发数，默认 8]

为什么需要它：`curl --max-time 180` 拉 5.7 MB 的 lecture12.pdf 只拿到 1.6 MB 就撞上限，
而 HTTP 状态仍是 200、`%PDF` 头也在——只看状态码会当成成功。服务器有
`Accept-Ranges: bytes`，切 8 段并发就能几秒取完。

下完仍然要过「头 + 尾 + 页数」三连：
    head -c 4 out.pdf                # %PDF
    tail -c 32 out.pdf               # 含 %%EOF
    pdfinfo out.pdf | grep Pages

只用标准库，不依赖 curl。
"""

import os
import sys
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def remote_size(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        if r.headers.get("Accept-Ranges", "").lower() != "bytes":
            raise SystemExit(f"{url} 不支持 Range，改用普通下载")
        return int(r.headers["Content-Length"])


def fetch_part(url, start, end, path):
    req = urllib.request.Request(
        url, headers={"User-Agent": UA, "Range": f"bytes={start}-{end}"}
    )
    with urllib.request.urlopen(req, timeout=600) as r:
        data = r.read()
    expected = end - start + 1
    if len(data) != expected:
        raise SystemExit(f"{path}: 拿到 {len(data)} 字节，应为 {expected}")
    with open(path, "wb") as f:
        f.write(data)


def fetch(url, out, nconn=8):
    total = remote_size(url)
    step = (total + nconn - 1) // nconn
    parts = []
    for i in range(nconn):
        start = i * step
        if start > total - 1:
            break
        parts.append((start, min(total - 1, start + step - 1)))

    with tempfile.TemporaryDirectory(prefix="rangedl-") as tmp:
        jobs = [(s, e, os.path.join(tmp, f"p{i}")) for i, (s, e) in enumerate(parts)]
        with ThreadPoolExecutor(nconn) as ex:
            list(ex.map(lambda j: fetch_part(url, j[0], j[1], j[2]), jobs))

        written = 0
        with open(out, "wb") as f:
            for _, _, path in jobs:
                with open(path, "rb") as pf:
                    f.write(pf.read())
                written += os.path.getsize(path)

    got = os.path.getsize(out)
    if written != total or got != total:
        raise SystemExit(f"{out}: 拼接后 {got} 字节，远程 {total}")
    print(f"{out}  {got} / {total} bytes  ({len(parts)} 段)")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    fetch(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8)
