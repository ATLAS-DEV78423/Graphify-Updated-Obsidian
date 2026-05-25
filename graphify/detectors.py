from pathlib import Path


EXT_LANG = {
    ".py": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".md": "Markdown",
}


def detect_language(path: Path):
    return EXT_LANG.get(path.suffix.lower(), "Unknown")
