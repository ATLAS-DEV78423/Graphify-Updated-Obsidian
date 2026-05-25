"""Run the external cloned `graphify` extractor and return JSON extraction if possible."""
import subprocess
import sys
import json
from pathlib import Path


def run_external_extract(repo_path: Path):
    """Call the external cloned graphify's extract CLI and return parsed JSON.

    Falls back gracefully (returns None) if invocation fails.
    """
    # locate the external package in workspace
    base = Path(__file__).resolve().parents[2] / "external" / "graphify"
    if not base.exists():
        return None
    # run: python -m graphify.extract <repo>
    cmd = [sys.executable, "-m", "graphify.extract", str(repo_path)]
    try:
        proc = subprocess.run(cmd, cwd=str(base), capture_output=True, text=True, timeout=60)
        if proc.returncode != 0:
            return None
        out = proc.stdout.strip()
        if not out:
            return None
        return json.loads(out)
    except Exception:
        return None
