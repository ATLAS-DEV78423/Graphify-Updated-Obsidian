from pathlib import Path
import json
import re

def _safe_read_text(p: Path):
    try:
        return p.read_text(encoding="utf-8")
    except Exception:
        try:
            return p.read_text(encoding="latin-1")
        except Exception:
            return ""


def html_to_markdown(html: str) -> str:
    # try to use markdownify if available, fallback to crude tag stripping
    try:
        from markdownify import markdownify as md
        return md(html)
    except Exception:
        # crude fallback: remove scripts/styles and tags
        html = re.sub(r"(?is)<(script|style).*?>.*?</\1>", "", html)
        text = re.sub(r"<[^>]+>", "", html)
        # collapse whitespace
        text = re.sub(r"\s+", " ", text).strip()
        return text


def ingest_raw(raw_dir: Path, out_dir: Path):
    raw_dir = Path(raw_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    md_dir = out_dir / "raw_md"
    img_dir = out_dir / "raw_images"
    md_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)

    manifest = []

    for p in sorted(raw_dir.rglob("*")):
        if p.is_dir():
            continue
        rel = p.relative_to(raw_dir)
        lower = p.suffix.lower()
        entry = {"source": str(rel).replace('\\', '/'), "type": lower.lstrip('.'), "title": p.stem}

        if lower in ('.html', '.htm'):
            html = _safe_read_text(p)
            md = html_to_markdown(html)
            outp = md_dir / (p.stem + '.md')
            outp.write_text(md, encoding='utf-8')
            entry['output'] = str(outp.relative_to(out_dir)).replace('\\', '/')
            # attempt to find img src and copy local-relative images
            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(html, 'html.parser')
                imgs = []
                for img in soup.find_all('img'):
                    src = img.get('src')
                    if not src:
                        continue
                    imgs.append(src)
                    if src.startswith('http://') or src.startswith('https://'):
                        # try to download if requests available
                        try:
                            import requests
                            resp = requests.get(src, timeout=5)
                            if resp.status_code == 200:
                                fn = Path(src).name
                                tgt = img_dir / fn
                                tgt.write_bytes(resp.content)
                        except Exception:
                            pass
                    else:
                        # local or relative path
                        candidate = (p.parent / src).resolve()
                        if candidate.exists() and candidate.is_file():
                            try:
                                tgt = img_dir / candidate.name
                                tgt.write_bytes(candidate.read_bytes())
                            except Exception:
                                pass
                if imgs:
                    entry['images'] = imgs
            except Exception:
                pass

        elif lower in ('.md', '.txt'):
            txt = _safe_read_text(p)
            outp = md_dir / (p.stem + '.md')
            outp.write_text(txt, encoding='utf-8')
            entry['output'] = str(outp.relative_to(out_dir)).replace('\\', '/')

        else:
            # copy binary files (images, etc.)
            if lower in ('.png', '.jpg', '.jpeg', '.gif', '.svg'):
                tgt = img_dir / p.name
                try:
                    tgt.write_bytes(p.read_bytes())
                    entry['output'] = str(tgt.relative_to(out_dir)).replace('\\', '/')
                except Exception:
                    pass

        manifest.append(entry)

    manifest_path = out_dir / 'manifest.json'
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    return manifest_path


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 3:
        print('Usage: ingest_raw <raw_dir> <out_dir>')
    else:
        print('Writing manifest to', ingest_raw(Path(sys.argv[1]), Path(sys.argv[2])))
