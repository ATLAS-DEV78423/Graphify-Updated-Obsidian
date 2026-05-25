import subprocess
from pathlib import Path
import sys

def test_watch_once():
    repo = Path(__file__).resolve().parent.parent / "sample_repo"
    out = Path(__file__).resolve().parent.parent / "demo_out_watch"
    if out.exists():
        import shutil
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-m", "graphify.cli", "watch", str(repo), str(out), "--once"], check=True)
    assert (out / "graph.json").exists()


if __name__ == "__main__":
    test_watch_once()
    print("watch test passed")
