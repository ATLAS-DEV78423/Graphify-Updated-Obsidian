from pathlib import Path
from .semantic.store import VectorStore
from .semantic.embeddings import embed_texts
from .llm import get_default_client, get_client
import json


def ask(out_dir: Path, question: str, k: int = 3, client=None):
    out_dir = Path(out_dir)
    client = client or get_client()

    store_dir = out_dir / 'embeddings'
    store = VectorStore(store_dir)
    if not store.ids:
        return {'answer': '', 'hits': []}

    q_emb = embed_texts([question])[0]
    hits = store.query(q_emb, k=k)

    # Attempt to gather context from vault if present
    vault = out_dir / 'vault'
    contexts = []
    hit_list = []
    for hid, score in hits:
        hit_list.append({'id': hid, 'score': score})
        snippet = ''
        # look for a matching vault note (sanitize to prevent path traversal)
        safe_name = hid.replace('/', '_').replace('\\', '_').replace('..', '_')
        candidate = vault / (safe_name + '.md')
        if candidate.exists():
            try:
                snippet = candidate.read_text(encoding='utf-8')[:4000]
            except Exception:
                snippet = ''
        contexts.append(f"# {hid}\nScore: {score}\n{snippet}")

    context_text = "\n\n".join(contexts)
    prompt = f"Use the following context to answer the question:\n\n{context_text}\n\nQuestion: {question}\nAnswer:" 
    answer = client.summarize(prompt, max_tokens=512)

    return {'answer': answer, 'hits': hit_list}


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 3:
        print('Usage: ask <out_dir> <question> [--k=N]')
    else:
        out = Path(sys.argv[1])
        q = sys.argv[2]
        k = 3
        for a in sys.argv[3:]:
            if a.startswith('--k='):
                k = int(a.split('=', 1)[1])
        res = ask(out, q, k=k)
        print(json.dumps(res, indent=2))
