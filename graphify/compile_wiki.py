from pathlib import Path
import json
from .llm import get_default_client, get_client


def compile_wiki(raw_out: Path, vault_out: Path, client=None):
    raw_out = Path(raw_out)
    vault_out = Path(vault_out)
    client = client or get_client()

    manifest = raw_out / 'manifest.json'
    if not manifest.exists():
        raise FileNotFoundError('manifest.json not found in raw output')

    vault_out.mkdir(parents=True, exist_ok=True)
    items = json.loads(manifest.read_text(encoding='utf-8'))

    index_lines = ["# Compiled Wiki Index", ""]

    for item in items:
        src = item.get('source')
        outrel = item.get('output')
        title = item.get('title') or Path(src).stem
        body = ''
        if outrel:
            candidate = (raw_out / outrel).resolve()
            if candidate.exists():
                try:
                    body = candidate.read_text(encoding='utf-8')
                except Exception:
                    body = ''

        # create summary via LLM client
        summary = client.summarize(body)

        # write vault note
        safe_name = title.replace('/', '_')
        note_path = vault_out / (safe_name + '.md')
        front = ["---", f"title: {title}", f"source: {src}", "---", ""]
        content_lines = front + ["## Summary", "", summary, "", "## Content", "", body]
        note_path.write_text('\n'.join(content_lines), encoding='utf-8')

        index_lines.append(f"- [[{safe_name}|{title}]] - {src}")

    # write index
    idx = vault_out / '00_WIKI_INDEX.md'
    idx.write_text('\n'.join(index_lines), encoding='utf-8')
    return vault_out


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 3:
        print('Usage: compile_wiki <raw_out> <vault_out>')
    else:
        print('Wrote vault to', compile_wiki(Path(sys.argv[1]), Path(sys.argv[2])))
