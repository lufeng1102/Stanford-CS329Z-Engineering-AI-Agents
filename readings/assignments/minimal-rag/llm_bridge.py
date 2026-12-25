"""复用 Week 2 那层的 chat-completion，不在本目录复制第二份。

`readings/assignments/w2-workflows/llm.py` 已经有整套约定：
默认 mock（`ScriptedLLM`，不联网、不烧 token），`--live` 才打 Anthropic Messages API。
这里只把隔壁那个目录挂到 sys.path 上。
"""

from __future__ import annotations

import sys
from pathlib import Path

_W2 = Path(__file__).resolve().parents[1] / "w2-workflows"  # 同属 readings/assignments/ 的邻居
if str(_W2) not in sys.path:
    sys.path.insert(0, str(_W2))

from llm import (  # noqa: E402
    LLM,
    AnthropicLLM,
    ScriptedLLM,
    add_live_flag,
    banner,
    bind_llm,
    extract_tag,
)

__all__ = [
    "LLM",
    "AnthropicLLM",
    "ScriptedLLM",
    "add_live_flag",
    "banner",
    "bind_llm",
    "extract_tag",
]
