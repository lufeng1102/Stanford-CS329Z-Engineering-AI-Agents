"""向量化：两档，可替换。

  tfidf   手写 TF-IDF + 余弦。纯标准库，零依赖零 key，今天就能跑。
          它和 DPR 是**同一个接口**（一个 chunk 一个向量 + 余弦），
          只是向量稀疏。RAG 论文那条消融（可微检索 vs BM25）换的就是这一档。
  dense   预训练句向量。也是「一个 chunk 一个向量」，只是稠密。
          直接跑 `transformers`（本机已装），不经 sentence-transformers。
          惰性 import —— 没装依赖时只影响 `--tier dense`，不拖垮 tfidf。

两档 encode 出来都是 `dict[int, float]` 且已 L2 归一化，所以下游
`retrieve.search()` 一份代码跑两档，不需要知道自己在跑哪一档。
"""

from __future__ import annotations

import math
import os
import re
import sys
from collections import Counter
from typing import Protocol

from store import Vector

_LATIN = re.compile(r"[a-z0-9_]+")
_CJK_RUN = re.compile(r"[一-鿿]+")


def tokenize(text: str) -> list[str]:
    """拉丁词 + CJK bigram。

    **中文必须切 bigram**：Python 的 `\\w+` 会把「大语言模型」整串当成一个 token，
    TF-IDF 于是完全失效。切成「大语/语言/言模/模型」之后，
    查询里的「语言模型」才可能和文档里的同一串对上。
    单字成串的（比如「猫」）退化成 unigram，免得查不到。
    """
    text = text.lower()
    tokens = _LATIN.findall(text)
    for run in _CJK_RUN.findall(text):
        if len(run) == 1:
            tokens.append(run)
        else:
            tokens.extend(run[i : i + 2] for i in range(len(run) - 1))
    return tokens


def l2_normalize(vector: Vector) -> Vector:
    """归一化之后，点积就是余弦 —— 于是打分公式两档共用。"""
    norm = math.sqrt(sum(weight * weight for weight in vector.values()))
    if norm == 0.0:
        return vector
    return {dim: weight / norm for dim, weight in vector.items()}


def dot(a: Vector, b: Vector) -> float:
    """两个已归一化向量的点积 = 余弦相似度。

    只遍历 a 的非零维 —— 稀疏档因此不碰整个词表，稠密档天然也是对的。
    """
    return sum(weight * b.get(dim, 0.0) for dim, weight in a.items())


class Embedder(Protocol):
    """`encode` 管文档，`encode_queries` 管 query —— **两个口子，不是一个**。

    大多数档位两侧同路，`encode_queries` 直接转发 `encode`。分开是因为 bge 这类
    模型明确要求「指令只加在 query 上、passage 一律不加」：两侧长得不一样，
    接口就得允许它不一样。tfidf 档两个口子等价。
    """

    name: str

    def fit(self, texts: list[str]) -> None: ...
    def encode(self, texts: list[str]) -> list[Vector]: ...
    def encode_queries(self, texts: list[str]) -> list[Vector]: ...
    def state(self) -> dict: ...


class TfidfEmbedder:
    """手写 TF-IDF。`tf = 1 + log(count)`，`idf = log((1+N)/(1+df)) + 1`，再 L2 归一化。"""

    name = "tfidf"

    def __init__(self) -> None:
        self.vocab: dict[str, int] = {}
        self.idf: list[float] = []

    def fit(self, texts: list[str]) -> None:
        document_freq: Counter[str] = Counter()
        for text in texts:
            document_freq.update(set(tokenize(text)))
        self.vocab = {term: i for i, term in enumerate(sorted(document_freq))}
        n = len(texts)
        self.idf = [0.0] * len(self.vocab)
        for term, dim in self.vocab.items():
            self.idf[dim] = math.log((1.0 + n) / (1.0 + document_freq[term])) + 1.0

    def encode(self, texts: list[str]) -> list[Vector]:
        if not self.vocab:
            raise RuntimeError("TfidfEmbedder 还没 fit：先 fit(语料) 或用 load(state) 恢复")
        return [self._encode_one(text) for text in texts]

    def encode_queries(self, texts: list[str]) -> list[Vector]:
        return self.encode(texts)  # 稀疏档两侧同一条路径：没有「查询指令」这回事

    def _encode_one(self, text: str) -> Vector:
        counts = Counter(tokenize(text))
        vector: Vector = {}
        for term, count in counts.items():
            dim = self.vocab.get(term)  # 词表外的 term 直接丢（OOV）
            if dim is not None:
                vector[dim] = (1.0 + math.log(count)) * self.idf[dim]
        return l2_normalize(vector)

    def state(self) -> dict:
        return {"name": self.name, "vocab": self.vocab, "idf": self.idf}

    @classmethod
    def load(cls, state: dict) -> "TfidfEmbedder":
        embedder = cls()
        embedder.vocab = {term: int(dim) for term, dim in state["vocab"].items()}
        embedder.idf = [float(x) for x in state["idf"]]
        return embedder


class DenseEmbedder:
    """预训练句向量。语料是中文，所以默认挑中文模型。

    **直接用 `transformers`，不经 sentence-transformers。** 本机 `transformers` +
    `torch` 已经装了，为这一档再引一层框架不值 —— 而且这里只需要两件事：
    过一遍 BERT、取 CLS。手写比装包短。

    三个容易抄错、抄错了也不报错的地方：

    1. **池化方式是 CLS，不是 mean。** 模型自带的 `1_Pooling/config.json` 写的是
       `pooling_mode_cls_token: true` / `pooling_mode_mean_tokens: false`。
       实测换 mean pooling 会把 `--gold` 的 hit@5 从 **5/6 压到 4/6**，
       而且块间余弦更挤（0.725 → 0.780）—— 这种错没有症状，只能对着 config 抄。
    2. **512 token 上限。** bge 的位置编码就是 512，超了尾部直接丢。
       本库 628 块里有 **26 块**尾部被截（判据：`attention_mask` 求和 > 510，
       即 `[CLS]`/`[SEP]` 之外的正文吃满了 510）。所以「同一个 chunk，
       tfidf 看得到全文、dense 只看得到前 512 token」—— 两档对照时这条要记在账上。
    3. **query 要加指令，document 不加。** 模型卡的表格里 `bge-small-zh-v1.5` 这一行
       明确写着 query instruction 是 `为这个句子生成表示以用于检索相关文章：`，
       脚注补一句「**passages 一律不加**」。所以这一档 query 和 document 走**两条**
       路径 —— 这正是 `Embedder` 要分成 `encode` / `encode_queries` 两个口子的原因。
       （模型卡更新日志里那句 "enhance its retrieval ability without instruction"
       是拿 v1.5 跟 v1.0 比，不是说 v1.5 不用加。）

    指令值不值？本库 6 条 gold 上实测是个**交换**，不是净赚：让两条语义题变好
    （MaxSim 那条 top1 从别的文件变成 `w2-rag.md`；letta 那条 14 → 8 名），
    但 HW1 那条从第 5 掉到第 12 —— 净 hit@5 从 5/6 变 4/6。
    `--query-instruction/--no-query-instruction` 两头都能跑，默认按模型卡加。
    """

    name = "dense"
    DEFAULT_MODEL = os.environ.get("CS329Z_EMBED_MODEL", "BAAI/bge-small-zh-v1.5")
    QUERY_INSTRUCTION = "为这个句子生成表示以用于检索相关文章："
    MAX_TOKENS = 512
    BATCH = 16

    def __init__(self, model_name: str | None = None, use_instruction: bool = True) -> None:
        self.model_name = model_name or self.DEFAULT_MODEL
        self.use_instruction = use_instruction
        self._tok = None
        self._model = None
        self._torch = None
        self.clipped = 0  # 尾部被 512 上限截掉的块数，encode 完才有值

    def _ensure_model(self):
        if self._model is not None:
            return self._tok, self._model
        try:
            import torch
            from transformers import AutoModel, AutoTokenizer
        except ImportError as exc:
            raise SystemExit(
                "dense 档需要 transformers + torch：\n"
                "    pip install transformers torch\n"
                "（或者先用 --tier tfidf，那一档零依赖。）"
            ) from exc
        self._torch = torch
        self._tok = AutoTokenizer.from_pretrained(self.model_name)
        self._model = AutoModel.from_pretrained(self.model_name).eval()
        return self._tok, self._model

    def fit(self, texts: list[str]) -> None:
        return None  # 预训练模型，不需要在语料上训

    def encode(self, texts: list[str]) -> list[Vector]:
        tok, model = self._ensure_model()
        torch = self._torch
        self.clipped = 0
        vectors: list[Vector] = []
        for start in range(0, len(texts), self.BATCH):
            batch = tok(
                list(texts[start : start + self.BATCH]),
                padding=True,
                truncation=True,
                max_length=self.MAX_TOKENS,
                return_tensors="pt",
            )
            with torch.no_grad():
                hidden = model(**batch).last_hidden_state
            full = batch["attention_mask"].sum(dim=1) > self.MAX_TOKENS - 2
            self.clipped += int(full.sum())
            pooled = torch.nn.functional.normalize(hidden[:, 0], p=2, dim=1)  # CLS
            vectors.extend(
                {i: float(w) for i, w in enumerate(row)} for row in pooled.tolist()
            )
        if self.clipped:
            print(
                f"[dense] {self.clipped} 块的尾部被 {self.MAX_TOKENS} 上限截掉 "
                f"（模型 {self.model_name}）",
                file=sys.stderr,
            )
        return vectors

    def encode_queries(self, texts: list[str]) -> list[Vector]:
        """query 侧：先贴指令再编码。文档侧（`encode`）**不贴** —— 模型卡的要求。"""
        if not self.use_instruction:
            return self.encode(texts)
        return self.encode([self.QUERY_INSTRUCTION + text for text in texts])

    def state(self) -> dict:
        return {"name": self.name, "model": self.model_name}

    @classmethod
    def load(cls, state: dict) -> "DenseEmbedder":
        return cls(state.get("model"))


TIERS: dict[str, type] = {"tfidf": TfidfEmbedder, "dense": DenseEmbedder}


def make_embedder(tier: str) -> Embedder:
    try:
        return TIERS[tier]()
    except KeyError:
        raise SystemExit(f"未知档位 {tier!r}；可选：{', '.join(sorted(TIERS))}") from None


def load_embedder(state: dict) -> Embedder:
    embedder = make_embedder(state["name"])
    if state["name"] == "tfidf":
        return TfidfEmbedder.load(state)
    return DenseEmbedder.load(state)


def configure_queries(embedder: Embedder, instruction: bool | None) -> Embedder:
    """把 CLI 的 `--query-instruction/--no-query-instruction` 落到实例上。

    `None` = 不动，用档位自己的默认。tfidf 档没有指令可加，静默忽略 ——
    于是两档的 CLI 长得一模一样。

    **这只影响 query，不影响索引**：文档向量怎么算都跟指令无关，
    所以来回切不用 `--rebuild`。
    """
    if instruction is not None and isinstance(embedder, DenseEmbedder):
        embedder.use_instruction = instruction
    return embedder
