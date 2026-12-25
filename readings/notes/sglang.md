# SGLang（论文笔记）

> 论文：**SGLang: Efficient Execution of Structured Language Model Programs**
> 作者 / 出处：Lianmin Zheng\* · Liangsheng Yin · Zhiqiang Xie · Chuyue Sun · Jeff Huang · Cody Hao Yu · Shiyi Cao · Christos Kozyrakis · Ion Stoica · Joseph E. Gonzalez · Clark Barrett · Ying Sheng\*（Stanford + UC Berkeley + SJTU + Texas A&M；\* 共同一作）· **arXiv `2312.07104v2`**，2024-06-06
> 本地：[2312.07104-sglang.pdf](../papers/01-foundations-llms/2312.07104-sglang.pdf)（20 页 / 1.38MB）。**本地这份标着 *Preprint. Under review*** —— 是投会前那版，不是 camera-ready
> 归属：**L2 页脚 arXiv p155**（Agents 段位，钉「约束解码 FSM」）+ **L3 引用表 P0 第 2**（钉「W3 框架 / runtime」）。两处出处见 [目录.md](../../目录.md)
> 姊妹：L2 p155 同一段位还有 [Toolformer](../papers/01-foundations-llms/2302.04761-toolformer.pdf)（p160）—— 那篇管「模型怎么学会调」，这篇管「调起来跑得动」。11-768 侧已有精读：[toolformer.md](../../../CMU-11-768/readings/notes/toolformer.md)
> 笔记：2026-10-06。**按问题 → 方法 → 结果 → 缺口写，不逐段翻译。**

---

## 一句话

**SGLang 不是「更快的推理引擎」，是把「多调用的程序」本身当成工作负载来优化。**

全篇的立场是一句对照：vLLM / TGI / TensorRT-LLM 被优化成 *"reduce latency and improve throughput **without direct knowledge of the workload**"* —— **通用性正是低效的来源**。LM 程序里到处是**结构性冗余**（大量请求共享同一段前缀、约束解码下的下一步 token 其实是被文法定死的），而通用引擎看不见这层结构，只能一刀切。三个优化各挖一层：

| 优化 | 挖的是哪层冗余 | 节 |
|---|---|---|
| **RadixAttention** | **跨请求**共享的提示前缀 | §3 |
| **Compressed FSM** | **单次生成内**被文法锁死的多 token 路径 | §4 |
| **API speculative execution** | 黑盒 API 下**跨调用**重复计费的同一段上下文 | §5 |

**「Structured」在标题里不是修饰词**，是限定条件：这篇的所有收益都来自「程序有结构」，而这个结构恰好是通用 serving 层看不见的东西。

## 核心贡献（结论版）

### 1. 把 LM application 定义成可执行的 LM program

论文首先改变了优化对象：不是把一次 completion 当作唯一基本单元，而是把 agent、Tree-of-Thought、RAG、few-shot、multi-turn chat 等都视为 **多次 LLM 调用 + 控制流 + 结构化 I/O** 的 LM program。

这一步的意义是把原本散落在应用代码里的信息暴露给系统：哪些调用共享前缀、哪些分支可以并行、哪些输出受 schema 约束。没有这个工作负载抽象，后面的 runtime 优化就没有稳定的接口。

### 2. 提出 frontend–runtime co-design

SGLang 同时提供：

- 嵌入 Python 的 DSL / interpreter，用 `gen`、`select`、`fork`、`join` 等原语表达程序；
- 了解这些原语和依赖关系的 runtime，负责调度、缓存和约束解码。

核心不是“又一个 agent framework”，而是 **前端显式提供程序结构，后端利用程序结构执行**。例如 `fork` 可以告诉 runtime 哪些分支共享 prefix，frontend hint 可以帮助 radix tree 正确匹配；高层系统如 DSPy 也可以编译到这一层。

### 3. 给出三种与工作负载结构对应的优化

| 论文贡献 | 利用的结构 | 直接收益 |
|---|---|---|
| **RadixAttention** | 跨请求、跨分支、跨多轮对话的共享前缀 | 用 radix tree + LRU 保留并复用 KV cache，并配合 cache-aware scheduling |
| **Compressed FSM** | 约束输出中的唯一合法 token 路径 | 把连续 singular transitions 合并，一次 forward 生成多个 token |
| **API speculative execution** | 黑盒 API 多次调用之间重复的输入上下文 | 让第一次调用越过 stop 条件多生成，后续调用匹配并复用结果 |

三者覆盖了不同冗余层次：**跨请求的 prefill 冗余、单次 decode 的文法冗余、黑盒 API 的重复计费**。因此 SGLang 的贡献不是某一个 cache trick，而是一套“让 runtime 看见 LM program 结构”的方法。

### 4. 用多类 Agent workload 验证“程序级优化”

论文不是只在单一 completion benchmark 上报速度，而是覆盖 ReAct agent、Generative Agents、Tree-of-Thought、Skeleton-of-Thought、JSON decoding、multi-turn chat、DSPy RAG 和多模态任务。结果最高达到 **6.4× throughput**、**3.7× latency reduction**；cache hit rate 为 **50%–99%**，compressed FSM 单独带来约 **1.6× throughput**。

这些实验支持的不是“所有 LLM 都快 6.4×”，而是：当 workload 确实包含共享 prefix、并行分支或结构化约束时，专门知道 workload 的 runtime 能明显胜过通用 serving 层。论文还用 Chatbot Arena 的部署数据说明 RadixAttention 不是只在实验室有效。

### 贡献边界

- SGLang **不改变模型参数，也不直接提升模型回答质量**；它提升的是执行效率、延迟和成本。
- **6.4× 是最高值而非平均值**；没有共享前缀、没有约束、且 decode 占主导的长输出，收益会明显变小。
- cache-aware 调度可能造成 starvation；compressed FSM 仍有字符串到 token 的概率失真问题；compiler mode 不能处理 data-dependent control flow。

所以最准确的总结是：**SGLang 把 Agent 的程序结构变成 serving runtime 可以利用的优化信号，从而把“会调用”变成“能高效执行”。**

---

## 一、它把问题定义在哪儿

论文开篇劈成两个缺口，一个在编程侧、一个在执行侧：

| | 缺口 | 论文给的证据 |
|---|---|---|
| **编程侧** | LLM 非确定性 → 写 LM 程序要手工拼字符串、试 prompt、**脆弱的输出解析**、处理多模态、自己实现并行 | Fig 2 那个 essay judge，等价的 OpenAI-API 写法要 **2.1× 行数** |
| **执行侧** | **冗余计算与内存** | KV cache 请求结束就丢；约束解码一次只出一个 token |

它给这类程序起了个名字：**LM Programs** —— "using a program to schedule and control the generation processes of LLMs"。并给了两条共同属性：

1. **多次 LLM 调用 + 控制流夹在其间**；
2. **输入输出都是结构化的**。

第 2 条不是顺带说的 —— 它是「能组进既有软件系统」的前提，也是后面 compressed FSM 那一整节存在的理由（**有结构，才能被约束；能被约束，才有可压的路径**）。

---

## 二、Frontend：Python 内嵌 DSL（§2）

八个 primitives，全部：

| primitive | 干什么 |
|---|---|
| `gen` | 生成，结果存进变量；可带 `stop`、可带 `regex` 约束 |
| `select` | 从候选里选**概率最高**的一个（不是让模型生成再解析） |
| `+=` / `extend` | 往 prompt 状态追加 |
| `[var]` | 取生成结果 |
| `fork` | 把 prompt 状态复制成多份并行 |
| `join` | 合回来 |
| `image` / `video` | 多模态输入 |

**执行模型才是关键**：**prompt 被当成一条异步流**。`extend` / `gen` / `select` 都是非阻塞提交，每个 prompt 由一个 stream executor 在后台线程管；取结果的 `[var]` 才 block。论文自己的类比是 *"similar to launching CUDA kernels asynchronously"* —— 这句话就是**程序内并行**（`fork`）能真跑起来的原因，也是 §3 那个 "Frontend Hint" 能存在的前提。

定位上论文把自己摆得很清楚（Table 1）：LMQL / Guidance / SGLang 都是**低层**系统（直接操作 prompt），区别于 LangChain / DSPy 那种**高层**系统（预定义或自动生成 prompt）。**高层可以编译到低层** —— §6 拿 DSPy 的 RAG pipeline 当 benchmark，就是这句话的实证。

> SGLang 相对 LMQL / Guidance 多出来的就是 `fork` / `join` / `video`，以及**自己配套的 runtime**（LMQL 走 HF Transformers / llama.cpp，Guidance 走 llama.cpp）。论文把「自带 co-designed runtime」列为它能做后面那些优化的原因。

---

## 三、RadixAttention（§3）—— 全篇最核心

**要修的事**：`fork` 造并行副本、不同程序实例共享 system prompt、多轮对话共享历史 —— 这些场景在执行期产生**大量共享前缀**。而 "most state-of-the-art inference systems **recompute the KV cache for each request**"，请求一结束就把 cache 丢了。

**做法**：把 KV cache 从「请求的临时产物」改成**跨请求的缓存**，用 **radix tree**（前缀树的空间高效变体，边可以标成变长序列）管 token 序列 → KV cache tensor 的映射。

| 机制 | 做法 | 为什么这么定 |
|---|---|---|
| **驱逐** | LRU，**先驱逐叶子** | 叶子先走，公共祖先就能继续被其他请求共享 |
| **并发保护** | 每节点带**引用计数**，被在跑的 batch 用着的不可驱逐 | continuous batching 下不能抽走在用的 |
| **内存** | **不预分配固定 cache pool**；cached tokens 与 running requests **共用同一个池**，动态分配 | 等待请求一多，系统会**驱逐全部缓存换更大 batch** |
| **调度** | **最长共享前缀优先**（longest-shared-prefix-first） | 见下方定理 |
| **前端配合** | `fork` 时前端**先发 prefix 当 hint**，再发其余 | 论文原话：*"This 'Frontend Hint' simplifies runtime scheduling and matching, **exemplifying the benefits of frontend-runtime co-design**"* |
| **存储位置** | 树结构放 **CPU**，维护开销可忽略 | |

**Theorem 3.1（离线最优）**：对一个 batch，**按 radix tree 的 DFS 顺序访问**即得最优 cache hit rate（cache 容量 ≥ 最长请求长时）。而最长共享前缀优先**等价于** DFS 顺序。在线情形 DFS 会被打乱，但论文说调度仍近似 DFS 行为。

几个工程判断值得单独记：

- **兼容** continuous batching / paged attention / tensor parallelism；张量并行下每 GPU 各存分片，**不需要额外同步**（树操作一样）。
- **多模态**：对输入图像**取哈希**当 radix tree 的 key —— 同一张图的问题序列就能复用图像 token 的 cache。这是把「前缀共享」从文本推广到任意模态的一个通用套路。
- **overhead 见 §七**，低到论文说「所以默认开」。

---

## 四、Compressed FSM（§4）—— 约束解码

**要修的事**：regex → FSM → 逐 token 把非法 token 概率置零，**一次只出一个 token**。可 `{"summary": "` 这种**常量串**，每一步都只有一个合法的下一 token —— 本来**一次 forward pass 就该出完**，却要拆成好几步。

**做法**：把字符级 FSM 上相邻的 **singular transition edge** 递归合并。

> **singular transition edge** 的定义（附录 B.1，两条**同时**满足）：① 源节点只有**一个**后继；② 边上只有**一个**可接受字符/串。
> **compressed edge**：由 `(e₀, e₁, …, e_k)` 压成，当且仅当 `e₁…e_k` 全是 singular transition edge；文本是各边文本的拼接。

压完就能 **Jump Forward**：一次 forward pass 吃掉整条压缩边上的多个 token。

**三个实现细节，缺一个都不成立**：

1. **FSM 建在字符 / 字符串上，不建在 token 上。** 论文点明难点：约束是字符串写的，模型吃的是 token，而**串↔token 的映射不是一一对应**的。
2. **压缩后必须 retokenization**（B.2）。`{"summary": "` 按 tokenizer 只能切成 `{"` / `summary` / `":` / `_`，**不能随便切**（比如切成 `{"` / `summa` / `ry` / `":_`）——直接按字符分块会改变原意。做法是拿**原 tokenizer 重切**前面的文本 + 压缩边文本。论文说这笔开销不大。
3. **状态机要预处理一次、给整个 batch 复用。** 消融：每请求重做预处理会让吞吐**掉 2.4×** —— 而压缩本身带来的收益只有 **1.6×**。**不缓存预处理，加速就被吃光还倒欠。**

**一个论文自己承认没解的洞（B.3，概率失真）**：串↔token 的鸿沟会**扭曲概率分布**。论文的例子很具体：regex 写 `Excellent|Above Average|Fair|Below Average` 时，runtime 可能把 `A` 错映射到 `Above Average` —— 因为 `Above Average` 落在一条**压缩边**上。算准每个选项的概率要对**所有能导出该选项的 token 序列**求和，代价高。论文给的 workaround 是**把候选或 regex 直接写进 prefill prompt**，但明说 *"doesn't solve the underlying issue"*。

---

## 五、API speculative execution（§5）

前两节都要改模型推理过程，只对**开放权重**成立。闭源 API 只有黑盒 endpoint，于是换一条路。

**要修的事**：一个程序里多个 `gen` = 多次 API 调用 = **同一段上下文按 input token 反复计费**。论文的例子：

```python
s += context + "name:" + gen("name", stop="\n") + "job:" + gen("job", stop="\n")
```

两次调用，`context` 的 input token 费要付两遍。

**做法**：第一次调用**忽略 stop 条件**多生成几个 token，interpreter 把多出来的留住，后面的 primitives 去**匹配复用**。论文的限定很诚实：*"In certain cases, **with careful prompt engineering**, the model can correctly match the template with high accuracy"* —— 这是个**有条件的**优化，不是普适的。

效果：抽三个字段的例子，input token 成本降到约 **1/3**。

---

## 六、附录 D：Compiler mode（第二节之外的另一种跑法）

除了主文的 interpreter 模式，程序还能 **trace 成计算图 IR** 再交给 graph executor。

- IR 节点类型：`ConstantText` / `Argument` / `Gen` / `Select` / `Variable` / `Fork` / `GetForkItem` / `Join`。
- 两类依赖：**intra-stream**（同一流内顺序）+ **inter-stream**（跨流取值要同步，`fork` 引入这类）。
- 生成方式：**tracing** —— 用抽象参数跑一遍程序，动态构图。
- **局限（论文自己列的）**：这个做法**只适用于没有 data-dependent control flow 的程序**，列为 future work。

**D.2 那个 case study 要看清楚**：*code movement for improving prefix sharing* —— 把 `"Here is a question + {question}. Please act as a math expert..."` 调成 `"Please act as a math expert... Here is a question + {question}."`，让**常量前缀变长**。

> ⚠️ 论文自己标注这是 **aggressive optimization，不严格保持原计算**。
> **要和 §6.1 那句放在一起读**：*"Unless otherwise stated, we do not turn on optimizations that **will change the computation results** so that all systems compute the same results."* —— 主文对比的公平性是这么守住的，而 D.2 这类优化被划在**另一档**。抄这个技巧时别顺手把它算进「无损优化」。

---

## 七、结果

**Baselines / 环境**：Guidance v0.1.8（llama.cpp 后端）· vLLM v0.2.5（默认 API server）· LMQL v0.7.3（HF Transformers 后端）。Llama-2 7B/70B · Mixtral-8x7B · LLaVA-v1.5-7B · LLaVA-NeXT-34B，另有 GPT-3.5 测 API 那条。A10G（24GB）为主，部分 A100(80GB)；大模型走张量并行。

**指标口径值得注意**：吞吐量的是 **programs per second（p/s）** —— **程序实例数/秒**，不是 token/s。因为优化的对象是"程序"，不是"token 流"。

| 结果 | 数字 |
|---|---|
| 吞吐 / 延迟 | 最高 **6.4×** / 最高降 **3.7×** |
| Cache hit rate | **50%–99%**；cache-aware 调度平均达到**最优的 96%** |
| RadixAttention overhead | ShareGPT 100 请求共 74.3s，树管理只占 **0.2s（<0.3%）** |
| Compressed FSM | 吞吐 **1.6×**；不做预处理复用 → **低 2.4×** |
| 多模态（Table 2） | LLaVA-v1.5-7B `0.18 → 1.15` image/s；LLaVA-NeXT-34B `0.02 → 0.10` frame/s |
| **生产（Chatbot Arena 一个月）** | LLaVA-Next-34B 命中 **52.4%**、Vicuna-33B **74.1%**；Vicuna-33B 首 token 延迟平均降 **1.7×** |

**逐 benchmark 的归因**（§6.2，这部分比总分有用）：MMLU 复用 5-shot 例子；HellaSwag 是**两级共享**（few-shot 例子 + 多选项共享的题干前缀）；ReAct / generative agents 复用 agent 模板与前序调用；ToT / SoT 靠程序内并行；JSON 靠 compressed FSM；多轮对话复用历史。

> **一条限制被论文自己点破**：**多轮对话长输出几乎没有加速** —— *"because there is not much sharing between different chat sessions and the decoding time dominates"*。KV 复用省的是 **prefill**，decode 主导时就摊薄了。短输出那档才明显。

**消融（Fig 8c）**：`No Cache` / `No Tree-Structure`（改用平表缓存）/ `FCFS Schedule` / `Random Schedule` / `No Frontend Parallelism` / `No Frontend Hint` / 全开。结论是**每一项都必需** —— 其中 `No Frontend Hint` 和 `No Frontend Parallelism` 掉分，直接支撑了 co-design 那句话。

---

## 八、四条容易记错 / 值得记的

1. **"6.4×" 是跨 benchmark 的最大值，不是平均。** Fig 5 / 6 / 7 / 12 都是 **normalized** 条形图（SGLang 归一为 1.0）。别当平均加速抄。
2. **SGLang 吃的是「结构」，不是「算力」。** 论文的立场是「引擎知道 workload 就能省」，所以收益集中在**有共享前缀 / 有文法约束**的程序上；反过来，一个没有共享前缀、没有约束、输出很长的程序，用它也没什么赚头。
3. **影响力有一条硬证据在脚注 3**：*"RadixAttention has been **partially integrated** as an optional experimental feature into the latest version of vLLM; therefore, we used an earlier version for comparison."* —— 所以对比用的 vLLM 是旧版，且**这条脚注同时是"打不过就抄"的证据**。血缘上：Lianmin Zheng / Ying Sheng 共同一作，和 vLLM、Chatbot Arena 是**同一条 LMSYS 血脉**（论文自己的生产数据就来自 Chatbot Arena）。
4. **两个没解的洞**：① `B.3` 的**概率失真**（压缩边上选项概率被扭曲，只给了 workaround）；② greedy cache-aware scheduling 会 **starvation**，论文列为 future work（*"We leave its integration with other fair scheduling methods as future work"*）。future work 还列了：跨内存层级（DRAM / Disk）、RadixAttention 里的 **fuzzy semantic matching**、更高层 primitives、compiler 的静态优化。

**§7 里一条值得记的对照**：PromptCache 做「前缀之外」的模块化复用，但 *"can impact accuracy by up to a **43% drop**"*。论文用这一条替自己划线：**复用要无损**。这和 §6.1 那句公平性声明是同一条原则的两次出现。

---

## 九、和这门课怎么接

### 9.1 最实的一处：L2 p168–169 那条经验法则，系统侧的根据在这儿

`w2-llms-for-builders.md` 把 L2 p168–169 记成：

> **Add sequentially，别打 KV cache**：往窗口**前面**插东西会改所有位置编码，整段 cache 作废。追加在尾部。

这条是**这篇论文的 RadixAttention 在工程上逼出来的**：cache 按**前缀**匹配共享，所以**改前缀 = 整段 cache 落空**。p168 那句不是玄学，可测量的代价就是这篇那 6.4×。

**反过来说也成立**：D.2 那个 *code movement* 之所以算 aggressive optimization，正是因为它**故意改变 prompt 顺序去换更长的共享前缀** —— 用「不保证同分布」换 cache 命中。同一把刀的两面。

### 9.2 第二处：11-768 L02 的约束解码那条线，这篇是上游

11-768 的 [lecture-02-tool-use.md](../../../CMU-11-768/readings/notes/lecture-02-tool-use.md) §三 讲 L02 p26–35 的 constrained decoding，底本是 **XGrammar**，并明确写了「XGrammar 是 **vLLM / SGLang 里的组件**」。

那么时间线是：**这篇 §4 的 compressed FSM（2023-12 / 2024-06）→ XGrammar（MLSys 2025）**。两边讲的是**同一个机制**——按文法逐候选 token 决定留或 mask——而这篇的增量是 **Jump Forward（一次出多个 token）**，XGrammar 那篇的增量是**把词表切成两类以降低检查开销**。

> L02 笔记 §三 留了一个**待填**问题：*「手写 harness 到底要不要自己实现约束解码，还是交给推理引擎（outlines / XGrammar）？」* 这篇给了**引擎侧的答案**：约束解码在 runtime 里**默认开也几乎不要钱**（<0.3% overhead），而且它比逐 token 快 1.6×。手写那侧要自己答的是另一半（schema 写对 + 解析失败要报错）。

### 9.3 第三处：agent loop 的系统视角

ReAct 那个 `Thought → Action → Observation` 循环，**在系统眼里就是一个反复扩前缀的多调用程序**：每步都往上下文尾部追加，前缀越滚越长，且大量实例共享同一段 agent 模板。

这正是 §6.2 里 ReAct / generative agents 两个 benchmark 在做的事（*"we extract the traces from the original papers and replay them"*）。**11-768 从研究侧问「为什么 reasoning 和 acting 必须交替」；这篇从系统侧问「这么交替之后，怎么才跑得起量」。**

### 9.4 其余接口

| 接口 | 关系 |
|---|---|
| **[L02](../../slides/lecture02.pdf) p155 → 本页** | L2 只钉了「约束解码 FSM」这一条；本页把它放回全篇，另外两条（RadixAttention / API 投机）课件没提 |
| **[L03](../../slides/lecture03.pdf) P0 第 2** | 课程接口是「W3 框架 / runtime」—— 这篇确实是 W3 的地基：框架要落地就得有能跑多调用的 runtime |
| **[L03](../../slides/lecture03.pdf) p27–29 Contextual Retrieval** | 改 chunk 前缀 = 改 cache 命中，同一把刀 |
| **L2 p119–147 Inference** | 那段的 prefill / decode 划分、roofline、投机解码是**单请求**视角；这篇是**跨请求**视角。两段接起来才完整 |
| **DSPy → SGLang（§6）** | 高层 DSL 编译到低层 DSL 的实例；DSPy RAG pipeline 在论文里是 benchmark 之一 |
| **11-768 [toolformer.md](../../../CMU-11-768/readings/notes/toolformer.md)** | 同一段位（L2 p155 vs p160）：Toolformer 管「该不该调」的训练信号，这篇管「调起来跑得动」 |

**一句话对比**：Toolformer 让模型**学会**调工具；SGLang 让这些调用**跑得起量**。**都是 L2 p155 那一格，一个管上游一个管下游。**

### 9.5 不做

不啃这篇的 references；不追 SGLang 代码仓（`sgl-project/sglang`）的当前实现 —— 这篇是 **2024-06 的 preprint**，两年来 runtime 侧改动很大（compressed FSM 后来被 XGrammar 一类方案取代、RadixAttention 进了 vLLM），**读这篇是拿它的三个优化思想，不是拿它的当前性能数字**。
