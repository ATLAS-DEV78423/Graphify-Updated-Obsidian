import subprocess
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from graphify import query as gquery


def test_query_workflow():
    # ensure semantic demo run
    demo = Path(__file__).resolve().parent / "run_demo_semantic.py"
    subprocess.run([sys.executable, str(demo)], check=True)

    out = Path(__file__).resolve().parent / ".." / "demo_out_semantic"
    out = out.resolve()
    res = gquery.query_index(out, "auth", k=3)
    assert isinstance(res, list)
    assert len(res) > 0


if __name__ == "__main__":
    test_query_workflow()
    print("test_query passed")
