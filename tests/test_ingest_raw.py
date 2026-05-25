import tempfile
from pathlib import Path
from graphify.ingest_raw import ingest_raw


def test_ingest_raw_basic():
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / 'raw'
        out = Path(td) / 'out'
        raw.mkdir()
        # create a simple HTML file with an image reference to a local file
        img = raw / 'pic.png'
        img.write_bytes(b'PNGDATA')
        html = raw / 'doc.html'
        html.write_text('<html><head><title>Doc</title></head><body><h1>Hello</h1><img src="pic.png"/></body></html>')

        manifest = ingest_raw(raw, out)
        assert manifest.exists()
        data = manifest.read_text(encoding='utf-8')
        assert 'doc.html' in data or 'doc.md' in data