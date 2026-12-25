#!/usr/bin/env python3
"""按 1→5 顺序跑五种 workflow 的 mock 演示。"""

from __future__ import annotations

import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = [
    "01_prompt_chaining.py",
    "02_routing.py",
    "03_parallelization.py",
    "04_orchestrator_workers.py",
    "05_evaluator_optimizer.py",
]


def main() -> None:
    extra = sys.argv[1:]
    for name in SCRIPTS:
        print("\n" + "#" * 60)
        print("#", name)
        print("#" * 60)
        sys.argv = [str(HERE / name), *extra]
        runpy.run_path(str(HERE / name), run_name="__main__")


if __name__ == "__main__":
    main()
