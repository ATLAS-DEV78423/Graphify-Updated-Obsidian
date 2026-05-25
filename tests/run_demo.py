import shutil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from graphify import cli


def run():
    repo = Path(__file__).resolve().parent.parent / "sample_repo"
    repo = repo.resolve()
    out = Path(__file__).resolve().parent.parent / "demo_out"
    out = out.resolve()
    # clean
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)

    print(f"Running graphify on {repo} -> {out}")
    cli.main([str(repo), str(out)])

    graph_file = out / "graph.json"
    vault = out / "vault"
    assert graph_file.exists(), "graph.json missing"
    assert vault.exists(), "vault missing"
    print("Demo succeeded. Outputs:")
    print(graph_file)
    print(vault)


if __name__ == "__main__":
    run()
