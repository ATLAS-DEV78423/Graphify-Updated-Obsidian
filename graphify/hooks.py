from pathlib import Path
import os


def install_git_hook(repo: Path, out: Path):
        repo = Path(repo)
        hook_dir = repo / ".git" / "hooks"
        hook_dir.mkdir(parents=True, exist_ok=True)
        hook = hook_dir / "post-commit"
        # idempotent section markers
        start_marker = "# >>> graphify post-commit (start) >>>"
        end_marker = "# <<< graphify post-commit (end) <<<"
        new_section = f"{start_marker}\npython -m graphify.cli {repo} {out} || true\n{end_marker}\n"

        def _safe_install(hook_path: Path, section: str):
                # Read existing content if any
                if hook_path.exists():
                        content = hook_path.read_text(encoding="utf-8")
                else:
                        content = ""

                # If markers present, remove the entire marked block first
                if start_marker in content and end_marker in content:
                        pre = content.split(start_marker, 1)[0]
                        post = content.split(end_marker, 1)[1]
                        base = pre + post
                else:
                        base = content

                # Remove any stray graphify invocations (markerless) to avoid duplicates
                cleaned_lines = []
                for line in base.splitlines():
                        if 'python -m graphify.cli' in line or 'graphify post-commit' in line:
                                continue
                        cleaned_lines.append(line)
                base = "\n".join(cleaned_lines)
                if base and not base.endswith("\n"):
                        base += "\n"

                # Preserve shebang at top if present, insert after it
                out_content = None
                if base.startswith('#!'):
                        first_nl = base.find('\n')
                        insert_at = first_nl + 1
                        out_content = base[:insert_at] + section + base[insert_at:]
                else:
                        out_content = base + section

                hook_path.write_text(out_content, encoding="utf-8")

        _safe_install(hook, new_section)

        try:
                hook.chmod(0o755)
        except Exception:
                pass
        return hook


def install_github_workflow(repo: Path, out: Path, branch: str = "main", schedule: str | None = None):
        """Write a GitHub Actions workflow that runs graphify on push and PRs.

        Args:
                repo: repository path
                out: output path passed to graphify at runtime
                branch: branch name to trigger on (default: main)
                schedule: optional cron string to add a scheduled trigger
        """
        repo = Path(repo)
        wf_dir = repo / ".github" / "workflows"
        wf_dir.mkdir(parents=True, exist_ok=True)
        wf = wf_dir / "graphify.yml"

        schedule_block = ""
        if schedule:
                # include a scheduled cron trigger
                schedule_block = f"\n    schedule:\n        - cron: '{schedule}'\n"

        content = f"""name: Graphify

on:
        push:
                branches: [ {branch} ]
        pull_request:
                types: [opened, synchronize, reopened]{schedule_block}

jobs:
        graphify:
                runs-on: ubuntu-latest
                steps:
                        - uses: actions/checkout@v4
                        - name: Set up Python
                                uses: actions/setup-python@v4
                                with:
                                        python-version: '3.11'
                        - name: Install requirements
                                run: |
                                        python -m pip install --upgrade pip
                                        pip install -r requirements.txt || true
                        - name: Run graphify
                                run: |
                                        python -m graphify.cli {repo} {out}
"""
        wf.write_text(content, encoding="utf-8")
        return wf
