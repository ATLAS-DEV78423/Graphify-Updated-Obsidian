from pathlib import Path
import json
import sys
from .semantic import embed_texts
from .semantic.store import VectorStore
from .semantic.qdrant_adapter import is_qdrant_available, QdrantAdapter


def query_index(out_dir: Path, question: str, k: int = 5):
    out = Path(out_dir)
    emb_dir = out / "embeddings"
    if not emb_dir.exists():
        raise RuntimeError("embeddings not found; run graphify to build the index")

    # embed query
    qvec = embed_texts([question])[0]

    # prefer Qdrant if available and a collection name exists
    collection = "graphify_nodes"
    try:
        if is_qdrant_available():
            qa = QdrantAdapter()
            return qa.query(collection, qvec, k=k)
    except Exception:
        pass

    # fallback to local VectorStore
    store = VectorStore(emb_dir)
    return store.query(qvec, k=k)


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(prog="graphify-query")
    parser.add_argument("out", help="Output folder where embeddings live")
    parser.add_argument("question", help="Question or text to query")
    parser.add_argument("--k", type=int, default=5, help="Number of results")
    args = parser.parse_args(argv)
    res = query_index(Path(args.out), args.question, k=args.k)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
