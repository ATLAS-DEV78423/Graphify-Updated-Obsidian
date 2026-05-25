import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from graphify.hooks import install_git_hook, install_github_workflow


def test_install_hook_and_workflow():
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        # simulate bare .git hooks
        (repo / ".git" / "hooks").mkdir(parents=True)
        out = repo / "graphify-out"
        out.mkdir()

        hook = install_git_hook(repo, out)
        assert hook.exists()
        content = hook.read_text(encoding="utf-8")
        assert "graphify post-commit" in content

        # idempotent: call again and ensure marker pair exists only once
        hook2 = install_git_hook(repo, out)
        content2 = hook2.read_text(encoding="utf-8")
        start_marker = "# >>> graphify post-commit (start) >>>"
        end_marker = "# <<< graphify post-commit (end) <<<"
        assert content2.count(start_marker) == 1
        assert content2.count(end_marker) == 1

        # install workflow
        wf = install_github_workflow(repo, out)
        assert wf.exists()
        wf_content = wf.read_text(encoding="utf-8")
        assert "name: Graphify" in wf_content


if __name__ == "__main__":
    test_install_hook_and_workflow()
    print("install hook test passed")
