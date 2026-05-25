from pathlib import Path
from .graph import Graph
import re
import json


def _safe_note_name(s: str) -> str:
    s = s or "node"
    s = re.sub(r"[\\/:*?\"<>|]+", "_", s)
    s = re.sub(r"\s+", "_", s).strip("_")
    if len(s) > 120:
        s = s[:120]
    return s


class ObsidianWriter:
    def __init__(self, graph: Graph, out_dir: Path):
        self.graph = graph
        self.out_dir = Path(out_dir)

    def write_vault(self):
        vault = self.out_dir / "vault"
        vault.mkdir(parents=True, exist_ok=True)

        data = self.graph.to_dict()
        nodes = data.get("nodes", [])
        edges = data.get("edges", [])

        # Map node id -> note filename/title (handle duplicates)
        id_to_note = {}
        title_counts = {}
        for n in nodes:
            nid = n.get("id")
            title = n.get("name") or nid.split("::")[-1]
            note = _safe_note_name(title)
            if note in title_counts:
                title_counts[note] += 1
                note = f"{note}_{title_counts[note]}"
            else:
                title_counts[note] = 0
            id_to_note[nid] = note

        # Write each node as a markdown note with frontmatter and wiki links
        for n in nodes:
            nid = n.get("id")
            title = n.get("name") or nid.split("::")[-1]
            note = id_to_note[nid]
            p = vault / f"{note}.md"

            front = {
                "id": nid,
                "title": title,
                "type": n.get("type"),
                "source": n.get("path"),
                "tags": ["graphify"],
            }

            lines = []
            # YAML frontmatter
            lines.append("---")
            lines.append(json.dumps(front))
            lines.append("---")
            lines.append(f"# {title}")
            lines.append("")

            if n.get("path"):
                lines.append(f"**Source:** {n.get('path')}")
            if n.get("type"):
                lines.append(f"**Type:** {n.get('type')}")
            lines.append("")

            # Description or extra metadata
            if n.get("description"):
                lines.append(n.get("description"))
                lines.append("")

            # Outgoing links (depends_on / calls / exports)
            out_links = [e for e in edges if e.get("source") == nid]
            if out_links:
                lines.append("## Links")
                for e in out_links:
                    tgt = e.get("target")
                    rel = e.get("type") or e.get("relation") or "relates_to"
                    tgt_note = id_to_note.get(tgt)
                    if tgt_note:
                        lines.append(f"- **{rel}**: [[{tgt_note}]]")
                    else:
                        lines.append(f"- **{rel}**: {tgt}")
                lines.append("")

            # Incoming links (called by / used by)
            in_links = [e for e in edges if e.get("target") == nid]
            if in_links:
                lines.append("## Referenced By")
                for e in in_links:
                    src = e.get("source")
                    rel = e.get("type") or e.get("relation") or "relates_to"
                    src_note = id_to_note.get(src)
                    if src_note:
                        lines.append(f"- **{rel}**: [[{src_note}]]")
                    else:
                        lines.append(f"- **{rel}**: {src}")
                lines.append("")

            # Reasoning trace if present
            if n.get("reasoning"):
                lines.append("## Reasoning Trace")
                lines.append(n.get("reasoning"))
                lines.append("")

            p.write_text("\n".join(lines), encoding="utf-8")

        # also write a simple graph index for human overview
        idx = vault / "00_GRAPH_INDEX.md"
        idx_lines = ["# Graph Index", ""]
        idx_lines.append(f"Nodes: {len(nodes)}")
        idx_lines.append(f"Edges: {len(edges)}")
        idx_lines.append("")
        idx_lines.append("## Quick Links")
        for n in nodes[:200]:
            note = id_to_note.get(n.get("id"))
            title = n.get("name") or n.get("id")
            idx_lines.append(f"- [[{note}]] — {title}")

        idx.write_text("\n".join(idx_lines), encoding="utf-8")
