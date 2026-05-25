from typing import List, Tuple
from pathlib import Path


def is_qdrant_available() -> bool:
    try:
        import qdrant_client  # type: ignore
        return True
    except Exception:
        return False


class QdrantAdapter:
    def __init__(self, url: str = "http://localhost:6333", api_key: str | None = None):
        if not is_qdrant_available():
            raise RuntimeError("qdrant-client not installed")
        from qdrant_client import QdrantClient  # type: ignore
        self.client = QdrantClient(url=url, api_key=api_key)

    def upsert(self, collection: str, ids: List[str], vectors) -> None:
        # vectors: list or numpy array
        pts = []
        for i, v in enumerate(vectors):
            pts.append({"id": ids[i], "vector": list(map(float, v))})
        # create collection if missing
        try:
            self.client.recreate_collection(collection_name=collection, vectors_config={"size": len(vectors[0]), "distance": "Cosine"})
        except Exception:
            pass
        self.client.upsert(collection_name=collection, points=pts)

    def query(self, collection: str, vector, k: int = 5) -> List[Tuple[str, float]]:
        res = self.client.search(collection_name=collection, query_vector=list(map(float, vector)), limit=k)
        return [(r.id, float(r.score)) for r in res]
