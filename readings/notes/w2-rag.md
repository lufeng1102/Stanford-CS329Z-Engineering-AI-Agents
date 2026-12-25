# Week 2 · RAG + ColBERT

> 课：Wed Sep 30 · RAG（Lecture 3 slides **2026-10-01 挂出**，63 页，见文末「Lecture 3 slides 对照」；L2 末页预告「See you on Wednesday for RAG!」）  
> 精读：Lewis et al. [RAG](../papers/02-rag/2005.11401-rag.pdf)（NeurIPS 2020）；Khattab & Zaharia [ColBERT](../papers/02-rag/2004.12832-colbert.pdf)（SIGIR 2020）  
> 笔记：2026-09-29。先记下两篇的钉和对照；同日补 ColBERT 编码器 / MaxSim / 训练式，以及课表里还有没有同类。手写最小 RAG 另接。**2026-10-01 slides 挂出后补了文末一整节**（打分口径 / HNSW / RRF / Self-RAG / CRAG / Search-R1 这六处原来没有）。  
> 对照：Week 1 [w1-foundations-landscape.md](w1-foundations-landscape.md) 已点名 Retrieve→Augment→Generate；[w2-llms-for-builders.md](w2-llms-for-builders.md) 的 JIT / 预加载是检索之后那一层。

课表这讲：幻觉与 grounding、embedding / vector store、chunking、hybrid search、cross-encoder / ColBERT。从零搭一条 RAG。精读不问全文翻译，问三句：解决什么、方法钉在哪、手写那条用了哪一块。

两篇差一个月、都用 BERT + FAISS，但 **不在同一层**：ColBERT 管「这段该不该捞上来」，RAG 管「捞上来之后怎么生成、知识写在权重里还是写在索引里」。

```
RAG
  retriever  p(z|x)     ← ColBERT 整篇都停在这一层
  generator  p(y|x,z)   ← ColBERT 没有
```

---

## RAG：参数记忆 vs 非参数记忆

Lewis / Perez / Piktus 等，Facebook AI + UCL + NYU，NeurIPS 2020。原文：[2005.11401](https://arxiv.org/abs/2005.11401)。

### 解决什么

大模型把事实记在 **参数里** 之后三件事做不好：改世界知识要重训、说不出依据、知识密集型任务上会编。先前 REALM / ORQA 已经把可微检索接到抽取式 QA；这篇接到 seq2seq 生成——「NLP 的驮马」。

记忆劈成两半：

| | 存在哪 | 这篇里是什么 |
|---|---|---|
| **参数记忆** | 权重 | 预训练 seq2seq（BART-large） |
| **非参数记忆** | 可替换的文本索引 | 2018-12 Wikipedia，切成 21M 个约 100 词的 chunk；DPR 稠密向量 + FAISS MIPS |

系统叫 **Retrieval-Augmented Generation**：query \(x\) 先检索出潜在文档 \(z\)，生成器在 \(x\) 和 \(z\) 上产 \(y\)。\(z\) 当隐变量，对 top-\(K\) 做边缘化。retriever 和 generator **端到端** 用 \(-\log p(y|x)\) 一起训——**没有**「该检索哪篇」的监督。

### 方法钉在哪

两条边缘化，这是方法钉。

**RAG-Sequence** — 整段 \(y\) 共用同一篇 \(z\)：

\[
p(y|x) \approx \sum_{z \in \mathrm{top-}k} p_\eta(z|x)\, p_\theta(y|x,z)
\]

**RAG-Token** — 每个输出 token 可以换一篇：

\[
p(y|x) \approx \prod_i \sum_{z \in \mathrm{top-}k} p_\eta(z|x)\, p_\theta(y_i \mid x,z,y_{<i})
\]

分类任务（FEVER）把标签当成长度 1 的序列，两式等价。

零件：

- Retriever：DPR **bi-encoder**。\(d(z)=\mathrm{BERT}_d(z)\)，\(q(x)=\mathrm{BERT}_q(x)\)，\(p(z|x) \propto \exp(d(z)^\top q(x))\)。用 TriviaQA / NQ 上训好的 DPR 初始化和建索引。
- Generator：BART-large，把 \(x\) 和 \(z\) 拼起来解码。
- 文档编码器和解冻索引代价太大（REALM 那种周期性重建），他们 **冻住文档 BERT 和索引**，只训 query 编码器和 BART。

解码：Token 版能直接 beam。Sequence 版要对每篇 \(z\) 各做一次 beam，再对候选做边缘化（Thorough / Fast）。

### 结果里课上用的三句

1. 开放域 QA（NQ / WQ / CuratedTrec）SOTA，**生成** 超过「检索 + 抽 span」。答案不在任何 retrieved 文档里时，NQ 上仍有 11.8% 对——抽取模型是 0。
2. 生成比纯 BART 更具体、更多样、更少幻觉。Jeopardy 人工：RAG 更 factual 42.7% vs BART 7.1%。
3. **换索引就能换世界**：2016 / 2018 Wikipedia 热替换，「谁是某国总统」匹配年份约 70%，交叉年份掉到 4–12%。参数模型做不到这一点。

消融：可微检索优于冻住 retriever，也优于把 DPR 换成 BM25（FEVER 除外，实体重叠任务 BM25 更好）。Jeopardy 的 Hemingway 例子：生成 *The Sun Also Rises* 时文档 2 后验高，生成 *A Farewell to Arms* 时文档 1 高——非参数记忆把参数里已经存着的书名「拽出来」。

幻觉从哪来：只用参数记忆时，模型无法核对、无法更新。非参数记忆让生成 **有据可查、索引可换**。Grounding 不是「检索了就不会编」，是生成被条件在可检查的 \(z\) 上。

### 手写那条用了哪一块

Lewis 钉的是 **Retrieve → Augment → Generate** 的概率模型。中间 Augment 就是把 \(z\) 拼进生成器。

周三最小 RAG 用的是 **DPR 那一档**（一个 chunk 一个向量，余弦/内积）+ 一次生成，更接近 RAG-Sequence 的简化版：\(K\) 固定、不边缘化、不训 retriever、生成器先用 chat completion 而不是微调 BART。先把预加载跑通；HW1 后半再按 context engineering 改成 JIT（先搜再读）。

---

## ColBERT：token 级晚交互

Khattab & Zaharia，Stanford，SIGIR 2020。原文：[2004.12832](https://arxiv.org/abs/2004.12832)。Contextualized Late Interaction over BERT。

### 解决什么

不是「BERT 检索准不准」，是 **BERT 级精度和可上线延迟不能同时成立**。当时的做法是把 query 和 document 拼成一对，整段喂进 BERT，用 `[CLS]` 出一个分数。MS MARCO 上 MRR@10 能到 ~35–36%，但重排 top-1000 要 **10 秒级、约 \(10^4\times\) 的 FLOPs**。单向量 bi-encoder（DSSM / SNRM）能离线编码文档，但交互太粗，精度掉一截。

### 方法钉在哪

**Late interaction**：把「谁和谁交互」从整段一起进 Transformer，改成各自先编码，交互尽量晚、尽量便宜。

四种匹配范式（论文 Figure 2）：

| 范式 | 代表 | 交互粒度 | 文档能否离线编码 |
|---|---|---|---|
| (a) 单向量 | DSSM, SNRM, **DPR / RAG 的 retriever** | 一个 query 向量 · 一个 doc 向量 | 能 |
| (b) 早交互 | DRMM, KNRM | token 对，但编码器浅 | 否 / 弱 |
| (c) 全交互 | BERT cross-encoder | query+doc 一起做 attention | 否 |
| **(d) 晚交互** | **ColBERT** | **token 级，但在 BERT 之后** | **能** |

Query 和文档各自过 BERT，得到 **一袋 contextualized token 向量**（不是一个向量）。共享一个 BERT，用标记区分序列。

**Query** \(q = q_1 \ldots q_l\)：

\[
[\texttt{[CLS]},\; \texttt{[Q]},\; q_1,\ldots,q_l,\; \underbrace{\texttt{[MASK]},\ldots,\texttt{[MASK]}}_{N_q - l}]
\]

过 BERT，再过无激活线性层，压到 \(m\) 维（默认 \(m=128\)），然后 **L2 归一化**：

\[
E_q = \mathrm{Normalize}\bigl( W \cdot \mathrm{BERT}(q_{\mathrm{aug}}) \bigr) \in \mathbb{R}^{N_q \times m}
\]

\(N_q = 32\) 的 `[MASK]` 是 **query augmentation**：可微地扩词 / 重加权。拿掉它，MRR 明显掉。

**Document** \(d = d_1 \ldots d_n\)：`[\texttt{[CLS]},\; \texttt{[D]},\; d_1,\ldots,d_n]`。不过 mask、滤标点，同样 BERT + 线性 + L2：

\[
E_d = \mathrm{Normalize}\bigl( W \cdot \mathrm{BERT}(d) \bigr) \in \mathbb{R}^{|d| \times m}
\]

归一化之后，点积就是余弦：

\[
E_{q_i} \cdot E_{d_j}^{\top} \;=\; \cos(E_{q_i}, E_{d_j}) \in [-1,1]
\]

论文也试过负平方 L2（端到端检索用 \(L_2\) 版）。

**打分：MaxSim**（论文式 (3)）。每个 query token 在文档里找最像的那个 token，再把这些最大值加起来。交互层 **没有可训练参数**：

\[
S_{q,d} \;=\; \sum_{i \in [|E_q|]} \max_{j \in [|E_d|]} \; E_{q_i} \cdot E_{d_j}^{\top}
\]

直观：query 里每个词（带着它在问句里的上下文）去文档里「点名」最匹配的位置；整篇相关度 = 这些点名的总和。比单向量细（能对齐具体词），又比 cross-encoder 便宜（文档向量可预先算好）。

钉在三处：

1. **独立编码器 + 晚交互。** 文档离线过一遍 BERT；线上只编码 query 一次，再和已存的文档向量做 MaxSim。重排时 BERT 只吃短 query，不吃 \(k\) 对 \((q,d)\)。
2. **MaxSim 可剪枝。** 平均相似度不行（消融掉一截）；max 才让每个 query token 对准文档里的某个位置，也才能用 faiss 做近似最近邻，从全库直接取 top-k。
3. **Query augmentation + 压维。** 短 query pad 到 \(N_q=32\)。文档侧滤标点、线性层把维压到 \(m=128\)（可再压到 24 维，MS MARCO 只掉约 1 个点）。

**训练。** 三元组 \(\langle q, d^{+}, d^{-} \rangle\)。分别打分，pairwise softmax 交叉熵：

\[
\mathcal{L} \;=\; -\log \frac{e^{S_{q,d^{+}}}}{e^{S_{q,d^{+}}} + e^{S_{q,d^{-}}}}
\]

Adam，\(3 \times 10^{-6}\)，batch 32。BERT 微调整个编码器；线性层和 `[Q]` / `[D]` 从零训。

两条用法：

- **重排**：BM25 top-1000 → ColBERT 打分。相对 BERT-base 约 **170× 更快、14,000× 更少 FLOPs**，MRR@10 ≈ 34.9（BERT-base 原版 34.7，他们自己训的 BERT-base 36.0）。
- **端到端**：所有文档 token 向量进 faiss（IVFPQ）；每个 query token 取近邻，映射回文档，再对候选做精确 MaxSim。MS MARCO 全库 8.8M：**MRR@10 36.0，Recall@1000 96.8**，比只重排更高——BM25 漏掉的段落也能被捞回来。4 GPU 约 3 小时索引完。

消融（5 层 BERT 上）：单向量 `[CLS]` 点积、MaxSim 改成平均、去掉 query augmentation，都明显差于完整 late interaction。

### 手写那条用了哪一块

ColBERT 不是生成器，是 **retriever 的打分层**。课表把它放在 bi-encoder / cross-encoder 三选一：

| | Bi-encoder | **ColBERT** | Cross-encoder |
|---|---|---|---|
| 文档编码 | 一个向量 | **每 token 一个向量** | 不预计算 |
| 打分 | 一次点积 | **token 级 MaxSim** | 整对过 Transformer |
| 何时用 | 第一段召回，便宜 | **召回就要细对齐，又要能离线索引** | 只对很少候选精排 |

最小 RAG 先用单向量（RAG 的 DPR 档）。要补 hybrid search 时，再把 ColBERT 当第二段 retriever。代价是索引从「一篇一个向量」变成「一篇一袋向量」（MS MARCO 完整 128 维约 286 GiB，压到 24 维约 27 GiB）。

课上用它的那一块：**幻觉要 grounding 时，chunk 级余弦经常对齐不上具体短语；late interaction 是在不把每对都喂 BERT 的前提下，把匹配粒度拉回到 token。**

---

## 相同和不同

### 相同

1. **文档表示离线算、线上只编码 query。** 都是为了不把每一对 \((q,d)\) 送进巨大 Transformer。
2. **BERT 上下文向量 + FAISS。** 词汇 mismatch 靠 contextual embedding，全库检索靠向量索引，不是只重排 BM25。
3. **质量–代价权衡。** BERT cross-encoder 准但贵；单向量粗但快。两篇都想在中间找一个还能用的点。
4. **索引可替换。** ColBERT 换的是 passage 向量库；RAG 把这件事说成「更新非参数记忆 / 热替换世界知识」。
5. 时间线都在 2020，都站在「纯参数模型不够」这一边。

### 不同

| | ColBERT (SIGIR) | RAG (NeurIPS) |
|---|---|---|
| **任务** | Passage ranking：这段和 query 有多相关 | Knowledge-intensive **生成**：答案 / 问题 / 事实验证 |
| **输出** | 标量 \(S_{q,d}\) | 词序列 \(y\) |
| **检索交互** | **Token 级 late interaction**（每 token 一袋向量，MaxSim） | **文档级单向量**（DPR，ColBERT Figure 2(a) 那一档） |
| **生成交互** | 无 | BART 对拼接后的 \(x{+}z\) 做 **全交互**（类似 ColBERT 的 2(c)，但是在生成器里） |
| **「late」指什么** | BERT 之后才让 q/d token 相遇 | 不强调 late；强调 **隐变量边缘化** 和两种文档绑定（Sequence vs Token） |
| **训练** | \(\langle q,d^+,d^-\rangle\) pairwise softmax CE；交互层无参数 | \(-\log p(y|x)\)，\(z\) 无监督；冻文档编码器 |
| **要解决的病** | BERT 重排 10 秒、\(10^4\times\) FLOPs | 幻觉、无法引用、知识改不动 |
| **记忆观** | 不谈 parametric vs non-parametric | 全文主轴：权重里的事实 vs 索引里的文本 |
| **成功标准** | MRR@10、延迟、FLOPs、Recall@k | EM、BLEU/Rouge、factuality、换索引后对不对 |

容易混的一点：**RAG-Token ≠ ColBERT 的 token 匹配。** RAG-Token 是「生成第 \(i\) 个词时可以换一篇文档」；ColBERT 的 token 是「检索打分时 query 的每个词去文档里找最像的那个词」。一个在 generator，一个在 retriever。

另一点：RAG 的 retriever **可以**换成 ColBERT，论文没换，用的是 DPR。课表把两者并排，是因为这讲要过 **embedding / vector store / hybrid / cross-encoder / ColBERT** 这一整条 retriever 菜单，不是说 Lewis 用了 late interaction。

---

## 课表里还有没有同类

没有。CS329Z 是 agent 工程课，不是 IR 课。专门讲检索 / 生成接地的只有这两篇。后面不会再开一篇「第二个 ColBERT」或「RAG 续作」。

相近的，是 **同一根管子往后接**，不是同类论文。按像在哪一层分。

### 同一作者线（最像）

**DSPy**（Week 3 · [2310.03714-dspy.pdf](../papers/03-building-agents/2310.03714-dspy.pdf)）。Khattab 从 ColBERT 走到这里。ColBERT 钉的是 retriever 怎么打分；DSPy 把 retriever 当成一个 **module**（signature / 优化器），用数据调 pipeline，不再手写 prompt。不是检索论文，是「检索这块怎么被框架吃掉」。下周一精读。

### 同一接口 \(p(z|x)\)，但 \(z\) 不是 Wikipedia

这几篇都是「知识不写在权重里、要从外面捞」，只是捞的对象从 passage 换成了记忆 / 工具返回。

| 周 | 论文 | 和 RAG / ColBERT 差在哪 |
|---|---|---|
| 4 | [ReAct](../papers/03-building-agents/2210.03629-react.pdf) | Lewis 是 **先检索再生成**（pre-inference）。ReAct 是 **边想边搜**：检索变成工具调用。这就是 context engineering 说的 JIT，也是 HW1 后半。 |
| 4 | [MemGPT](../papers/03-building-agents/2310.08560-memgpt.pdf) | 非参数记忆从 Wikipedia 索引换成 **分页工作记忆**：窗口满了把历史换出、按需换入。RAG 的「换索引换世界」同一刀，用在对话上。 |
| 4 | [Mem0](../papers/03-building-agents/2504.19413-mem0.pdf)（扫读） | 结构化记忆当检索库，比 MemGPT 更偏产品。 |
| 4 | [Generative Agents](../papers/03-building-agents/2304.03442-generative-agents.pdf)（扫读） | 记忆流 + 检索自己的经历再反思。\(z\) 是个人史，不是文档库。 |

没有一篇再做 late interaction / MaxSim。课表把 ColBERT 放在 bi-encoder / cross-encoder **菜单**里，后面不再展开 IR。

### L2 页脚里、不在课表 Readings

这三篇已经下在 `readings/papers/`，但是 Image Credit，本周不精读：

- **OOLONG**（[2511.02817](../papers/01-foundations-llms/2511.02817-oolong.pdf)）：为什么不能把库全塞进窗口（context rot）——这是「必须检索」的机制，不是怎么检索。
- **Recursive LMs**（[2512.24601](../papers/01-foundations-llms/2512.24601-recursive-language-models.pdf)）：长文当外部数据，递归调用自己。和 RAG 一样把知识留在窗外，但是没有独立 retriever。
- **Toolformer**（[2302.04761](../papers/01-foundations-llms/2302.04761-toolformer.pdf)）：模型自己学何时调工具（含检索）。接到 Week 3 Tool Use，不是 Week 2 RAG。

REALM / DPR 单篇 / RETRO / Atlas / RAPTOR / GraphRAG：**课表 Readings 没有**。（2026-10-01 补：**Lecture 3 的 slides 引用了 REALM / DPR / RAPTOR / GraphRAG** —— 课表没收，课件点了名。已按「课件引用」另下，见 [目录.md](../../目录.md)#lecture-3-引用论文 与文末那节。）

评测（LLM-as-Judge、AutoLibra）、多 agent（AutoGen）、coding agent（SWE-agent）、优化（GEPA / MIPRO）——都不回答「这段该不该捞、捞上来怎么生成」。

**收口：** 课上这讲要过的菜单是 embedding / vector store / hybrid / cross-encoder / ColBERT。同类论文到此为止。下一跳是 **ReAct（检索当工具）** 和 **DSPy（检索当可优化模块）**，不是再读一篇 IR。本周手写最小 RAG 仍用 DPR 档；ColBERT 先当对照，不要换成 MaxSim。

---

## 接到本周和 HW1

| 流水线 | 用哪篇 |
|---|---|
| embedding → top-k → 拼进 prompt → 生成 | **RAG 的骨架**（DPR + 生成；先不微调 BART） |
| 要 token 级对齐、又要离线索引 | 把 DPR 换成 **ColBERT** |
| 只对 10–50 条候选精排 | cross-encoder（Nogueira BERT re-ranker；ColBERT 论文的贵基线） |

和 context engineering 的接口：Lewis 的 Retrieve→Augment→Generate 是 **pre-inference 检索**。JIT 是再加一层 agentic search——检索器还在，但是否捞、捞哪一块，交给工具循环。手写最小 RAG 先把预加载跑通；HW1 后半把「邮件档案全量进窗口」改成「先列目录 / 搜关键词，再读命中的几封」。

课上三句收口：RAG 解决「知识在权重里还是在索引里、生成如何条件于检索」；ColBERT 解决「检索打分要多细、多快」；两者接口是 \(p(z|x)\)，不是 \(p(y|x,z)\)。

---

## 先不写进这页的

- ~~手写最小 RAG 的代码：落在 [`../assignments/minimal-rag/`](../assignments/minimal-rag/)，不要等 10/5。~~ **已完成（10/2 核对）：七层全通，该目录 README 有验收表与四方对照。**
- DSPy / LlamaIndex 把 retriever 抽象成哪一层：Week 3 Frameworks。
- ~~未放出的 Lecture 3 slides：出了再对照，不编。~~ **2026-10-01 已挂出，对照写在上一节。**

---

## Lecture 3 slides 对照（2026-10-01 slides 挂出后补）

> `slides/lecture03.pdf`，63 页，Week 2 Wed Sep 30，Diyi Yang。来源与首页 Drive 链接见 [目录.md](../../目录.md)。  
> 课件自己给的学习目标（p9）：**learn how the RAG pipeline is built and where it breaks, what to index, and how to search it.**  
> 课件大纲（p3）：项目说明（2–8）· Why RAG（10–14）· RAG 管线（16–21）· 索引：chunking 与 contextual retrieval（23–39）· 检索：BM25 / DPR / ColBERT（41–55）· agentic RAG（57–61）· 失败模式（63–64）。  
> 课件点名的 25 篇论文已按「课件引用」另下，逐页对照表在 [目录.md](../../目录.md)#lecture-3-引用论文。**这一节只记课件有、本页原来没有的东西**，不重复上面两篇的精读。

### 六处补齐

**1. 打分口径（p45–46）—— 原来整页缺。** 评测一个 retriever 用哪几个数：

| 指标 | 定义 | 注意 |
|---|---|---|
| \(\mathrm{Hit@}k\) | 前 \(k\) 里**有没有**相关段落 | 位置不管 |
| \(\mathrm{Failed@}k\) | \(1-\mathrm{Hit@}k\) | 前 \(k\) 里一条相关都没有 |
| \(\mathrm{nDCG@}k\) | \(\mathrm{DCG@}k / \mathrm{IDCG@}k\)，其中 \(\mathrm{DCG@}k=\sum_{i=1}^{k}\frac{rel_{q,i}}{\log_2(i+1)}\) | 按名次打折，再用理想排序归一 |
| \(\mathrm{MRR@}k\) | \(\frac{1}{|Q|}\sum_q \frac{1}{\mathrm{rank}_q}\) | 第一条相关段落的排名；不在前 \(k\) 记 0 |
| \(\mathrm{Recall@}k\) | \(\frac{1}{|Q|}\sum_q \frac{|R_q \cap \mathrm{Top}_k(q)|}{|R_q|}\) | 该 query 的**全部**相关段落 |

本仓 `minimal-rag` 报的 hit@5 就是这个 Hit@k —— 课件把它列在最前面。

**2. HNSW（p37–38）—— 原来没有。** 向量检索：给定 query 向量，在 \(N\) 个 chunk 向量里取 top-\(k\)。精确搜索是暴力扫描、每 query \(O(N\cdot d)\)；ANN 是**拿一点召回换大量速度**，三条路：IVF（先聚类、只探最近的几个质心）、PQ（把向量压成短码）、**HNSW**（多层邻近图，从粗层贪心下降）。

HNSW 建图（p38 是 backup 页）：逐个插入；**随机**决定它出现在哪一层（多数节点只在 layer 0，少数到顶层）；每层连 \(M\) 个最近邻，**外加一条跨簇的启发式连边**——没有这条，贪心走法会被卡住。查：从顶层开始朝 query 贪心跳，跳不动就降一层。~\(\log N\) 跳、高召回。

**3. RRF（p49）—— 原来没有。** 混合检索的理由课件写得比「差不多」明确：**两种方法错法不同** —— BM25 漏改述（paraphrase），稠密检索漏稀有字面量（错误码、产品 ID）。所以两个都跑，再融两个排序表。**Reciprocal Rank Fusion 融的是名次不是分数**，这是它的关键：

\[
\mathrm{RRF}(d)=\sum_{r\in R}\frac{1}{k+\mathrm{rank}_r(d)},\qquad k=60
\]

好处是**不需要按语料调参**，且任意数量的检索器都能融（分数不可比，名次可比）。

**4. Self-RAG / CRAG / Search-R1（p57–59）—— 原来一个都没有。** 这是课件的转折点，p56 那句是本讲的枢纽：

> Everything so far answers one question well. **None of it decides whether to retrieve, what to ask, or when to stop.**

三个决策：(1) 检索还是直接答；(2) 发什么 query；(3) 结果够不够好。三篇各占一个位置：

| | 钉什么 |
|---|---|
| **Self-RAG**（Asai et al., 2024） | 学会**检索 / critique / 生成**三件事，提升事实性与可验证性 —— 决策 (3) |
| **CRAG**（Yan et al., 2024） | 一个 critic **给检索结果打分**，估一个 confidence，按 confidence 触发不同的知识检索动作 —— 决策 (3) 的工程版 |
| **Search-R1**（Jin et al., 2025） | 用 **RL** 学搜索策略，优化多轮搜索交互的推理轨迹 —— 决策 (1)(2) |

对照本页上面那句「同类论文到此为止」：**Self-RAG / CRAG / Search-R1 不是同类 IR 论文，是把检索从「一次性前置步骤」改成「循环里的动作」**，所以它们接的是 ReAct 那一支，不是 ColBERT 那一支。

**5. chunking 家族（p24–31）—— 原来只有一句。** 课件把 chunking 当成检索的基本单位，给了四个层次：

- **fixed-size**（100–500 token）：太小则向量没有上下文，太大则一个向量平均掉多个主题；**overlap 10–20%** 保证边界不丢句子
- **semantic**：按句子 / 小节这类逻辑边界切
- **context-enriched**：每块带额外元数据或摘要
- **AI-driven dynamic**：用 LLM 找自然断点

p25 用同一段文字做了三切法对照（固定 50 token / 固定 + overlap / 按标题结构）：固定切法会把 `due Week 6, Thursday 11:59pm` 从中间切断，overlap 救回来，结构化切最干净。**这一段正好是我们自己 `chunk.py` 的选型依据。**

p27–29 两条续作（本页原来没有）：

- **Contextual Retrieval**（Anthropic，是 blog 不是论文，已收进 [blogs](../blogs/w2-anthropic-contextual-retrieval.md)）：chunk 离开文档就丢指代（"The company's revenue grew by 3%" 不知道是哪家哪季）。做法是**把整篇文档和这个 chunk 一起给 LLM**，生成一句上下文拼在 chunk 前面再嵌入；配 hybrid retrieval。代价是每 chunk 一次 LLM 调用 + 更多 token。
- **Late chunking**（Günther et al., 2024）：先用长上下文编码器嵌入整篇文档，再对每个 chunk 的 token 跨度做 mean-pooling。**不用 LLM 调用、不加 token**，上下文由向量带走。

**6. 结构索引 RAPTOR / GraphRAG（p32–35）—— 原来只有一句「课表没有」。** 答案散落在整篇文档里时，单个 chunk 表示救不了：RAPTOR 自底向上建树（嵌入 chunk → 聚类 → LLM 给每簇写摘要 → 嵌入摘要 → 重复），检索跨层（细节问题命中叶子，主题问题命中节点）；GraphRAG 用 LLM 建图再做 query-focused summarization，先检测图社区再按社区摘要。

### 课件与这页口径不同的三处

1. **p54 那张快慢对照表是这一讲的收口**，本页原来只有 ColBERT 那一节里的 170× / 14,000×。课件把它摊成四行：

   | Retriever | 离线预算 | 查询延迟 | 赢在 | 输在 |
   |---|---|---|---|---|
   | BM25（稀疏） | 倒排索引 | **62 ms** | 精确词：ID、名字、错误码 | 改述、同义词 |
   | DPR（双编码器） | 每段一个向量 | 几十 ms | 语料规模上的语义匹配 | 稀有字面量；要标注对 |
   | ColBERT（晚交互） | 每 **token** 一个向量 | **458 ms** | token 级证据、可上规模 | 索引大小（是 token 不是文档） |
   | Cross-encoder（BERT-base） | 什么都不预算 | **10,700 ms / 1000 段** | 短名单上的准确率 | 扫不了整个语料库 |

   （延迟来自 Khattab & Zaharia 2020 / MS MARCO；DPR 来自 Karpukhin et al. 2020，硬件不同。）

2. **DPR 的两个数字课件点了名**：训练用**对比损失 + in-batch negatives + BM25 难负例**；**1000 对 QA 就够超过 BM25**；不做额外预训练，端到端也胜过 ORQA / REALM。p47 那张图是「DPR 在 5 个数据集里的 4 个上胜 BM25」——**第 5 个是实体重叠型任务**，和本页 RAG 那节记的消融（FEVER 上 BM25 更好）是同一件事。

3. **BM25 公式课件给了完整形式**（本页原来没写）：

\[
\mathrm{score}(D,Q)=\sum_{i=1}^{n}\mathrm{IDF}(q_i)\cdot\frac{f(q_i,D)\cdot(k_1+1)}{f(q_i,D)+k_1\left(1-b+b\cdot\frac{|D|}{\mathrm{avgdl}}\right)},\qquad
\mathrm{IDF}(q_i)=\ln\frac{N-n(q_i)+0.5}{n(q_i)+0.5}
\]

三项各管一件事：**这个词有多稀有**（IDF）、**它在文档里出现多频繁**（tf，带饱和）、**文档相对平均长度**（\(b\)）。规范出处 [ftir2009-robertson-zaragoza-bm25.pdf](../papers/02-rag/ftir2009-robertson-zaragoza-bm25.pdf)。

### 失败模式三类（p63）—— 课件最后一页

| Retrieval-side | Reader-side | Loop-side |
|---|---|---|
| **Recall ceiling** 缺证据会限制 agent | **Lost in the middle** 位置偏差 | **Compounding error** 早期错误影响后面决策 |
| **Stale index** 嵌入不更新 | **Distraction** 相似但不相关的内容 | **No stopping rule** 没有清晰的结束条件 |
| **Permission leak** 用了无权访问的内容 | **Evidence conflict** 来源或知识互相冲突 | **Prompt injection** 检索到的文本会操纵 agent |

**这三列就是这讲的骨架**：本页上面两大篇（RAG / ColBERT）全在左列和中列；右列（Loop-side）正是 p56 那句转折要打开的——**检索进了循环，失败也进了循环**。

### 和本页原有结论的关系

- **没有推翻**：RAG-Sequence / RAG-Token、\(p(z|x)\propto\exp(d^\top q)\)、MaxSim、晚交互 vs 全交互，课件讲的和本页写的一致（p16–18 的公式就是 Lewis 那两组）。
- **补齐**：本页把评测、ANN 索引、混合检索的融合方式、chunking 家族、agentic 三篇、失败模式分类都留空了 —— 课件的 63 页正好落在这几处。
- **一处年份**：课件 p32 写 RAPTOR 是 `(Sarthi et al., 2025)`，论文实际是 **ICLR 2024**（[2401.18059](../papers/02-rag/2401.18059-raptor.pdf)，本地首页写着 "Published as a conference paper at ICLR 2024"）。课件标错，不影响读。

