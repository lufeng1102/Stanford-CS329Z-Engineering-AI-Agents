# 最小 RAG（手写）

> CS329Z Week 2 · Wed Sep 30 那讲 **RAG** 的工程落点。  
> 精读笔记：[../../notes/w2-rag.md](../../notes/w2-rag.md)（Lewis RAG + Khattab ColBERT）  
> 论文已经读完，**这一页只剩工程**。写于 2026-09-30。

一条 `embedding → 检索 → 生成` 的链。**不用框架，只用 chat completion** —— 这是官网 HW1 的原话
（*"no agent frameworks: just a chat-completion call and code you write yourself"*），
也是本目录存在的理由：HW1 的第一块，不要等 10/5 才动手。

先 **DPR 档**：一个 chunk 一个向量 + 余弦，K 固定、不边缘化、不训 retriever。
ColBERT 那种 token 级晚交互这周只当对照（见 [w2-rag.md](../../notes/w2-rag.md) 的收口），不换成 MaxSim。

## 目录结构

```text
minimal-rag/
├── llm_bridge.py      ← 复用 Week 2 的 chat-completion 层（不复制第二份）
├── corpus.py          ← 读 Markdown → Document            ✅ 写好
├── chunk.py           ← Document → Chunk（带 path:line）   ✅ 写好
├── embed.py           ← 两档可替换：tfidf | dense          ✅ 写好
├── store.py           ← Chunk + Vector 落盘 / 读回         ✅ 写好
├── rag.py             ← CLI，把上面串起来                  ✅ 写好
├── retrieve.py        ← search()：扫全库打分 + 取 top-k    ✅ 写好
├── fuse.py            ← hybrid：两路结果合并（rrf | score）✅ 写好
├── generate.py        ← build_prompt()：材料区 + 指令区    ✅ 写好
├── gold.json          ← 黄金问答（答案由语料本身保证）
└── index/<tier>/      ← 生成物，按档位分开存（已 gitignore）
```

七层全部写完，`embedding → 检索 → 生成` 端到端跑通（mock 模式，不联网）。
`generate.py` 里 Augment 和 Generate 的分界就是 `build_prompt()` / `llm.complete()` ——
所以 `--show-prompt` 能让你零成本看到 Augment 的全部产出，调 prompt 别一上来就 `--live`。

## 跑

```bash
cd 核心/CS329Z/readings/assignments/minimal-rag

python3 rag.py --inspect                                            # 只看语料/切块/向量，不检索 —— 现在就能跑
python3 rag.py "哪篇笔记讲了 ColBERT 的 MaxSim" -k 3
python3 rag.py "你的问题" --tier dense                              # 换档，检索代码一份不动（首次跑要下 ~95MB 模型）
python3 rag.py "你的问题" --no-query-instruction                    # 只对 dense 有意义：query 侧不贴 bge 检索指令
python3 rag.py "你的问题" --rebuild                                 # 语料变了 / 想重算
python3 rag.py "你的问题" --show-prompt                             # 看拼给生成器的 prompt
python3 rag.py "你的问题" --live                                    # 真回答，需要 ANTHROPIC_API_KEY
python3 rag.py --gold                                               # 黄金问答 hit@k
python3 rag.py --gold --tier dense                                  # 两档对照：见下面「两档对照」
python3 rag.py "你的问题" --tier hybrid                             # tfidf + dense 两路融合（默认 RRF）
python3 rag.py "你的问题" --tier hybrid --fusion score --alpha 0.3  # 分数融合，调 tfidf 权重
python3 rag.py --gold --tier hybrid                                 # 四方对照：见下面「hybrid：融合补上了」
python3 rag.py --selftest                                           # 只验融合的代数，不碰语料、不加载模型
```

`"你的问题"` 是**占位符，别照抄** —— 换成你自己的问句。它写成中文是有意的：真有个
问句切不出 token（没有拉丁词也没有汉字），检索会**当场停住**并告诉你原因，而不是
给一份看起来正常的错答案（见下面「空向量不许投票」）。

默认 **mock**，不联网、不烧 token（沿用 `readings/assignments/w2-workflows/llm.py` 的约定）。

`--live` 要 key / 端点 / 模型三样，[`llm.py`](../w2-workflows/llm.py) 按
`CS329Z_*` → `ANTHROPIC_*` → `~/.cs329z-llm.json` 的顺序找 —— 所以**机器上已经配好
中转的话不用再设置任何东西**。跑起来第一行会把实际用的三样打在 stderr 上：

```text
[llm] 端点 https://… · 模型 … · key 来自 ANTHROPIC_AUTH_TOKEN
```

**模型名是跟着端点走的**：中转只服务它自己配的那几个名字，拿官方模型名打过去会
503 `model_not_found` —— 第一次跑 `--live` 踩的就是这个。所以 `llm.py` 的内置默认
模型就写成本机中转服务的 **`deepseek-v4-pro`**；哪天端点换回官方，`--live` 会先打一行
⚠ 提醒你模型名不配套（官方没有这个模型）。

## 验收

| 何时 | 谁来 | 标准 |
|---|---|---|
| **今天 9/30** | 我 | `--inspect` 通 —— 26 个 .md → 628 块，词表 10862 维，抽样行号对得上 ✅（数字随语料变，以当次 `--inspect` 为准） |
| **今天 9/30** | 我 | `search()` 写好，`--tier tfidf` 的 top-k 合理 → **本周计划的「跑通一条查询」达成**。另用 numpy 矩阵乘独立复算，三条查询 top-5 下标逐一同 ✅ |
| **今天 9/30** | 我 | `--gold` 首次跑分：**hit@5 = 5/6**。唯一失败见下面「黄金问答」—— 是 TF-IDF 的字面边界，不是代码 bug ✅ |
| **周四 10/1** | 我 | `build_prompt()` + `SYSTEM` 写好，**全链端到端跑通**（mock）：检索 → Augment → 生成；`--show-prompt` 看得到材料区 `[n]` + `cite` + 指令区；空材料分支单独验过 ✅ |
| **周四 10/1** | 我 | `--live` 出真答案、核 `[n]` 对不对得上 `path:line` ✅ **走的是机器上已有的中转**（`deepseek-v4-pro` @ `apifusion.aispeech.com.cn`，不是官方 API）。三件事都成立：引用编号与 `path:line` 逐条对得上；材料里没写的东西模型如实答「材料里没有」；`[llm]` 那行把端点 / 模型 / key 来源交代清楚。见下面「第二个失败模式」 |
| **周四 10/1** | 我 | dense 档跑通（`BAAI/bge-small-zh-v1.5`，628 块全量编码 17s），`--tier tfidf` vs `--tier dense` 对照做完 → **见下面「两档对照」**。黄金问答仍是 6 条（补到 10 条没做） |
| **周四 10/1** | 我 | hybrid 层补完（`fuse.py`）：`--tier hybrid` + `--fusion {rrf, score}`，`embed.py` / `store.py` / `retrieve.py` **一行没动**。单档回归零差异（tfidf/dense 的 `--gold` 输出逐字相同），`--selftest` **11/11**（后补到 15/15）。四方对照 **5/6 · 4/6 · 5/6 · 5/6** —— 融合修好 dense 的 HW1、又赔掉它的 letta，净账为零 → **见下面「hybrid：融合补上了，但没净赚」** |
| **周四 10/1** | 我 | 补上**退化臂守卫**：某一路的 query 向量全 0（问句切不出 token / 切出来全是 OOV）时，stderr 指名警告并把它**排除出投票**；所有路都哑则报错退出。`--selftest` **15/15**（新增 4 条断言，**先见其红**）。四条 `--gold` 的 stderr 里守卫 **0 次触发**，即真实查询上代码路径逐字未变 → **见下面「空向量不许投票」** |

## 每一层对着论文的哪一行

| 这里的一层 | 论文里的对应 |
|---|---|
| `corpus.py` | 非参数记忆：可替换的文本索引。「换索引就能换世界」 |
| `chunk.py` | RAG 论文的「约 100 词的 Wikipedia 段落」，中文版 |
| `embed.py` | `d(z)=BERT_d(z)`、`q(x)=BERT_q(x)`；tfidf 档就是论文那条 BM25 消融 |
| `store.py` | 文档编码器**冻住**、索引离线建：文档表示离线算，线上只编码 query |
| `retrieve.py` | `p(z|x) ∝ exp(d(z)ᵀq(x))` —— **只取这一项**，不 softmax、不边缘化 |
| `fuse.py` | 论文里**没有**这一层。讲义菜单里的 hybrid search：多路召回 + 结果合并 |
| `generate.py` | **Augment**：把 z 拼进生成器。RAG-Sequence 的简化版 |
| 整体 | K 固定、不训 retriever、生成器是 chat completion 而不是微调 BART |

## 三个设计决定

**1. 向量统一是 `dict[int, float]`，编码时 L2 归一化。**
归一化之后点积就是余弦，于是稀疏（TF-IDF）和稠密（dense）**共用同一份检索代码** ——
`search()` 不需要知道自己在跑哪一档。只遍历 query 那一侧的非零维（实测 6/10862）。

**2. 每个 chunk 带回指 `path` + `start_line`/`end_line`。**
生成的每个 `[n]` 都能点回编辑器。这既是 citation，也是「生成有没有据可查」的判据 ——
**引用编号和结论对不上，是 grounding 失败，不是模型笨。**
`--inspect` 的抽样段左列就是原文行号，专门用来核这件事。

**3. 中文必须切 bigram。**
Python 的 `\w+` 会把「大语言模型」整串当**一个** token，TF-IDF 直接失效。
`tokenize` 切成「大语/语言/言模/模型」之后，查询里的词才可能和文档里的对上。
实测：`tokenize("ColBERT 的 MaxSim 怎么打分")` → `['colbert','maxsim','的','怎么','么打','打分']`。

**4. 融合架在 `search()` 之上，不是塞进 `embed.py` 里。**
tfidf 的稀疏词表和 dense 的 512 维是两个空间，`dict[int, float]` 装得下一路装不下两路。
硬合成一个 `Embedder`，就得让 `embed.py` 知道自己被融合 —— 决定 1 那份「换档只换
`embed.py`」的红利立刻没了。所以两路各自调**同一个** `search()`（`k` 传 pool），
`fuse.py` 只做合并，它连 `Index` 里装的是哪种向量都不关心。

## 语料

默认 `../../..`（就是 `核心/CS329Z/`）下的 `.md`，排除 `assignments/` 整棵子树（含本目录自己）：
3 份 `readings/notes/` + 20 份 `readings/blogs/` + `目录.md` + `CS329Z-Engineering-AI-Agents.md`。

**选自己写的语料，是因为你能一眼看出检索对不对** —— 手写 RAG 最难调的就是「捞上来的该不该捞」，
判断标准不需要外部标注。`--corpus DIR` 可换任意目录。

10/5 官网 HW1 的邮件档案放出后，在 `corpus.py` 里加一个 `.jsonl` 分支即可 ——
下游（切块 / 向量化 / 检索 / 生成）**一行都不用动**。

## 黄金问答

`gold.json`：每条给出期望命中的文件，`--gold` 报 `hit@k`。
答案由语料本身保证，所以这是「可复现」，不是「跑通一次」——
也正是课程明说的评分口径（**看评测严谨度，不看跑通一次**）。

先立 6 条，周四补到 10 条。补的时候顺手记下每条是哪种失败：
**没捞到**（retriever 的问题）还是 **捞到了但答错**（generator / prompt 的问题）——
这两类的修法完全不同。

### 首跑：`--gold` → hit@5 = 5/6（2026-09-30，tfidf 档）

失败那条是「agent 的记忆怎么外置到文件系统」，期望 `w4-letta-agent-memory.md`，
实际排第 **49** 名。查清了，**不是代码 bug，是 TF-IDF 的字面边界**：

| 同一个意思，换说法 | letta 那篇的排名 |
|---|---|
| `agent 的记忆怎么外置到文件系统` | 第 49 名 |
| `how do agents externalize memory to the filesystem` | **第 1 名** |
| `agent memory 怎么持久化到文件` | **第 1 名** |

根因：那篇正文是**英文**，里面有 `memory`、**没有 `记忆`**；查询是中文。
两者切出来的 token 只共有 `agent` 一个。中文那几个词（记忆 / 外置 / 文件 / 系统）
只和 `CS329Z-Engineering-AI-Agents.md` 撞上 —— 那是**中文**写的课程页，所以它排了第一。

**原本这里是 dense 档存在的理由**：预训练句向量把 `记忆` 和 `memory` 映到相近方向，
是 TF-IDF 结构上做不到的事。当时立了个可证伪的预期 ——
**同一批 gold，dense 档该把这条捞回来**。周四做完对照，**这条预期被证伪了**，见下节。

### 第二个失败模式：文件捞对了，但装着答案的那一块没进 top-k

`--live` 首跑问的是「哪篇笔记讲了 ColBERT 的 MaxSim 怎么打分」。
**文件级过了**（`--gold` 里这条 top1 就是 `w2-rag.md`），**块级没过** ——
答案在 `w2-rag.md:132`（文字定义）和 `:134`（公式 \(S_{q,d}\)），两块都盖着它
（切块有重叠）：`112-140` 和 `134-154`。两块在全库 628 块里的名次：

| 查询 | `112-140` | `134-154` |
|---|---|---|
| `哪篇笔记讲了 ColBERT 的 MaxSim 怎么打分`（首跑原句） | 22 | 20 |
| `ColBERT 的 MaxSim 是怎么打分的`（`gold.json` 那条） | 13 | 12 |
| `ColBERT 的 MaxSim 怎么算` | 26 | 21 |
| `MaxSim 怎么打分` | 7 | **5** |
| `ColBERT 的打分函数` | 29 | 32 |

`k=3` 时两块都够不着，模型只拿到三段**讲** ColBERT 的旁白，于是答「材料里没有」——
**这个回答是对的**，材料确实没给公式，正是 `SYSTEM` 要的行为：宁可说没有，不许编。

换 `MaxSim 怎么打分 -k 5`，`134-154` 正好卡在第 5 名进来，模型就把公式、「点名 + 求和」
的直观、faiss / IVFPQ 的端到端用法全答了出来，标号 `[5]` `[2]` 和 `path:line`
也逐条对得上。**同一个库、同一套代码，差别只在 k 和问法** —— 这条比 letta 那条更值得记，
因为它是「检索看起来没问题」的时候发生的。

根因是这两块**几乎全是 LaTeX**（`\mathrm` / `\mathbb` / `E_{q_i}`）。
`_tokenize` 的 `[a-zA-Z0-9_]+` 把 `mathrm` / `mathbb` / `Normalize` / `BERT`
全当成了词，于是高权重维度基本是排版噪音，正文里那点「打分 / 最大值 / 相加」被淹掉。
**不是检索代码错，是分词规则 + 切块粒度的问题。**

**这是「捞到了但答错」那一类，和上面 letta 的「根本没捞到」修法完全不同** ——
letta 要换能跨语言的向量（**但实测换了也没成，见下节**），这条要清洗 LaTeX（把 `\mathrm` 扔掉）。
两类混在一起调，只会两边都调不好。修法留着，先不改。

## 两档对照：dense 跑通了，但那条预期没兑现

### 先确认它真能跑

`BAAI/bge-small-zh-v1.5`（24M 参数 / 95MB），**用本机已有的 `transformers` + `torch` 直接跑**，
没有为这一档再装 `sentence-transformers`。628 块全量编码 **17 秒**，
`retrieve.py` / `store.py` 一行没动 —— 周三那个「`dict[int,float]` + 编码时 L2 归一化」的接口
在这里兑现了：换档真的只换 `embed.py`。

一个必须记在账上的差别：**26/628 块的尾部被 512 token 上限截掉**（判据见 `embed.py` 的类注释）。
两档看的不是同一份文本 —— tfidf 看得到全文，dense 只看得到前 512 token。

### 结果

期望文件的**名次**（`--gold`，6 条，k=5）：

| 问题 | tfidf | dense（贴指令） | dense（不贴） |
|---|---|---|---|
| HW1 什么时候放出 | **1** | 12 | 5 |
| ColBERT 的 MaxSim 怎么打分 | **1** | **1** | 2 |
| 五种 workflow 是哪五种 | 2 | **1** | **1** |
| context engineering 差在哪 | **1** | **1** | **1** |
| **agent 的记忆怎么外置到文件系统**（跨语言） | 49 | **8** | 14 |
| prefill / decode 差在哪 | **1** | **1** | **1** |
| **hit@5** | **5/6** | 4/6 | **5/6** |

### 四条结论

**1. dense 没把跨语言那条捞回来 —— 原本的预期被证伪。**
49 → 14（贴指令 8），仍在 top-5 外。原因不神秘：**`bge-small-zh-v1.5` 是中文单语模型**。
周三我拿两个**短句**测出 `agent 的记忆怎么外置到文件系统` ↔
`how do agents externalize memory to the filesystem` = 0.6661，就以为桥搭上了。
**短句之间的相似度不能外推到检索**：真 chunk 是中英夹杂的 500 token Markdown，
这个模型对英文正文给不出可比的方向。跨语言该换**多语言**模型（bge-m3 / multilingual-e5），
换池化、换融合都治不了。

**2. 融合也救不回来 —— 因为这条不是「排名差」，是「没召回」。**
RRF(k=60) 和 min-max 归一化相加都试了，两条都是 5/6，
letta 那条反而掉到第 **28 / 29** 名：tfidf 投的那张第 49 名的票把它往下拽。
「召回了但排名差」才该上 hybrid；这里召回本身没有，融合无从谈起 ——
README 原先把它列作下一步，是**顺序错了**。

**3. dense 也不是白做。** 四种 workflow 那条 top1 从**错的**
（`CS329Z-Engineering-AI-Agents.md`）变成**对的**（`w2-llms-for-builders.md`）；
MaxSim 那条文件级仍是第 1。两档错的不是同一批题 —— 这正是 hybrid 的动机，
只是这个库里还没有一条能证明融合**净赚**的题（6 条太少，别急着下结论）。

**4. LaTeX 那两块，dense 也没救。**
贴指令后 MaxSim 查询进 top-3 的三块是 `w2-rag.md:201-219` / `215-226` / `10-41` ——
还是「讲」ColBERT 的旁白，公式块 `112-140` / `134-154` 依旧没进来。
这**印证了第二节的判断**：那是**分词**病（`\mathrm` / `\mathbb` 进了词表），
换成语义模型治不了。**两个失败模式的修法确实不通用。**

### 顺手做的三个消融

| 变体 | hit@5 | 块间余弦 mean | 说明 |
|---|---|---|---|
| CLS（现在这个） | **5/6** | 0.725 | 对着 `1_Pooling/config.json` 抄的 |
| mean pooling | 4/6 | 0.780 | 抄错池化**不报错**，只是悄悄变差 |
| CLS 去中心化 | 4/6 | 0.001 | 各向异性被压平了，检索**没有**变好 |
| CLS + query 指令 | 4/6 | 0.725 | 换回两条语义题，赔掉 HW1 |

- **CLS 抄对了。** `1_Pooling/config.json` 那句 `pooling_mode_cls_token: true` 值得照抄。
- **各向异性不是病根。** 块间余弦均值 0.725 确实很挤（随机两块就 0.73），
  但中心化把它压到 **0.001** 之后 hit@5 反而从 5/6 **掉到** 4/6。
  **「挤」本身不解释失败** —— 别看到 0.72 就急着去白化。
- **query 指令是个交换，不是净赚。** 模型卡表格里 `bge-small-zh-v1.5` 那行明写 query 要贴
  `为这个句子生成表示以用于检索相关文章：`，脚注再补一句「**passages 一律不加**」。
  实测贴了让 MaxSim 那条 top1 归位、letta 14 → 8，但 HW1 从第 5 掉到第 12。
  所以做成了开关 `--query-instruction/--no-query-instruction`，**默认贴**（从模型卡），
  切换**不用 `--rebuild`** —— 指令只影响 query，文档向量怎么算都跟它无关。

## hybrid：融合补上了，但没净赚

`--tier hybrid` 把 tfidf 和 dense 各跑一遍再合并。**融合层架在 `retrieve.search()` 之上，
`embed.py` / `store.py` / `retrieve.py` 一行没动** —— 两路各自调同一个 `search()`
（`k` 传 pool），`fuse.py` 只做合并。这是上面「设计决定 1 / 4」那份红利的直接兑现：
换档只换 `embed.py`，**加档只加 `fuse.py`**。

两种合并方式：

| | 怎么算 | 代价 |
|---|---|---|
| `--fusion rrf`（默认） | `Σ_路 1/(rrf_k + 名次)`，只看名次 | 丢掉「赢多少」—— 第 1 名领先第 2 名多少它不关心 |
| `--fusion score` | 各路 min-max 归一化，再按 `--alpha` 加权 | 归一化是**池子内**的相对量，pool 一变分数就变 |

`--pool 50` 是每路先各自召回多少条再合并。**必须先放大池子**：各取 top-k 再合，
等于把候选砍到 2k，融合本来能救回来的块根本进不来（letta 那块就在 dense 的第 8）。

顺带一提，`--tier tfidf` / `--tier dense` 的输出也因此多了一行**票**，形状和 hybrid 一致：

```text
[1]  0.0318  podcasts/courses/核心/CS329Z/CS329Z-Engineering-AI-Agents.md:80-83
     tfidf#1  dense#5          ← 融合的账本：哪几路捞到了它、各排第几
```

### 四方对照（`--gold`，6 条，k=5）

| 问题 | tfidf | dense | hybrid·rrf | hybrid·score |
|---|---|---|---|---|
| HW1 什么时候放出 | **1** | 12 | 2 | 2 |
| ColBERT 的 MaxSim 怎么打分 | **1** | **1** | **1** | **1** |
| 五种 workflow 是哪五种 | 2 | **1** | **1** | **1** |
| context engineering 差在哪 | **1** | **1** | **1** | **1** |
| **agent 的记忆怎么外置到文件系统** | 49 | **8** | 15 | 9 |
| prefill / decode 差在哪 | **1** | **1** | **1** | **1** |
| **hit@5** | **5/6** | 4/6 | **5/6** | **5/6** |

格子里的数是**期望文件中排最前的那一块**的名次，口径和 `--gold` 的
`any(... in hit.chunk.path)` 一致。

### 三条结论

**1. 融合修好了 dense 的 HW1，又赔掉了 dense 的 letta，正好抵消。**
dense 单跑时 HW1 掉到第 12（top-5 外），融合拉回第 2 —— tfidf 那张 `#1` 的票起了作用。
反过来 letta：dense 单跑第 8，融合后 rrf 退到 15、score 退到 9。
**一进一出，净账 5/6 = 追平 tfidf 单路，没有净赚。**
这也说明 hybrid 的真实作用不是「比两路都好」，而是**在两路之间做中和** ——
一路的单点失误会被另一路补上，一路的单点优势也会被另一路稀释。

**2. 机制在票行里看得很清楚 —— 这正是加票行的理由。**
letta 那条，两路最后认的**不是同一块**：

```text
letta · hybrid·rrf    → 第 15 名   票：tfidf#49(0.0232)  dense#15(0.5929)
letta · hybrid·score  → 第  9 名   票：dense#8(0.6053)          ← 只有 dense 一票
```

dense 排第 8 的那块**没进 tfidf 的池子**，RRF 里它只有 `1/(60+8) = 0.0147`；
另一块拿到 `tfidf#49` 的票后是 `1/109 + 1/75 = 0.0225`，反超。
`rrf_k=60` 把名次差异压得很平（`1/68` 和 `1/75` 差不了多少），**多一张弱票就能盖过名次优势**。
第 49 名的票值钱，是 RRF 的设计，不是 bug —— 但在这个例子里它帮了倒忙。

**3. 但结论对旋钮稳健 —— 换参数也救不回来。**

| 扫什么 | 结果 |
|---|---|
| `rrf_k` ∈ {1, 3, 5, 10, 20, 60, 200} | hit@5 恒为 **5/6** |
| `--pool` ∈ {5, 10, 20, 50, 100, 628} | rrf / score 都是 **5/6** |
| `--alpha` | 0.5 / 0.75 / 1.0 → **5/6**；0.25 → 4/6；0 → 4/6 |

`alpha` 的两个端点复现单档，是个**免费的正确性校验**：分数融合在权重拉到端点时
必须退化成那一路（`alpha=1` 给的就是 tfidf 的排序，`alpha=0` 就是 dense 的）。
至于 letta —— dense 单跑它就在第 8，本来就够不着 top-5。
**不是融合把它弄丢的，是融合没能把它捞回来。**

所以早先那句判断成立，现在有了数字：**这条是「没召回」，不是「排名差」，融合无从谈起。**
6 条题里也确实没有一条能证明融合净赚 —— **样本太小，别急着下结论**（想下结论先补 gold）。

## 空向量不许投票：一条安静的错答案

照 README 原来的占位符 `python3 rag.py "..." --tier hybrid` 原样跑一遍，会输出一份
**看起来完全正常**的结果。真相是一半的票是假的。

`"..."` 里没有拉丁词、也没有 CJK 字符，所以 `tokenize` 返回空列表 → tfidf 的 query
向量**一个非零维都没有** → 它给每个块打的分都是 `0.0` → `sort` 在并列时**稳定** →
「检索结果」就是**入库顺序**（chunk 0、1、2、3、4）。dense 那一路照常给出真向量，
于是 tfidf 拿着一串纯噪声，**给第一个块投了一张「第 1 名」的票** ——
在 RRF 里值 `1/(60+1) = 0.0164`，和一张真票等值。

**症状不是崩溃，是合理。** 这和 `assert_aligned` 防的是同一类问题：全程不报错，
只是错的。触发条件也比 `"..."` 宽 —— 任何**切完 token 为空、或切出来的 term 全在
词表外（OOV）**的问句都会掉进去。

守卫加在 `retrieve()` 里「每个臂编码完 query」那一步：

| 情况 | 行为 |
|---|---|
| 某一路的 query 向量全 0 | stderr 指名警告 + **该路退出投票**，剩下的路照常融合 |
| 所有路都全 0 | **报错退出**（退出码 2），不给一份「看起来正常的错答案」 |

`--tier tfidf "..."` 从「安静地返回 chunk 0–4」变成：

```text
[检索] 摘掉没信号的一路：tfidf —— 问句 '...' 切不出 token（没有拉丁词、也没有汉字），
       query 向量是空的，这一路给每个块打的分都一样。

这个问句切不出任何 token：'...'。空向量的「检索结果」只是入库顺序，
与其给一份看起来正常的错答案，不如停在这里。
```

`--tier hybrid` 则退化成「只剩 dense 真投票」，票行里不再有假的 `tfidf#27`。

**代价是诚实的**：守卫**没有**让一个无意义的问句变得有意义 —— dense 对 `"..."` 给的
三个分是 0.4321 / 0.4262 / 0.4224，几乎并列。它能做的只是**不让假票混进来**。

四条 `--gold`（tfidf / dense / hybrid·rrf / hybrid·score）的 stderr 里守卫
**一次都没触发** —— 真实问句两路都有信号，`live == arms`，下游逐字未变。所以这不是
回归风险，是补上一个**只在坏输入上生效**的分支。

## 已知可调的地方（先别动，等有了失败案例再说）

- **跨语言的题捞不到**（letta 那条）→ 换**多语言**模型（bge-m3 / multilingual-e5）。
  这条已经试过一轮，`bge-small-zh-v1.5` 是中文单语，**救不了**；融合也救不了 ——
  实测 dense 单路第 8 → hybrid·rrf 第 15 / hybrid·score 第 9，全在 top-5 外，
  而且扫遍 `rrf_k` / `pool` / `alpha` 都不动。
  别再往 pooling / 白化 / 融合上试了，方向是换模型的语言覆盖。
- **LaTeX 块排名差**（上面第二个失败模式）→ `_tokenize` 里丢掉 LaTeX 命令词，
  别让 `mathrm` / `mathbb` / `Normalize` 进词表。改完重跑 `--gold`，看 5/6 会不会动。
  这条**先别和 letta 那条一起调** —— 一个是分词，一个是语义，混着改分不清是谁起的作用。
  dense 档已经证过它治不了这条（见「两档对照」结论 4）。
- **长块被 512 截掉**（26/628 块）→ 把 chunk 宽度压到 512 token 以内，
  或者给超长块单独走一遍。这条会同时动两档的排名，改之前先固定住别的变量。
- **检索不好** → 先试给 chunk 加上文档标题 / 最近的小节标题当头部，再 encode。
- **召回了但排名差** → hybrid **已经做完了**（`--tier hybrid`，见上面那节）。
  **前提仍然是「召回了」**：本库唯一那条两档都排得远的题（letta），融合只会更差 ——
  dense 第 8 被 tfidf 那张第 49 名的弱票拽到 15。
  **还没验的是「两路都进了前 20、但都比答案差一两名的题」** —— 那种题本库一条都没有，
  想验得先补 gold（6 → 10 条）。在那之前**别再调旋钮了**，调不出信息的。
- **只对 10–50 条候选精排** → cross-encoder，或者 ColBERT 当第二段 retriever。
  这一步会碰到 MaxSim 和「一篇一袋向量」的索引代价 —— 那是 Week 2 笔记的下一跳，不是今天。

## 明确不做

- **不上 ColBERT / MaxSim**：DPR 档没跑通之前换打分粒度是自找麻烦。
- **不上 FAISS**：本机装着呢，但 628 个 chunk 全扫是毫秒级，手写点积才是这一课的点。
  记下交叉点：上万 chunk 时该换 ANN 索引。
- **不上 cross-encoder 重排**、**不上框架**（LangChain / LlamaIndex / DSPy）。
- **不碰 HW1 的邮件档案**（10/5 才放出）。
- **不写评测框架**：黄金问答就是一个 JSON + 十行循环，等 HW2 再谈 4-tuple。

## 缓存

本目录遵守仓库规矩：**不 commit `__pycache__/`、`.DS_Store`、索引缓存**（见 `.gitignore`）。
手跑想连 `.pyc` 都不落，用 `PYTHONDONTWRITEBYTECODE=1 python3 rag.py ...`。
