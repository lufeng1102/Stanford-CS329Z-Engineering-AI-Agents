"""向量库：Chunk + Vector 落盘 / 读回。

手写的，不引 FAISS —— 语料只有几百个 chunk，一次点积扫全库是毫秒级。
FAISS 那一档等语料上万再谈（那时换的是「近似最近邻」，不是打分公式）。

落盘的三个文件：
  chunks.jsonl    每个 chunk 一行（含 path / start_line / end_line）
  vectors.jsonl   每个 chunk 一行向量，顺序与 chunks 对齐
  meta.json       语料指纹 + 档位 + embedder 状态
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

# 向量统一是「已 L2 归一化」的稀疏字典：维度下标 -> 权重。
# 归一化之后点积就是余弦 —— 这正是 DPR 的 p(z|x) ∝ exp(d(z)ᵀq(x)) 那一项，
# 也是稀疏（TF-IDF）和稠密（dense）能共用同一份检索代码的原因。
Vector = dict[int, float]


@dataclass(frozen=True)
class Chunk:
    chunk_id: int
    path: str  # 相对仓库根
    start_line: int  # 1-based，闭区间
    end_line: int
    text: str

    @property
    def cite(self) -> str:
        """`path:start-end`，行号能点回编辑器。"""
        return f"{self.path}:{self.start_line}-{self.end_line}"


class Index:
    def __init__(self, chunks: list[Chunk], vectors: list[Vector]) -> None:
        if len(chunks) != len(vectors):
            raise ValueError(f"chunks {len(chunks)} 条，vectors {len(vectors)} 条，对不上")
        self.chunks = chunks
        self.vectors = vectors

    def __len__(self) -> int:
        return len(self.chunks)

    def save(self, directory: Path, *, fingerprint: str, tier: str, embedder_state: dict) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        with (directory / "chunks.jsonl").open("w", encoding="utf-8") as fh:
            for chunk in self.chunks:
                fh.write(json.dumps(asdict(chunk), ensure_ascii=False) + "\n")
        with (directory / "vectors.jsonl").open("w", encoding="utf-8") as fh:
            for vector in self.vectors:
                fh.write(json.dumps({str(k): v for k, v in vector.items()}) + "\n")
        meta = {
            "fingerprint": fingerprint,
            "tier": tier,
            "n_chunks": len(self.chunks),
            "embedder": embedder_state,
        }
        (directory / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    @staticmethod
    def read_meta(directory: Path) -> dict | None:
        meta_path = directory / "meta.json"
        if not meta_path.exists():
            return None
        try:
            return json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

    @classmethod
    def load(cls, directory: Path) -> "Index":
        chunks = [
            Chunk(**json.loads(line))
            for line in (directory / "chunks.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        vectors = [
            {int(k): float(v) for k, v in json.loads(line).items()}
            for line in (directory / "vectors.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        return cls(chunks, vectors)
