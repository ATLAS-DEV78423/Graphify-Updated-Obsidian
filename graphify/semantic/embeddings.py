from typing import List
import hashlib


def _use_sentence_transformers():
    try:
        from sentence_transformers import SentenceTransformer  # type: ignore
        return SentenceTransformer
    except Exception:
        return None


def _has_numpy():
    try:
        import numpy as _np  # type: ignore
        return True
    except Exception:
        return False


def _text_to_hash_vector(text: str, dim: int = 128) -> List[float]:
    # deterministic hash-based fallback embedding
    h = hashlib.sha256(text.encode("utf-8")).digest()
    vals = []
    for i in range(dim):
        byte = h[i % len(h)]
        vals.append((byte / 255.0) * 2.0 - 1.0)
    return vals


def embed_texts(texts: List[str]):
    """Return embeddings for a list of texts.

    Prefers SentenceTransformers if installed; otherwise falls back to TF-IDF
    if available, else a deterministic hash-based vector. Returns a numpy
    array when NumPy is installed, otherwise a list of lists.
    """
    Model = _use_sentence_transformers()
    if Model is not None:
        model = Model("all-MiniLM-L6-v2")
        embs = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
        return embs.astype(float)

    # Try TF-IDF fallback if sklearn available
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        vect = TfidfVectorizer(max_features=1024)
        X = vect.fit_transform(texts)
        if _has_numpy():
            import numpy as _np
            return X.toarray().astype(float)
        return X.toarray().tolist()
    except Exception:
        pass

    # Final deterministic hash fallback
    vecs = [_text_to_hash_vector(t, dim=128) for t in texts]
    if _has_numpy():
        import numpy as _np
        return _np.array(vecs, dtype=float)
    return vecs
