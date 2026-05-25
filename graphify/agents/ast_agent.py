from typing import List
from pathlib import Path
import ast
import re
from ..graph import Graph
from ..detectors import detect_language


class ASTAgent:
    def __init__(self, graph: Graph):
        self.graph = graph

    async def run(self, files: List[Path]):
        for p in files:
            lang = detect_language(p)
            try:
                text = p.read_text(encoding="utf-8")
            except Exception:
                continue

            if lang == "Python":
                try:
                    tree = ast.parse(text)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            n = {
                                "id": f"{p.resolve()}::func::{node.name}",
                                "type": "function",
                                "name": node.name,
                                "path": str(p),
                            }
                            self.graph.add_node(n)
                            self.graph.add_edge(str(p.resolve()), n["id"], "defines")
                        if isinstance(node, ast.ClassDef):
                            n = {
                                "id": f"{p.resolve()}::class::{node.name}",
                                "type": "class",
                                "name": node.name,
                                "path": str(p),
                            }
                            self.graph.add_node(n)
                            self.graph.add_edge(str(p.resolve()), n["id"], "defines")
                except Exception:
                    continue
            elif lang == "TypeScript" or lang == "JavaScript":
                # very lightweight: find exported functions / classes
                for m in re.finditer(r"export\s+(?:function|class)\s+(\w+)", text):
                    name = m.group(1)
                    n = {
                        "id": f"{p.resolve()}::export::{name}",
                        "type": "export",
                        "name": name,
                        "path": str(p),
                    }
                    self.graph.add_node(n)
                    self.graph.add_edge(str(p.resolve()), n["id"], "exports")
