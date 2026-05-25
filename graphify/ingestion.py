from pathlib import Path
from typing import List


def ingest_repo(repo_path: Path) -> List[Path]:
    """Return a list of file paths under the repo (skips .git)."""
    repo = Path(repo_path)
    files = []
    for p in repo.rglob("*"):
        if ".git" in p.parts:
            continue
        if p.is_file():
            files.append(p)
    return files
