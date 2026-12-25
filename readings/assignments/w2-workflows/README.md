# Week 2 · 五种 workflow（手写）

对照笔记里的选模式表。每个文件是一种模式：workflow 函数接受 `complete(prompt) -> str`，`main` 用脚本化回复演示控制流。

```text
w2-workflows/
├── llm.py                         ← mock / Anthropic Messages
├── 01_prompt_chaining.py          ← 固定顺序 + 程序化 gate
├── 02_routing.py                  ← 分类 → 专门下游
├── 03_parallelization.py          ← 分段 ∥ 投票
├── 04_orchestrator_workers.py     ← 中央 LLM 动态拆任务
├── 05_evaluator_optimizer.py      ← 生成 ↔ 评估循环
└── run_all.py
```

```bash
python3 run_all.py
python3 01_prompt_chaining.py --live   # 需要 ANTHROPIC_API_KEY
```

标准库 only。并行用 `ThreadPoolExecutor`。
