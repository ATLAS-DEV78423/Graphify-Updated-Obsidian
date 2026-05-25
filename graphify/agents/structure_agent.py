from typing import List
from pathlib import Path
from ..graph import Graph
from ..detectors import detect_language


class StructureAgent:
    def __init__(self, graph: Graph):
        self.graph = graph

    async def run(self, files: List[Path]):
        # add nodes for folders and files
        for p in files:
            node_id = str(p.resolve())
            node = {
                "id": node_id,
                "type": "file",
                "name": p.name,
                "path": str(p),
                "language": detect_language(p),
            }
            self.graph.add_node(node)
