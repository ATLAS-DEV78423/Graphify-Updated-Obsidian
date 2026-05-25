import json
from typing import Dict, List


class Graph:
    def __init__(self):
        self.nodes: Dict[str, Dict] = {}
        self.edges: List[Dict] = []

    def add_node(self, node: Dict):
        nid = node.get("id")
        if nid in self.nodes:
            # merge metadata simply
            self.nodes[nid].update(node)
        else:
            self.nodes[nid] = node

    def add_edge(self, source: str, target: str, etype: str):
        self.edges.append({"source": source, "target": target, "type": etype})

    def to_dict(self):
        return {"nodes": list(self.nodes.values()), "edges": self.edges}

    def to_json(self):
        return json.dumps(self.to_dict(), indent=2)
