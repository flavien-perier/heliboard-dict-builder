"""Compilation du .dict avec l'outil AOSP."""

import subprocess
import tempfile
import time
import urllib.request
from hashlib import sha256
from pathlib import Path

from .model import Entry

URL = (
    "https://codeberg.org/Helium314/aosp-dictionaries/raw/commit/"
    "ff0cd52be8d9530200fefe8b296c53d4f662091e/dicttool_aosp.jar"
)
SHA256 = "a8c5bd21f631ed0a92235d42d2fe83af5d70216172bf7e22781a9a946858237e"


def combined(model: dict[str, Entry], timestamp: int) -> str:
    # Le type « personal » s'ajoute au dictionnaire « main » au lieu de le remplacer.
    lines = [
        f"dictionary=personal:fr,locale=fr,description=Dictionnaire personnel,"
        f"date={timestamp},version={timestamp // 86400}"
    ]
    for word, entry in model.items():
        lines.append(f" word={word},f={entry.frequency}")
        for following, frequency in sorted(entry.next.items(), key=lambda item: -item[1]):
            lines.append(f"  bigram={following},f={frequency}")
    return "\n".join(lines) + "\n"


def jar(cache: Path) -> Path:
    path = cache / "dicttool_aosp.jar"
    if not path.exists():
        with urllib.request.urlopen(URL, timeout=60) as response:
            data = response.read()
        if sha256(data).hexdigest() != SHA256:
            raise RuntimeError("dicttool : somme SHA-256 inattendue")
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    elif sha256(path.read_bytes()).hexdigest() != SHA256:
        raise RuntimeError(f"{path} : somme SHA-256 inattendue, supprime ce fichier")
    return path


def compile_dict(model: dict[str, Entry], output: Path, cache: Path) -> None:
    tool = jar(cache)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Dossier privé, supprimé ensuite : la liste contient des mots des SMS.
    with tempfile.TemporaryDirectory() as directory:
        source, result = Path(directory, "words.combined"), Path(directory, "out.dict")
        source.write_text(combined(model, int(time.time())), encoding="utf-8")
        command = ["java", "-Dfile.encoding=UTF-8", "-jar", str(tool), "makedict"]
        run = subprocess.run([*command, "-s", str(source), "-d", str(result)], capture_output=True)
        if run.returncode or not result.exists() or not result.stat().st_size:
            # La sortie de l'outil peut citer des mots : on ne l'affiche pas.
            raise RuntimeError(f"dicttool a échoué (code {run.returncode})")
        output.write_bytes(result.read_bytes())
