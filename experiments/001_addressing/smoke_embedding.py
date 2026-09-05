"""M0 冒烟：验证 embedding 能加载，并给中文文本算相似度。

跑法（在项目根目录执行）：
    uv run python experiments/001_addressing/smoke_embedding.py
"""
from tms.embedding.backend import EmbeddingBackend


def main() -> None:
    # 首次会联网下载一次 bge-small-zh 权重（几十 MB），之后离线
    backend = EmbeddingBackend()
    texts = [
        "我最近在学数论。",
        "我弟弟喜欢打篮球。",
        "用户住北京。",
        "用户后来搬到了上海。",
        "苹果很好吃。",
        "苹果公司发布了新手机。",
    ]
    vecs = backend.normalize(backend.encode(texts))
    print("模型:", backend.model_name)
    print("向量形状:", vecs.shape)  # 形如 (6, 512)：6 条文本，每条一个 512 维指纹
    sim = vecs @ vecs.T
    print("\n相似度矩阵（0~1，越高越像）：")
    for i, t in enumerate(texts):
        row = "  ".join(f"{sim[i, j]:.2f}" for j in range(len(texts)))
        print(f"[{i}] {t:<12} | {row}")


if __name__ == "__main__":
    main()
