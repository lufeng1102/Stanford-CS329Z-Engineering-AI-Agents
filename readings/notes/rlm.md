# Recursive Language Models（论文笔记）

> 论文：**Recursive Language Models**
> 作者 / 出处：Alex L. Zhang · Tim Kraska · Omar Khattab（MIT CSAIL；通讯为 Zhang 与 Khattab）· **arXiv `2512.24601v3`**，2026-05-11
> 本地：[2512.24601-recursive-language-models.pdf](../papers/01-foundations-llms/2512.24601-recursive-language-models.pdf)（43 页 / 9.94MB）。**本地这份标着 *Preprint.*** —— 不是 camera-ready
> 归属：**L2 页脚 arXiv p172**（Agents 段位，钉「与 compaction 并列」）+ **L3 引用表 P0 第 3**（钉「W4 memory」）。两处出处见 [目录.md](../../目录.md)
> 姊妹：同段位的 [sglang.md](sglang.md)（L2 p155 / P0 第 2）—— 那篇管「多调用怎么跑得起量」，这篇管「长 context 怎么根本不进窗」。**两篇的接口是这篇第四节那条阻塞 + 无 prefix cache 的限制。**
> 已有课采笔记：[w2-l2-recursive-lms.md](../blogs/w2-l2-recursive-lms.md)（2026-09-29，9 行，扫读级）
> 笔记：2026-10-06。**按问题 → 方法 → 结果 → 缺口写，不逐段翻译。**

---

## 一句话

**RLM 不把长 prompt 喂进神经网络，而是把它放进外部环境当一个变量，让模型写代码去查看、切分，并递归地在切片上调用自己。**

论文原话是全篇的题眼：

> *arbitrarily long user prompts should **not** be fed into the neural network (e.g., Transformer) directly but should instead be treated as **part of the environment** that the LLM is tasked to symbolically and recursively interact with.*

对外接口**不变** —— 收一个任意长字符串、吐一个字符串，所以它自称 *"an abstracted 'language model' without context limitations"*。要同时无界的是三件事（§2）：

| 目标 | 记号 |
|---|---|
| 输入 | `\|P\| ≫ K`（K = M 的窗口） |
| 输出 | unbounded output tokens |
| **语义工作量** | **unbounded semantic horizon** —— 能做 `Ω(\|P\|)` 甚至 `Ω(\|P\|²)` 的语义工作 |

第三条是这篇真正想争的东西，也是它和一切「省 context」方案的分界线。

**立场**：论文把这件事定位成 **inference-time scaling 的一条新轴**，和 reasoning models 平行 —— 理由引的是 Merrill & Sabharwal：reasoning 那条路不只带来实验增益，还带来**相对 vanilla Transformer 的表达力提升**。RLM 想当第二条这样的轴。

## 核心贡献（结论版）

这篇论文的贡献可以压缩成四点：

1. **重新定义长上下文问题。** 长上下文不只是把 Transformer 的窗口做大，也不只是不断压缩历史；当任务需要密集访问输入时，所需的 semantic work 会随输入长度线性甚至二次增长。因此，“有效上下文窗口”不是模型的固定属性，而是**任务复杂度 × 输入长度**的函数。S-NIAH、OOLONG 和 OOLONG-Pairs 的 O(1)、O(n)、O(n²) 对照，把这个判断变成了可测的实验问题。

2. **提出 RLM 这一 inference-time scaffold。** 原始 prompt 被放进 REPL 作为外部变量，根模型只看到常量大小的元数据；模型通过代码查看、切分、变换 prompt，并把中间结果和最终答案保存在 REPL 变量中。这样输入和输出都可以超过根模型的上下文窗口，且不需要修改基础模型架构。

3. **把 symbolic recursion 作为表达力增量。** REPL 程序可以在循环中动态调用 sub-LM / sub-RLM，并对切片结果继续组合，因而能发起 `Ω(|P|)` 甚至 `Ω(|P|²)` 次语义处理。这是 RLM 相对于普通 CodeAct、检索代理和“显式委派几个子任务”的关键区别：仅有 `Exec` 与 `sub-LLM` 工具、但不能由程序组合调用，并不足以实现这种表达力。

4. **用实验证明收益，同时明确边界。** RLM 能处理 10M+ token 输入；GPT-5 在 OOLONG-Pairs 上从 base 的约 0.1 F1 提升到 depth 1/2/3 的 58.0/65.5/76.0，说明递归对信息密集型任务确实有增量价值；小规模训练的 RLM-Qwen3-8B 也获得约 28.3% 的跨任务中位提升。但收益并不普遍：递归深度不一定越高越好，弱模型会出现语法错误和错误传播，失败轨迹会造成成本尾部，REPL 的安全、同步调用延迟和 guardrail 仍是工程瓶颈。

### 贡献边界

- RLM 主要是**推理时脚手架**，不是新的基础模型架构。
- 它不等于简单的 context offloading：把文本放到文件里只是存储外置；RLM 的关键是 prompt 的 symbolic handle 加上可编程递归。
- 它也不是 compaction 的替代摘要算法：compaction 假设部分早期信息可以安全丢弃，RLM 则尽量保留完整输入，把语义处理拆成多次调用。
- 论文摘要中的 26% / 130% / 13% 是评测基准上的中位数比较，不应理解为所有任务都提升；CodeQA、BrowseComp 等任务上，OpenCode 或 depth=0 可能更好。
- LongCoT 中不提供 decomposition hints 时，MATH 从 base 的 26.0 降至 5.6，说明“让模型自己发现分解方式”并不自动可靠。

---

## 一、它把问题定义在哪儿

**要打的靶**：frontier 模型窗口有限，而且在窗口**以内**也会 context rot。而 compaction（反复摘要）是当下最流行的通用解 —— 论文一句话把它判掉：

> *compaction is rarely expressive enough for tasks that require **dense access throughout the prompt**. **It presumes that some details that appear early in the prompt can safely be forgotten** to make room for new content.*

**这句话是本篇的立论根基，也是和 11-768 L03 的接点**：compaction 的问题不是压缩比不够，是它**赌了一个前提**。RLM 拒赌，改说「不能忘，但可以不入窗」。

**驱动场景**：*"LLMs begin to be widely adopted for long-horizon tasks, in which they must routinely process **tens if not hundreds of millions of tokens**."*

---

## 二、三个设计选择 —— 全篇最核心（§2）

论文很克制：它没说发明了多少东西，而是给了 **Algorithm 1（RLM）vs Algorithm 2（一个 *"deceptively similar"* 却远没那么有表达力的对照）**。两者**都**有子调用、**都**有外部对象、**都**能执行代码。差别只在两处：**prompt 与中间值住在哪**，以及**递归发生在哪**。三个 Flaw 就是三条贡献：

| | Algorithm 2 的 Flaw | RLM 的做法 | 后果 |
|---|---|---|---|
| **1** | `hist ← [Metadata(actions), P]` —— **把 P 塞进上下文窗口** | 给 M 一个 **symbolic handle**，P 只作为 REPL 里的变量存在 | Flaw 1 一犯就继承了 M 的窗口上限，只能退回 compaction 这类启发式。论文点了名：*"Even though the scaffold can access external data with, say, a Search action, **it is bounded with respect to user input**"* |
| **2** | 用 `Finish` 动作**直接生成答案** | 答案可以取自 REPL 变量，也可以取自 LM | 看似无害，但**输出也就不能超过 M 的窗口** |
| **3** | 有 `Exec` 也有 `sub_LLM`，但**两者分开、不能程序化互相调用** | **symbolic recursion** —— REPL 里的代码能对 P 的程序化变换调用 M（可放在任意大的循环里），中间结果符号化保存 | Flaw 3 最要紧：只能委托「几个显式说出来的任务」，而写不出**遍历切片、launch `Ω(\|P\|)` 甚至 `Ω(\|P\|²)` 个进程**的程序 |

论文对第三点的原话：

> *it is not able to invoke the sub-LLM programmatically and hence can only delegate a few explicitly verbalized tasks rather than writing short programs that can, say, **loop over slices of the prompt and launch Ω(\|P\|) or even Ω(\|P\|²) processes** to understand or transform all parts of P.*

**「符号化」这个词承担了全部重量**：不是「让模型想一想」，是**让模型的推理以外的东西变成程序里的值**。

### 根窗口恒定 —— 脚注 2 是第二个题眼

每轮只把 stdout 的**元数据**（短前缀 + 长度）追加进 history。脚注 2：

> *This is key: **it forces M to rely on variables and sub-calls to manage long strings instead of polluting its window.*** 若每轮裁到 c 个 token，根模型至多 `K/c` 轮，**而每一轮可以 launch 任意多个子调用**。

脚注后半段还有一句自我限定很诚实：这不是根本限制（*"one could move the root horizon itself into a variable"*），但作者**故意**保留迭代上限。

---

## 三、Algorithm 1 的实际形态

```
state ← InitREPL(prompt=P)
state ← AddFunction(state, sub_RLM_M)          ← 把「调用自己」注册成一个函数
hist  ← [Metadata(state)]                       ← 只放常量大小的元数据
while True:
    code ← M(hist)
    (state, stdout) ← REPL(state, code)
    hist ← hist ∥ code ∥ Metadata(stdout)
    if state[Final] is set: return state[Final]
```

实现：**一个 Python REPL，所有工具（含 sub-LM / sub-RLM 调用）都以 module 形式可用**。初始 prompt 是 REPL 里的一个变量。LLM 循环直到给出最终答案 —— 答案**可以来自 REPL 变量，也可以来自 LM 自己**。REPL 的 `print` 会被**截断**，避免过早撑爆上下文。

三条配套：

- **system prompt**（附录 C）：告诉根模型 context 的类型、总字符数、分块长度、有一个吃 ~500K 字符的 `llm_query` 函数、**只能看到截断的输出**；
- **`FINAL(...)` / `FINAL_VAR(...)`** 收口 —— 区分「下一轮」和「最终答案」（这个机制后来成了附录 B 里的一条失败）；
- 记法 `RLM(model, depth=N)`，depth 0–3。**depth 0 = 无子调用；depth 1 = 能调 LLM；>1 = 能调 RLM**（即真正的递归）。默认 depth=1。

---

## 四、任务的复杂度三分法（§3）—— 方法论上的第二个贡献

论文先立一条判据，然后照着它设计 benchmark：

> *the **effective context window** of an LLM **cannot be understood independently of the specific task**. That is, more "complex" problems will exhibit degradation at **even shorter lengths** than simpler ones.*

所以任务要按**「处理复杂度随长度怎么涨」**来排：

| 任务 | 长度 | 复杂度 | 说明 |
|---|---|---|---|
| **S-NIAH** | 2¹³–2²⁰ | **O(1)** | 50 个单针检索；要找的信息**不随长度增长** |
| **OOLONG** (`trec_coarse`) | 131K | **线性** | 50 题；答案**依赖几乎每一行** |
| **OOLONG-Pairs**（本文自造变体） | 32K | **二次** | 20 题，要聚合**几乎每一对条目**；报 F1（答案是列表） |
| **BrowseComp-Plus (1K docs)** | 6M–11M | 文档数恒定但**多跳** | DeepResearch 式离线语料多跳 QA，150 实例 |
| **LongBench-v2 CodeQA** | 23K–4.2M | — | 代码仓理解，多选 |

论文用这条判据解释了 Figure 1 的分裂：**同样一个 GPT-5，S-NIAH 上能一路撑住，OOLONG-Pairs 上很早就崩** —— 因为「有效窗口」是**任务 × 长度**的函数，不是一个模型的固有属性。

> **这条判据比 RLM 本身更可迁移。** 它同时解释了 11-768 L03 p4 那个「单会话平均 77,922 token」为什么吓人 —— agent 历史是**线性到二次**那一档，不是 needlet 那一档。

---

## 五、结果（§4）

**基线**：Base · **CodeAct**(+BM25 / +sub-calls)（不把 prompt 外置，直接给 LM）· **Compaction agent**（满了就摘要；GPT-5 那组用 GPT-5-nano 压、GPT-5 出终答）· **OpenCode**(±context offloading) · **Claude Code**(±context offloading，配 Claude Opus 4.1，v2.0.0)。模型：**GPT-5**（medium reasoning，子调用走 **GPT-5-mini**）与 **Qwen3-Coder-480B-A35B**（成本按 Fireworks 计）。

**Table 1（GPT-5 组，摘）**：

| 方法 | CodeQA | BrowseComp+ | OOLONG | **OOLONG-Pairs** |
|---|---|---|---|---|
| Base Model | 24.0\* | 0.0\* | 44.0 | **0.1** |
| CodeAct (+ BM25) | 22.0\* | 51.0 | 38.0 | 24.7 |
| CodeAct (+ sub-calls) | 24.0\* | 0.0\* | 40.0 | 28.4 |
| Compaction agent | 58.0 | 70.5 | 46.0 | **0.1** |
| OpenCode (+ context offloading) | **64.0** | **94.0** | 52.0 | 4.8 |
| **RLM (depth=0)** | 58.0 | 88.0 | 36.0 | 43.9 |
| **RLM (depth=1)** | 62.0 | 91.3 | **56.0** | 58.0 |
| **RLM (depth=2)** | **66.0** | 92.0 | 56.5 | 65.5 |
| **RLM (depth=3)** | 58.0 | 92.0 | 58.0 | **76.0** |
| Claude Code (+ context offloading) | 62.0 | 84.0 | 48.0 | 6.5 |

（`*` = 撞上输入上限。）

**两条要如实记的**：

1. **OOLONG-Pairs 那一列是全篇最扎眼的** —— 所有 baseline 全在 **6.5 以下**（base 和 compaction 都只有 0.1），RLM(depth=1) 拿 **58.0**；而且**递归深度在这里单调涨**：43.9 → 58.0 → 65.5 → **76.0**。**这是「symbolic recursion 不是装饰」最干净的证据。**
2. **但 RLM 并非全胜。** BrowseComp+ 上 **OpenCode(+context offloading) 94.0 反超 RLM(d=1) 的 91.3**；CodeQA 上两者打平（64.0 vs 62.0）。抽象里的措辞是 **"median across the evaluated benchmarks"**，不是 uniformly。

**自报的总体结论**：GPT-5 上跨 benchmark **中位数 26%（vs compaction）· 130%（vs CodeAct with sub-calls）· 13%（vs Claude Code）**，成本相当。压过了模型窗口**一个数量级以上**的输入。

### 六条 Observation（§4 原文的编号）

| # | 内容 | 硬证据 |
|---|---|---|
| **1** | **能上 10M+ token 档**，且比其他 scaffold 平均便宜 | BrowseComp+ 上「GPT-5-mini 线性外推吃 6–11M token」= **$1.50–$2.75**，而 RLM(GPT-5,d=1) 平均 **$0.99**，且比 compaction / retrieval 基线高 **29%+**。OOLONG 上 depth=1 比 base 高 **28.4%**（GPT-5）/ **33.3%**（Qwen3-Coder） |
| **2** | **REPL 是长输入的必要条件；递归只在信息密集的输入上才给大收益** | Qwen3-Coder 在 **CodeQA 上 depth=0（66.0）打赢所有带子调用的变体**（56/54/44）。反过来说，OOLONG 那类任务上「不带子调用的消融**被迫用关键词启发式**」 |
| **3** | **退化是「长度 × 复杂度」的二元函数，RLM 退化更慢** | **`2¹⁴` 以上 RLM 稳定超过 GPT-5**。RLM 成本随任务复杂度同比涨，但**仍在 GPT-5 的同一数量级内** |
| **4** | **成本可比，某些情况比 base 还便宜** | 但**中位数便宜、平均更贵** —— 因为存在「RLM 找不到答案疯狂试」的**离群轨迹**（附录 F 的分位数图） |
| **5** | **超出「长上下文」这件事本身：RLM 能让推理更长** | 见下 Table 2 |
| **6** | **训练可跨域迁移，且有长度泛化** | 见第六节 |

**Table 2（LongCoT-mini，GPT-5.2）**：

| 方法 | Overall | MATH | CHEM | CS | LOGIC | CHESS |
|---|---|---|---|---|---|---|
| GPT-5.2 (base) | 38.7 | 26.0 | 37.0 | 40.4 | 53.6 | 36.6 |
| RLM (d=1) | 50.6 | **5.6** | 50.0 | 11.0 | 86.7 | 93.0 |
| RLM (d=1) **+ decomposition hints** | **65.6** | 32.0 | 52.0 | 46.0 | **99.0** | **99.0** |

**读法**：加提示后 RLM 是「**用 REPL 生成问题的图，程序化遍历每个节点，每节点一次子调用**」，全领域超过 base，整体 **+69.5%**。但**不加提示时 MATH 从 26.0 掉到 5.6** —— 论文没藏这个反向结果。**「RLM 能自己发现该怎么分解」这件事，在难任务上并不自动成立。**

### §5 三条关于轨迹的观察

- **首次分解很要紧。** RLM 常常能从错误的首次分解里**自己恢复**，但**首次分解仍预测整体成绩**。
- **在 system prompt 里给一条 RLM 轨迹示例，会同时提升成绩和首次分解质量 —— 哪怕那条示例和当前任务无关。**（Figure 4a）这是很实用的一条：示范的是**工作方式**，不是**答案**。
- **语法错误解释了 Qwen3-Coder 为什么怕深度。** RLM(Qwen3-Coder) 的轨迹语法错误显著更多（**即使最终答对的轨迹也更多**），而一旦开子 RLM 调用，**错误会被传播到子调用里** → 这正解释了它 depth 越高越差。

---

## 六、训练：第一个原生 RLM（附录 A）

**核心判断**（这是它能便宜的原因）：

> *though acting as an RLM appears to produce sophisticated behavior due to recursion, it can be sufficient to focus on improving **the root LM's ability to interact with the programmatic representation of the prompt** in the REPL and to discern when sub-calls are useful.*
>
> 理由：一条 RLM 轨迹可能极长（`Ω(\|P\|)` 个子调用），但**叶子子调用本质就是通用的 LLM 请求** —— *"the major hurdle is learning to operate as the **root** model."*

**配方（RLM-Qwen3-8B）**：

1. 用 Qwen3-Coder-480B-A35B 在 **750 条英文 LongBenchPro** 上跑 → 收 **2250** 条候选轨迹；
2. 去掉「得 0.0 分」或「不超过一轮」的 → **1072** 条；
3. **每个根轮次切成一条独立 SFT 样本**（输入 = 完整 history，输出 = 该步根模型的输出）；
4. 过滤掉超过 Qwen3-8B 窗口的轮次（近似为 **100k 字符**）；
5. **一个程序化纠错步** —— Qwen3-Coder 有明显模板错误：**16% 的轮次误用 `FINAL(answer)`**（该给 REPL 变量），**13% 把 `FINAL_VAR` 当最终答案**。打补丁后成绩大幅变好；
6. `prime-rl`，**batch 64 · 300 步 · 48 H100 小时**。

**结果**：对 Qwen3-8B **中位数 +28.3%**，成本低得多，**快 3 倍以上**（决策更好、犯错更少），且**跨域**（LongBenchPro → 四个评测任务）；三个长上下文任务上逼近 vanilla GPT-5。

**长度泛化（MRCRv2）**：用 **RLVR 在 32k–64k / 2-needle 切分**上训（150 步 · batch 128 · 每例 4 rollout · 每轮最多 4096 输出 token · 最多 20 次 RLM 迭代），**每 50 步在 512K–1M / 8-needle 上评测** —— 泛化过去了。

**论文自己的收尾姿势**：把 RLM 轨迹类比成 *"a form of reasoning"*，可以**用 bootstrapping 现有模型的办法训**（引 STaR / Quiet-STaR），并希望「训练原生 RLM」成为**一条新的 scale 轴**。

---

## 七、负结果（附录 B）—— 43 页里信息密度最高的一段

论文明说学 Redmon & Farhadi 的写法。五条：

| 失败 | 具体 |
|---|---|
| **同一条 system prompt 跨模型会出问题** | 必须给 Qwen3-Coder 单独加一句「别用太多递归子调用」—— 否则它对**基本任务**也发起 *"thousands of LM subcalls"* |
| **编程能力不足的模型当 RLM 会挣扎** | 本篇的实现全靠「在 REPL 里处理 context」，小模型（Qwen3-8B）直接不行 —— 所以才要后训练 |
| **输出 token 不够的 thinking 模型会挣扎** | Qwen3-235B-A22B 有正向结果（OOLONG 30% → 38%），但提升幅度小的原因是**多条轨迹在 thinking token 上撞到单次调用输出上限** |
| **没有异步 LM 调用就很慢** | 作者实现里**所有 LM 调用都是 blocking / sequential** |
| **区分「最终答案」和「思考」很脆** | 靠 `FINAL()` / `FINAL_VAR()` 标签。论文自比 *"intuition about structured outputs degrading performance"*，并说模型会**把自己的 plan 当最终答案吐出来** |

> **最后一条的解法论文说得很硬**：*"we also believe this issue should be **avoided altogether in the future when models are trained as RLMs**"* —— 也就是说 `FINAL()` 这个 harness 级的补丁，在原生 RLM 里应该消失。

**§7 的局限**：更难更自然的评测、guardrails 都**高度欠探索**；RLM 在既有 LM 上加了一层复杂度，*"may lead to unintentional side-effects like **exploding sub-call costs**"*；异步子调用 + sandboxed REPL 能大幅降 runtime 和成本，**但又加一层复杂度**。附录 F 那条要一起记：**中位数便宜、尾部（95 分位）暴涨**。

---

## 八、几条容易记错 / 值得记的

1. **这篇的标题词是 Latent/Recursive 里的 Recursive，但递归不是它唯一的机制。** Observation 2 自己拆开了：**外置（REPL）= 长输入的必要条件；递归 = 信息密集输入上的增益来源。** 两者是**分开的两句话**，别合成一句「递归让它能看长文」。
2. **「外置 context」不是这篇首创。** 论文自己在 §6 承认 CodeAct / 编码 agent 已经这么做了；也承认 Claude Code / OpenCode **能越过窗口**。这篇的增量是**符号化递归**（Flaw 3）—— 这也是 OOLONG-Pairs 那一列（6.5 → 58.0）之所以是核心证据的原因。
3. **`Ω(|P|²)` 不是修辞。** OOLONG-Pairs 就是**故意造出来考这个**的：要聚合的条目**随长度平方增长**，靠「挑几段读」不可能做对。**这是全文唯一一个现有方法集体归零的格子。**
4. **成本要按分位数看，不看均值。** 中位数比 base 便宜、均值更贵，同一个方法两个结论 —— 附录 F 的三张分位数/直方图就是为这个画的。照抄「RLM 更便宜」会翻车。
5. **§6 把自己放在哪**：两个正交方向 —— ① 改架构重训模型（RLM 不属于）；② **在 LM 外围搭 scaffold 隐式处理 context（RLM 属于这里**，*"all context window management is **implicitly handled by the LM itself**"*）。和「显式记忆层级」（MemGPT / Mem0 / G-Memory）的分界也在这句。和 ViperGPT / THREAD / ReDel / Context Folding / AgentFold 的分界是：**那些方法处理不了超出 base LM 长度的输入**；和 DisCIPL 的分界是：**DisCIPL 单步生成程序、不能从生成错误里恢复，而 RLM 靠持久 REPL 的执行反馈迭代 refine**。
6. **和博客笔记有两处对不上**（[w2-l2-recursive-lms.md](../blogs/w2-l2-recursive-lms.md)，2026-09-29 采集）：出处写 **NeurIPS 2026**，但本地 v3（2026-05-11）首页标的是 ***Preprint.***；作者序写 Zhang / **Khattab** / Kraska，PDF 首页是 **Zhang / Kraska / Khattab**（通讯 Zhang 与 Khattab）。**以 PDF 为准。**

---

## 九、和这门课怎么接

### 9.1 最实的一处：L2 p172–173 那句「与 compaction 并列」的根据在这儿

[w2-llms-for-builders.md](w2-llms-for-builders.md) 把 L2 p172–173 记成：

> **另一条哲学：Recursive LMs** —— 不把长文塞进同一窗口，让模型把 context 当外部数据递归调用自己。**和 compaction 并列，不是替换。**

**这句话现在有完整的论证了，而且只有一句**：compaction *"presumes that some details that appear early in the prompt **can safely be forgotten**"*。**RLM 拒绝的正是这个前提。**

所以两者的关系**不是快慢之争，是假设之争**：compaction 赌「早期细节可忘」，RLM 赌「不能忘，但可以**不入窗**」。L2 那张 p162 的「窗口里有什么」清单，配上 p172 的分岔，就是一个二选一。

### 9.2 和 11-768 L03 的对偶关系（这门课最值得并排读的一处）

11-768 L03（`lecture-03-long-context.pdf`）p45–51 整段讲 compaction，其中两处和这篇**正面咬合**：

| L03 | 本篇 |
|---|---|
| p47 把它形式化成**状态估计** `ŝ_t = C(H_t; B)` | RLM 直接**取消了这个估计** —— context 不进 `ŝ`，进 REPL 变量 |
| p50 **重复压缩漂移** `ŝ_{k+1} = C(ŝ_k ⊕ R_k)` —— compaction 的固有病 | RLM 绕开了它：**不压，所以不漂** |

**L03 讲问题的完整性和它的坑，这篇讲另一条路。** 建议按这个顺序读：先把 L03 p45–51 读透（知道 compaction 的病在哪），再读本篇 §2（看它怎么把病根拆掉）。

### 9.3 一个巧合，值得记：OOLONG 的作者里有 Neubig

本篇的核心 benchmark **OOLONG**（arXiv `2511.02817`，本地 [2511.02817-oolong.pdf](../papers/01-foundations-llms/2511.02817-oolong.pdf)）作者是 Bertsch / Pratapa / Mitamura / **Graham Neubig** / Gormley，CMU LTI —— **Graham Neubig 就是 11-768 L03 的授课老师**。

而且 L2 p163 的 **context rot** 用的也是 OOLONG：**同一个人在课上讲的问题，是这篇论文要打的靶子**，而 RLM 拿去打靶的评测集，也是这个人做的。11-768 的 [03-long-context/README.md](../../../CMU-11-768/readings/papers/03-long-context/README.md) 里没有 OOLONG（它不是 L03 的课件引用），但 **CS329Z 侧有** —— 两门课的材料在这里接上了。

### 9.4 和 SGLang 的接口：这篇的限制，正好是那篇的机会

[sglang.md](sglang.md) 里从博客笔记抄来的一句「嵌套调用是阻塞的、没 prefix cache」，在附录 B 里被**作者自己确认**了：

> *RLMs **without asynchronous LM calls are slow**. We implemented all sub-LM queries naively as **blocking / sequential** calls...*

而 SGLang §3 的 RadixAttention 要修的正是「大量请求共享同一段前缀却各算一遍」。**RLM 的 sub-call 是同一份 system prompt + 同一套 REPL 提示反复起，天然是 RadixAttention 的靶子。** 两个 P0 在这里接上：**一篇暴露了限制，一篇正是补这个限制的机制。**

> 顺带：SGLang §7 拿 PromptCache 的「准确率最多掉 43%」替自己划「复用要无损」这条线，而 11-768 侧刚补下了 `03-long-context/prompt-cache.pdf`。**这三份（SGLang / RLM / Prompt Cache）是同一组问题上的三种立场，值得一起翻。**

### 9.5 训练谱系上接着 Toolformer 那条线

Figure 3(a) 的标题就是 *"**rejection fine-tuning** Qwen3-8B on distilled RLM trajectories"*，而 §7 把 RLM 轨迹说成 *"a form of reasoning... which can be trained by **bootstrapping existing models**"* 并引 **STaR / Quiet-STaR**。

这就是 11-768 侧 [toolformer.md](../../../CMU-11-768/readings/notes/toolformer.md) §六 记的那条「**用模型自己的信号打分筛样本**」的线往下走了一代：Toolformer 用**似然**筛，RLM 用 **benchmark 得分 + 模板纠错**筛，MRCRv2 那条更是直接上了 **RLVR**。

### 9.6 其余接口

| 接口 | 关系 |
|---|---|
| **L2 p163 OOLONG / context rot** | 本篇把它当**核心评测集**用，并**造了二次复杂度的变体** OOLONG-Pairs |
| **L2 页脚 RULER** `2404.06654` | 本篇的 S-NIAH 直接取自 RULER，并把它当「最简单那一档」——「1M+ 能解 needle，却在更短的 OOLONG 上崩」 |
| **[L03](../../slides/lecture03.pdf) P0 第 3** | 课程接口是「W4 memory」。**注意 W4 就是 10/12 那一周** —— 这篇是那周的主读 |
| **L2 p149–173「LLMs for Agents」整段** | p172 是这段的收尾分岔：前面讲 context 里放什么（结构化 I/O · 工具调用 · 约束解码），p172 讲**可以不放** |
| **11-768 L01 那两列**（改模型 / 改 harness） | **RLM 主体是纯右列**（只改 harness，不动权重）；但附录 A 那个后训练又踩回左列 —— **和 ReAct / Toolformer 一样，是同时踩两列的那一类** |
| **11-768 [lecture-02-tool-use.md](../../../CMU-11-768/readings/notes/lecture-02-tool-use.md)** | 那篇的「子调用/委派」一节，与本篇 §2 的 Flaw 3 是同一件事的两个说法（一个是 design pattern，一个是表达力论证） |

### 9.7 不做

不啃这篇的 references（90+ 篇）；不追 `github.com/alexzhang13/rlm` 的当前实现 —— 这篇的 harness 层面（REPL 工具、prompt）**改动会很频繁**，而附录 B 自己就说了「异步实现能大幅改善且当前没做」。**读这篇是拿 §2 的三个设计选择和 §3 的复杂度判据，不是拿它的当前数字。**

**一句话对比**：SGLang 让**多调用跑得起量**；RLM 让**长 context 根本不进窗**。**前者优化执行，后者重新定义输入。**
