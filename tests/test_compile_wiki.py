import tempfile
from pathlib import Path
from graphify.ingest_raw import ingest_raw
from graphify.compile_wiki import compile_wiki


def test_compile_wiki_smoke():
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / 'raw'
        out = Path(td) / 'out'
        raw.mkdir()
        # add a markdown file
        md = raw / 'note.md'
        md.write_text('# Title\n\nThis is a test document.', encoding='utf-8')

        manifest = ingest_raw(raw, out)
        vault = out / 'vault'
        compile_wiki(out, vault)

        # check index and note exist
        assert (vault / '00_WIKI_INDEX.md').exists()
        assert (vault / 'note.md').exists()