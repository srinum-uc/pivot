from sentence_transformers import SentenceTransformer
from app.core.config import settings

_model: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.embedding_model)
    return _model


async def embed_text(text: str) -> list[float]:
    model = get_model()
    embedding = model.encode(text, normalize_embeddings=True)
    return embedding.tolist()


def to_pgvector(embedding) -> str:
    """Convert an embedding (list, numpy array, or stored string) to pgvector-compatible format."""
    if isinstance(embedding, str):
        import json
        values = json.loads(embedding)
    else:
        values = list(embedding)
    return "[" + ",".join(f"{v:.8f}" for v in values) + "]"
