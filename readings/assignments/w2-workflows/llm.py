#!/usr/bin/env python3
"""最小 chat-completion：mock 默认；--live 才打 Anthropic Messages API。

CS329Z 精神：不用框架。调用方只依赖 complete(prompt) -> str。

`--live` 要三样东西 —— **key / 端点 / 模型**。三样按同一个顺序找：

    ① 这套练习专用        ② 机器通用（Claude Code 那套）  ③ 用户配置           ④ 内置默认
    CS329Z_API_KEY        ANTHROPIC_API_KEY             ~/.cs329z-llm.json   —
    CS329Z_BASE_URL       ANTHROPIC_BASE_URL              "base_url"         官方 api.anthropic.com
    CS329Z_MODEL          ANTHROPIC_MODEL                 "model"            deepseek-v4-pro

② 里是 Claude Code 自己的变量名，**故意借来用**：机器上已经配好中转 / 自建代理时，
`--live` 不用任何额外设置就能跑（key 也认中转常用的 `ANTHROPIC_AUTH_TOKEN`）。
想让这套练习跟 Claude Code 分开走，用 ① 覆盖。

③ 放家目录，不放仓库 —— 仓库哪天 `git init`，明文 key 不该跟着进历史。

不知道实际会打哪去？`--live` 的第一行会打在 stderr（不打印 key 的值）：

    [llm] 端点 https://… · 模型 … · key 来自 ANTHROPIC_AUTH_TOKEN
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Protocol

ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
MESSAGES_PATH = "/v1/messages"
DEFAULT_MODEL = "deepseek-v4-pro" 
DEFAULT_CONFIG = "~/.cs329z-llm.json"


def user_config() -> dict:
    """可选的本机配置，默认 `~/.cs329z-llm.json`（`CS329Z_LLM_CONFIG` 可改路径）。

    三个键全可选：`{"api_key": "...", "base_url": "...", "model": "..."}`。

    文件不存在 / 不是 JSON / 不是对象 —— 一律当空配置返回，不报错：
    「没配」是常态，不是异常。也**不在仓库里找**，key 不该落在工作区。
    """
    raw = os.environ.get("CS329Z_LLM_CONFIG", "").strip() or DEFAULT_CONFIG
    try:
        data = json.loads(Path(raw).expanduser().read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def _pick(names: tuple[str, ...], config_key: str) -> tuple[str, str]:
    """先按顺序翻环境变量，再翻配置文件。返回 (值, 来源)；找不到是 ("", "")。"""
    for name in names:
        value = os.environ.get(name, "").strip()
        if value:
            return value, name
    value = str(user_config().get(config_key, "")).strip()
    return (value, DEFAULT_CONFIG) if value else ("", "")


def resolve_api_key() -> tuple[str, str]:
    """key 和它的来源。

    `ANTHROPIC_AUTH_TOKEN` 排在第二候选，因为**中转普遍用这个名字**而不是
    `ANTHROPIC_API_KEY`（Claude Code 自己也是读它）。
    """
    return _pick(
        ("CS329Z_API_KEY", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"), "api_key"
    )


def resolve_model() -> tuple[str, str]:
    """模型名和它的来源。借 `ANTHROPIC_MODEL`：Claude Code 走中转时这里跟着走。

    **模型名是跟着端点走的** —— 中转只服务它自己配的那几个，官方模型名打过去
    会 503 `model_not_found`。换端点通常也要一起换模型。
    """
    value, source = _pick(("CS329Z_MODEL", "ANTHROPIC_MODEL"), "model")
    return (value, source) if value else (DEFAULT_MODEL, "内置默认")


def resolve_endpoint() -> tuple[str, str]:
    """端点（完整 URL）和它的来源。

    给的是**基址**就补 `/v1/messages` —— 语义对齐官方 SDK 的同名变量：

        export CS329Z_BASE_URL=https://relay.example.com
        → https://relay.example.com/v1/messages

    已经带 `/v1/messages` 的完整端点也认，不重复拼。
    """
    base, source = _pick(("CS329Z_BASE_URL", "ANTHROPIC_BASE_URL"), "base_url")
    if not base:
        return ANTHROPIC_URL, "内置默认（官方）"
    base = base.rstrip("/")
    return (base if base.endswith(MESSAGES_PATH) else base + MESSAGES_PATH), source


def resolve_url() -> str:
    """只要地址，调试用 —— `python3 -c "import llm; print(llm.resolve_url())"`。"""
    return resolve_endpoint()[0]


class LLM(Protocol):
    def complete(self, prompt: str, system: str = "") -> str: ...


CompleteFn = Callable[[str], str]


class ScriptedLLM:
    """预设回复。list 按调用顺序；dict 按 prompt 是否包含 key 匹配（并行才稳定）。"""

    def __init__(self, replies: list[str] | dict[str, str]) -> None:
        self._queue = list(replies) if isinstance(replies, list) else []
        self._keyed = dict(replies) if isinstance(replies, dict) else {}
        self._lock = threading.Lock()
        self.calls: list[str] = []

    def complete(self, prompt: str, system: str = "") -> str:
        self.calls.append(prompt)
        hay = f"{system}\n{prompt}"
        with self._lock:
            for key, reply in list(self._keyed.items()):
                if key in hay:
                    del self._keyed[key]
                    return reply
            if self._queue:
                return self._queue.pop(0)
            raise RuntimeError(
                "ScriptedLLM 回复用尽。检查 workflow 是否多打了一次 complete。"
            )


class AnthropicLLM:
    def __init__(self, model: str | None = None, max_tokens: int = 1024) -> None:
        key, key_src = resolve_api_key()
        if not key:
            raise SystemExit(
                "没找到 API key。四选一：\n"
                "  export ANTHROPIC_API_KEY=sk-ant-...        # 官方\n"
                "  export CS329Z_API_KEY=...                  # 只给这套练习用\n"
                "  export ANTHROPIC_AUTH_TOKEN=...            # 中转常用这个名字\n"
                '  echo \'{"api_key": "..."}\' > ~/.cs329z-llm.json\n'
                "（去掉 --live 就回到 mock，不联网、不烧 token。）"
            )
        self._key = key
        self._key_src = key_src
        self._model = model or resolve_model()[0]
        self._max_tokens = max_tokens
        self._url = resolve_url()
        self._announce(key_src)

    def _announce(self, key_src: str) -> None:
        """把「实际打哪去」写在 stderr —— 401 / 503 全靠这一行定位。

        只在 --live 走得到这里，且只进 stderr，不会混进答案。
        **不打印 key 的值**，只打印它来自哪个变量。
        """
        print(
            f"[llm] 端点 {self._url} · 模型 {self._model} · key 来自 {key_src}",
            file=sys.stderr,
        )
        if self._key.startswith("sk-ant-") and "api.anthropic.com" not in self._url:
            print(
                f"[llm] ⚠ 官方格式的 key，端点却不是官方 —— "
                f"这个 key 会被送到 {self._url}，确认一下是不是你要的",
                file=sys.stderr,
            )
        # 反向的不配套：官方端点 + 非 claude 模型名。内置默认是给本机中转用的，
        # 端点一换回官方，这个默认就成了错的 —— 与其等 404 不如先说。
        if "api.anthropic.com" in self._url and not self._model.startswith("claude"):
            print(
                f"[llm] ⚠ 端点是官方，模型名却是 `{self._model}` —— 官方没有这个模型。"
                "换一个：export CS329Z_MODEL=claude-sonnet-5-5",
                file=sys.stderr,
            )

    def complete(self, prompt: str, system: str = "") -> str:
        body: dict = {
            "model": self._model,
            "max_tokens": self._max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system:
            body["system"] = system
        req = urllib.request.Request(
            self._url,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "x-api-key": self._key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"Anthropic HTTP {exc.code}: {detail[:400]}{self._hint(exc.code, detail)}"
            ) from exc
        parts = payload.get("content") or []
        texts = [p.get("text", "") for p in parts if p.get("type") == "text"]
        return "\n".join(texts).strip()

    def _hint(self, code: int, detail: str) -> str:
        """把最常见的两种失败翻译成一句能照做的话。

        HTTP 错误体本身是给机器看的；这一行是给人看的。
        """
        if code == 404 or "model_not_found" in detail:
            return (
                f"\n  ↑ 端点 {self._url} 不认模型 `{self._model}`。"
                "端点通常只服务自己配的几个模型名（换端点往往要连着换模型）："
                "\n    export CS329Z_MODEL=<这个端点支持的模型>"
            )
        if code in (401, 403):
            return (
                f"\n  ↑ {self._url} 拒了这个 key（来自 {self._key_src}）。"
                "key 要跟端点配套 —— 官方 key 配官方端点，中转 key 配中转端点。"
            )
        if code == 429:
            return "\n  ↑ 限流或额度用尽。等一下再跑，或用 CS329Z_API_KEY 换一个 key。"
        return ""


def extract_tag(text: str, tag: str) -> str:
    """取第一个 <tag>...</tag>。找不到就返回原文 strip，方便 mock 也跑通。"""
    start, end = f"<{tag}>", f"</{tag}>"
    i = text.find(start)
    j = text.find(end)
    if i < 0 or j < 0 or j <= i:
        return text.strip()
    return text[i + len(start) : j].strip()


def add_live_flag(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    parser.add_argument(
        "--live",
        action="store_true",
        help="调用 Anthropic API。默认用脚本化 mock。key / 端点 / 模型三样"
        "依次从 CS329Z_* 环境变量、ANTHROPIC_* 环境变量、~/.cs329z-llm.json 里找；"
        "跑起来第一行会打在 stderr 上。",
    )
    return parser


def bind_llm(live: bool, replies: list[str] | dict[str, str] | None = None) -> LLM:
    if live:
        return AnthropicLLM()
    if replies is None:
        raise ValueError("mock 模式必须提供 replies")
    return ScriptedLLM(replies)


def banner(title: str) -> None:
    print(f"\n=== {title} ===")
