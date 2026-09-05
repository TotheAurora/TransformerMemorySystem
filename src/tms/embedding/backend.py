"""可插拔的 embedding 后端：把中文文本转成"数字指纹"向量。

设计取舍：首版用 fastembed（ONNX 运行时），而非 sentence-transformers。
原因：sentence-transformers 会拖入约 800MB 的 torch；fastembed 只有几十 MB，
CPU 友好、离线、免费，足以支撑"机制归因"实验（三种寻址共用同一个指纹，公平）。
以后想换更强模型（如 bge-m3）只需改 model_name。
"""
from __future__ import annotations

from pathlib import Path
from typing import Sequence

import numpy as np

# bge-small-zh：中文效果好、体积小，适合普通 CPU 电脑
DEFAULT_MODEL = "BAAI/bge-small-zh-v1.5"


class EmbeddingBackend:
    def __init__(
        self,
        model_name: str = DEFAULT_MODEL,
        cache_dir: str | Path = "models",
    ):
        self.model_name = model_name
        cache_dir = Path(cache_dir)
        cache_dir.mkdir(parents=True, exist_ok=True)
        # 首次运行会从 HuggingFace 下载一次模型权重（几十 MB），之后永久离线
        from fastembed import TextEmbedding

        self._text_embedding = TextEmbedding(
            model_name=model_name,
            cache_dir=str(cache_dir),
        )

    def encode(self, texts: Sequence[str]) -> np.ndarray:
        """输入若干条文本，返回形状 (条数, dim) 的 float32 向量矩阵。"""
        if not texts:
            raise ValueError("texts 不能为空")
        vecs = [v.astype(np.float32) for v in self._text_embedding.embed(list(texts))]
        return np.stack(vecs)

    def normalize(self, mat: np.ndarray) -> np.ndarray:
        """按行归一化成单位向量，使点积直接等于余弦相似度。"""
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms[norms == 0] = 1.0  # 防御：零向量
        return mat / norms
