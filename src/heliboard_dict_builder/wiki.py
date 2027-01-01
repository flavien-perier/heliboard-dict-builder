"""Récupération du wiki et extraction de sa prose."""

import re
import subprocess
from collections.abc import Callable, Iterator
from pathlib import Path

from markdown_it import MarkdownIt

URL = "https://github.com/flavien-perier/wiki-articles"
_FRONT_MATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
_MARKDOWN = MarkdownIt("commonmark").enable("table")


def update(cache: Path, warn: Callable[[str], None]) -> None:
    if not (cache / ".git").exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--quiet", "--depth", "1", URL, str(cache)], check=True)
        return
    pull = subprocess.run(["git", "-C", str(cache), "pull", "--quiet", "--ff-only"])
    if pull.returncode:
        warn("mise à jour du wiki impossible, utilisation de la copie locale")


def prose(markdown: str) -> str:
    """Texte rédigé seulement : ni en-tête, ni code, ni HTML, ni adresse de lien."""
    blocks = []
    for token in _MARKDOWN.parse(_FRONT_MATTER.sub("", markdown)):
        if token.type != "inline":
            continue
        parts = []
        for child in token.children or []:
            if child.type == "text":
                parts.append(child.content)
            elif child.type == "softbreak":
                parts.append(" ")
            elif child.type in ("hardbreak", "code_inline", "image", "html_inline"):
                parts.append(" | ")  # coupe la suite de mots
        blocks.append("".join(parts))
    return "\n".join(blocks)


def articles(directory: Path) -> Iterator[str]:
    for path in sorted((directory / "articles").rglob("*.md")):
        if not path.stem.endswith("-en"):
            yield prose(path.read_text(encoding="utf-8"))
