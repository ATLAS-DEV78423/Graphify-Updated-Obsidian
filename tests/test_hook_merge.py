import tempfile
from pathlib import Path
from graphify.hooks import install_git_hook


def test_hook_merge_preserves_shebang_and_removes_duplicates():
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        (repo / '.git' / 'hooks').mkdir(parents=True)
        out = repo / 'graphify-out'
        out.mkdir()

        hook = repo / '.git' / 'hooks' / 'post-commit'
        # create a complex existing hook with shebang and other commands
        original = """#!/bin/sh
echo pre-hook
python -m graphify.cli /old/path /old/out || true
echo post-hook
"""
        hook.write_text(original, encoding='utf-8')

        new_hook = install_git_hook(repo, out)
        content = new_hook.read_text(encoding='utf-8')

        # shebang preserved
        assert content.startswith('#!')
        # other commands preserved
        assert 'echo pre-hook' in content
        assert 'echo post-hook' in content
        # only one marked start/end
        assert content.count('# >>> graphify post-commit (start) >>>') == 1
        assert content.count('# <<< graphify post-commit (end) <<<') == 1
        # no stray markerless graphify invocation
        assert 'python -m graphify.cli /old/path /old/out' not in content
