# CS329Z 作业代码

> 对应笔记：[../notes/w2-llms-for-builders.md](../notes/w2-llms-for-builders.md)  
> 阅读：Schluntz & Zhang [Building Effective Agents](../blogs/w2-anthropic-building-effective-agents.md)  
> 写于 2026-09-28。

**官方作业材料与本机工作副本**（实现与验收状态见各项记录）：

| 目录／文件 | 内容 |
|---|---|
| [hw1-harness/](hw1-harness/) | HW1 starter（2026-10-05 放出）+ 本机工作副本；冻结包见 [zip](hw1-harness-submission-20261030.zip) 与 [manifest](hw1-harness-submission-20261030.manifest.json)；[11/05完成核验与模块技术报告](../notes/hw1-completion-report-2026-11-05.md)：304项D通过，P2及live／本人使用／提交证据未闭环；[11/05学习报告](../notes/hw1-learning-report-2026-11-05.md)（七个知识块的原理、踩坑与迁移到 HW2 的六条） |
| [hw2-harness/](hw2-harness/) | **HW2 starter（2026-11-01 放出，handout v26.1.0）**：Harbor 任务结构、示例任务 `tasks/humaneval-0/`、`writeup/` 各节回答模板、[handout PDF](hw2-harness/cs329z_assignment2_evaluation.pdf)；来源、commit 与逐文件 SHA-256 见 [manifest](hw2-harness-20261104.manifest.json)，原始包 [zip](hw2-harness-20261104.zip) |
| [paper_video.pdf](paper_video.pdf) | Paper Video handout（6 页，2026-10-31 采集） |

下面的 Week 2 代码**不是**官网作业：这门课的 HW1 是邮件档案 harness，HW2 是自建评测任务。  
这里是 Week 2 阅读的手写实现：五种 workflow + 一条最小 RAG，控制逻辑写在 Python 里，LLM 只负责单次生成。

课上精神：不用 agent 框架，只用 chat completion。本目录默认 **mock LLM**，不联网、不烧 token。有 `ANTHROPIC_API_KEY` 时加 `--live` 才打真实 API。

| 目录 | 对应 |
|---|---|
| [w2-workflows/](w2-workflows/) | 提示词链 / 路由 / 并行化 / 编排器–工作者 / 评估器–优化器 |
| [minimal-rag/](minimal-rag/) | embedding → 检索 → 生成。先 DPR 档单向量，tfidf / dense 两档可换；七层全写好，端到端跑通 |

跑：

```bash
python3 w2-workflows/run_all.py
python3 w2-workflows/01_prompt_chaining.py

cd minimal-rag && python3 rag.py --inspect      # 不检索也能跑，自证脚手架
```
