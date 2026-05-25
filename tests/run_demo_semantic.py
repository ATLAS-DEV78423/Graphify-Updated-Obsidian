import shutil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from graphify import cli


def run():
    repo = Path(__file__).resolve().parent.parent / "sample_repo"
    repo = repo.resolve()
    out = Path(__file__).resolve().parent.parent / "demo_out_semantic"
    out = out.resolve()
    # clean
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)

    print(f"Running graphify (semantic) on {repo} -> {out}")
    cli.main([str(repo), str(out)])

    emb_dir = out / "embeddings"
    assert emb_dir.exists(), "embeddings missing"
    print("Semantic demo succeeded. Embeddings at:", emb_dir)


if __name__ == "__main__":
    run()
