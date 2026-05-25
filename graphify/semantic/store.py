from pathlib import Path
import json
from typing import List, Tuple


def _cosine_sim(a, b) -> float:
    # works with lists or numpy arrays
    try:
        import numpy as _np
        a = _np.asarray(a, dtype=float)
        b = _np.asarray(b, dtype=float)
        na = _np.linalg.norm(a)
        nb = _np.linalg.norm(b)
        if na == 0 or nb == 0:
            return 0.0
        return float(_np.dot(a, b) / (na * nb))
    except Exception:
        # pure-python fallback
        sa = sum(x * x for x in a)
        sb = sum(x * x for x in b)
        if sa == 0 or sb == 0:
            return 0.0
        dot = sum(x * y for x, y in zip(a, b))
        return float(dot / ((sa ** 0.5) * (sb ** 0.5)))


class VectorStore:
    """Simple on-disk vector store that persists embeddings as JSON/NumPy when available."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.mkdir(parents=True, exist_ok=True)
        self.emb_file = self.path / "embeddings.npy"
        self.ids_file = self.path / "ids.json"
        self.vecs_file = self.path / "embeddings.json"
        self._load()

    def _load(self):
        try:
            import numpy as _np  # type: ignore
            if self.emb_file.exists() and self.ids_file.exists():
                self.emb = _np.load(self.emb_file)
                with open(self.ids_file, "r", encoding="utf-8") as f:
                    self.ids = json.load(f)
            elif self.vecs_file.exists() and self.ids_file.exists():
                with open(self.vecs_file, "r", encoding="utf-8") as f:
                    self.emb = _np.array(json.load(f), dtype=float)
                with open(self.ids_file, "r", encoding="utf-8") as f:
                    self.ids = json.load(f)
            else:
                self.emb = None
                self.ids = []
        except Exception:
            # no numpy - use JSON backed lists
            if self.vecs_file.exists() and self.ids_file.exists():
                with open(self.vecs_file, "r", encoding="utf-8") as f:
                    self.emb = json.load(f)
                with open(self.ids_file, "r", encoding="utf-8") as f:
                    self.ids = json.load(f)
            else:
                self.emb = []
                self.ids = []

    def add(self, ids: List[str], vectors):
        # vectors can be numpy array or list-of-lists
        use_numpy = False
        try:
            import numpy as _np
            use_numpy = True
        except Exception:
            use_numpy = False

        if use_numpy:
            import numpy as _np
            try:
                vectors = _np.asarray(vectors, dtype=float)
                is_numpy_emb = isinstance(self.emb, _np.ndarray)
                if not is_numpy_emb or self.emb.size == 0:
                    self.emb = vectors.copy()
                    self.ids = list(ids)
                else:
                    if self.emb.shape[1] != vectors.shape[1]:
                        m = min(self.emb.shape[1], vectors.shape[1])
                        self.emb = _np.hstack([self.emb[:, :m], _np.zeros((self.emb.shape[0], max(0, vectors.shape[1]-m)))])
                        if vectors.shape[1] > m:
                            vectors = vectors[:, : self.emb.shape[1]]
                        else:
                            vectors = _np.hstack([vectors, _np.zeros((vectors.shape[0], self.emb.shape[1]-vectors.shape[1]))])
                    self.emb = _np.vstack([self.emb, vectors])
                    self.ids.extend(ids)
                _np.save(self.emb_file, self.emb)
                with open(self.ids_file, "w", encoding="utf-8") as f:
                    json.dump(self.ids, f, indent=2)
                return
            except Exception:
                pass

        # pure python lists
        vecs = [list(map(float, v)) for v in vectors]
        if not self.emb:
            self.emb = vecs
            self.ids = list(ids)
        else:
            self.emb.extend(vecs)
            self.ids.extend(ids)
        with open(self.vecs_file, "w", encoding="utf-8") as f:
            json.dump(self.emb, f)
        with open(self.ids_file, "w", encoding="utf-8") as f:
            json.dump(self.ids, f, indent=2)

    def query(self, vector, k: int = 5) -> List[Tuple[str, float]]:
        if not self.ids:
            return []
        sims = []
        for i, v in enumerate(self.emb):
            sims.append((self.ids[i], _cosine_sim(vector, v)))
        sims.sort(key=lambda x: x[1], reverse=True)
        return sims[:k]
