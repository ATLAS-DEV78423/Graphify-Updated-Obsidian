import tempfile
from pathlib import Path
from graphify.semantic.embeddings import embed_texts
from graphify.semantic.store import VectorStore
from graphify.ask import ask


def test_ask_basic():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        emb_dir = out / 'embeddings'
        emb_dir.mkdir()
        store = VectorStore(emb_dir)

        texts = ["apple pie recipe", "banana bread instructions", "carrot cake steps"]
        ids = ["apple", "banana", "carrot"]
        embs = embed_texts(texts)
        store.add(ids, embs)

        # create vault notes matching ids
        vault = out / 'vault'
        vault.mkdir()
        (vault / 'apple.md').write_text('Apple pie is tasty')
        (vault / 'banana.md').write_text('Banana bread is great')

        res = ask(out, 'How to make apple pie?', k=3)
        assert 'answer' in res
        assert res['answer'] is not None
        ids = [h['id'] for h in res['hits']]
        assert 'apple' in ids