from pathlib import Path
import time
import subprocess
import sys


def _git_head(repo: Path) -> str | None:
    git_dir = repo / ".git"
    if not git_dir.exists():
        return None
    try:
        out = subprocess.check_output([sys.executable, "-c", "import subprocess,sys;print(subprocess.check_output(['git','rev-parse','HEAD']).decode().strip())"], cwd=str(repo), text=True)
        return out.strip()
    except Exception:
        try:
            # fallback to reading HEAD file
            head = (repo / ".git" / "HEAD").read_text(encoding="utf-8").strip()
            if head.startswith("ref: "):
                ref = head.split(" ", 1)[1]
                refp = repo / ".git" / ref
                if refp.exists():
                    return refp.read_text(encoding="utf-8").strip()
            return head
        except Exception:
            return None


def watch_repo(repo: Path, out: Path, interval: int = 5, once: bool = False):
    repo = Path(repo)
    out = Path(out)
    prev = _git_head(repo)
    if once:
        # run pipeline once and exit
        subprocess.run([sys.executable, "-m", "graphify.cli", str(repo), str(out)])
        return

    while True:
        cur = _git_head(repo)
        if cur and cur != prev:
            prev = cur
            print(f"[graphify.watch] detected change {cur} - running pipeline")
            subprocess.run([sys.executable, "-m", "graphify.cli", str(repo), str(out)])
        time.sleep(interval)
