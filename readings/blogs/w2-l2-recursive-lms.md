# Recursive Language Models

> 论文 arXiv [2512.24601](https://arxiv.org/abs/2512.24601)（博客写 NeurIPS 2026；**本地 v3 首页标的是 *Preprint.***）。作者序以 PDF 为准：Alex L. Zhang / Tim Kraska / Omar Khattab（通讯 Zhang 与 Khattab，MIT CSAIL）。  
> 博客：[alexzhang13.github.io/blog/2025/rlm](https://alexzhang13.github.io/blog/2025/rlm/)  
> 代码：[rlm](https://github.com/alexzhang13/rlm) · [rlm-minimal](https://github.com/alexzhang13/rlm-minimal)  
> 课：CS329Z Lecture 2 p172–173。采集：2026-09-29。**10/6 已精读论文，笔记见 [rlm.md](../notes/rlm.md)。**

一句话：让语言模型在给最终答案之前，递归调用自己（或其他 LM）。

## 方法

调用方仍是一次 `completion`。根模型只看到问题；超长 prompt 是 notebook 里的 Python 对象，可以 peek / regex / chunk-and-map / 摘要，并对任意字符串再开一层 LM 调用（实验深度 1）。用 `FINAL(...)` 或 `FINAL_VAR(...)` 收口。

这是 **context 问题**（怎么嚼这块大文本），不是人设计的任务图。和 compaction / 截断 / 摘要 agent 不同：根窗口保持小，单次调用不必吞下百万 token。

## 和课上的关系

L2 把 RLM 和 compaction **并列**：compaction 是「窗口满了压历史」；RLM 是「根本不把长文塞进同一窗口」。OOLONG（p163 context rot 那篇）上，RLM(GPT-5-mini) 在 >128k 的 `trec_coarse` 比直接 GPT-5 高 30+ 分；BrowseComp-Plus 1000 篇文档仍满分。拿掉嵌套调用大约掉 10 分。

限制：嵌套调用是阻塞的、没 prefix cache，延迟秒到分钟，花费和墙钟没有硬保证（**论文附录 B 自己确认了「没有异步调用就很慢」**）。PDF 落在 `../papers/01-foundations-llms/2512.24601-recursive-language-models.pdf`。

---

**2026-10-06 精读论文后的更正与补充**（完整笔记：[rlm.md](../notes/rlm.md)）：

- 上面这条「本周不精读论文，slides 点名即可」**作废** —— 10/6 已精读，并被列为 **P0 第 3 / W4 memory 主读**。
- **「BrowseComp-Plus 1000 篇文档仍满分」不准**：论文 Table 1 上 RLM(depth=1) 是 **91.3**（depth 2/3 为 92.0），不是满分。
- **「OOLONG 比直接 GPT-5 高 30+ 分」口径要小心**：Table 1 的 131K `trec_coarse` 上是 **56.0 vs 44.0**；「30+」那个差距出现在 Figure 1 的**更长**长度上（论文原话：`2¹⁴` 以上 RLM 稳定超过 GPT-5）。**引数字要带长度。**
- 论文真正的主张比上面这段更硬：**不是「递归」本身，而是三个设计选择** —— ① prompt 只作为 REPL 变量（不进窗），② 输出可以取自 REPL 变量，③ **代码能在任意大循环里程序化地调用子 LM**（`Ω(|P|)` 甚至 `Ω(|P|²)` 的语义工作）。第三点是它和 CodeAct / 子 agent 委派的真分界。
- 论文自报的总体数字：GPT-5 上跨 benchmark 中位数 **26%（vs compaction）· 130%（vs CodeAct with sub-calls）· 13%（vs Claude Code）**；**但并非全胜** —— BrowseComp+ 上 OpenCode(+context offloading) 94.0 **反超** RLM(d=1) 的 91.3。
