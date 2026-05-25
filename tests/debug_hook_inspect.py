import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from graphify.hooks import install_git_hook

with tempfile.TemporaryDirectory() as td:
    repo = Path(td)
    (repo / '.git' / 'hooks').mkdir(parents=True)
    out = repo / 'graphify-out'
    out.mkdir()
    hook = install_git_hook(repo, out)
    print('First write:')
    print(hook.read_text())
    hook2 = install_git_hook(repo, out)
    print('\nAfter second write:')
    content2 = hook2.read_text()
    print(content2)
    print('Count of graphify post-commit:', content2.count('graphify post-commit'))
