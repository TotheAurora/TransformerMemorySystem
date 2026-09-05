# -*- coding: utf-8 -*-
"""X：概念能否由 embedding 自动聚类涌现？

测试：把"词不完全相同但属同一概念"的句子配对（如 熬夜/早睡→作息）交给 bge + 聚类，
看能否自动聚成一簇。若可分 → 概念可由记忆聚类自动形成（无需词典/穷举）。

诊断 1（可分离性）：同概念句对 平均 cos vs 跨概念句对 平均 cos。
聚类   （上界，假定已知概念数）：Agglomerative k=概念数 → ARI/NMI。

跑法：uv run python experiments/001_addressing/concept_cluster.py
"""
from __future__ import annotations

import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, homogeneity_score

from tms.embedding.backend import EmbeddingBackend
from scale_generate import AXES


def build_sentences():
    items = []  # (text, concept)
    for concept, old_t, cur_t, _ in AXES:
        items.append((old_t, concept))
        items.append((cur_t, concept))
    return items


def main():
    items = build_sentences()
    texts = [t for t, _ in items]
    labels = [c for _, c in items]
    classes = sorted(set(labels))

    backend = EmbeddingBackend()
    V = backend.normalize(backend.encode(texts))
    sim = V @ V.T

    # 诊断 1：同/跨概念平均相似度
    intra, inter = [], []
    n = len(texts)
    for i in range(n):
        for j in range(i + 1, n):
            s = float(sim[i, j])
            (intra if labels[i] == labels[j] else inter).append(s)
    print(f"句子数={n}  概念数={len(classes)}")
    print(f"[诊断] 同概念句对 平均cos={np.mean(intra):.3f}  |  "
          f"跨概念句对 平均cos={np.mean(inter):.3f}  (差={np.mean(intra)-np.mean(inter):.3f})")

    # 聚类（上界：假定知道概念数）
    pred = AgglomerativeClustering(n_clusters=len(classes),
                                   metric="cosine", linkage="average").fit_predict(V)
    ari = adjusted_rand_score(labels, pred)
    nmi = normalized_mutual_info_score(labels, pred)
    hom = homogeneity_score(labels, pred)
    print(f"\n[聚类] Agglomerative k=概念数({len(classes)})")
    print(f"  ARI={ari:.3f}   NMI={nmi:.3f}   homogeneity={hom:.3f}")

    # 同概念配对是否被分到同一簇？
    pair_ok = 0
    for i in range(0, n, 2):
        pair_ok += (pred[i] == pred[i + 1])
    print(f"  同概念配对被聚进同一簇的比例 = {pair_ok}/{n//2} = {pair_ok/(n//2):.3f}")


if __name__ == "__main__":
    main()
