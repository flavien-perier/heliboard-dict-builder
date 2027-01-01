"""Lecture des sauvegardes « SMS Backup & Restore », messages envoyés uniquement."""

import re
from collections.abc import Callable, Iterator
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET

SENT = "2"
# L'application écrit les emoji en deux références UTF-16, interdites en XML.
_SURROGATE = re.compile(rb"&#(?:5529[6-9]|55[3-9]\d\d|5[67]\d{3});")


def _sent_text(message: ET.Element) -> str | None:
    if message.tag == "sms" and message.get("type") == SENT:
        return message.get("body")
    if message.tag == "mms" and message.get("msg_box") == SENT:
        parts = (p.get("text") for p in message.iter("part") if p.get("ct") == "text/plain")
        return "\n".join(p for p in parts if p and p != "null")
    return None


def _messages(path: Path) -> Iterator[ET.Element]:
    parser = ET.XMLPullParser(events=("start", "end"))
    root = None
    with path.open("rb") as file:
        for line in file:
            parser.feed(_SURROGATE.sub(b" ", line))
            for event, element in parser.read_events():
                if root is None:
                    root = element
                elif event == "end" and element.tag in ("sms", "mms"):
                    yield element
                    root.clear()  # garde la mémoire constante
    parser.close()


def sent_messages(directory: Path, warn: Callable[[str], None]) -> Iterator[str]:
    """Texte des messages envoyés, une seule fois même s'ils sont dans plusieurs sauvegardes."""
    seen: set[bytes] = set()
    for path in sorted(directory.glob("*.xml")):
        if path.stat().st_size == 0:
            warn(f"{path.name} : fichier vide, ignoré")
            continue
        try:
            for message in _messages(path):
                text = _sent_text(message)
                if not text:
                    continue
                identity = "\0".join(
                    (message.tag, message.get("date", ""), message.get("address", ""), text)
                )
                key = sha256(identity.encode("utf-8", "replace")).digest()
                if key not in seen:
                    seen.add(key)
                    yield text
        except ET.ParseError as error:
            line, column = error.position
            warn(f"{path.name} : XML invalide (ligne {line}, colonne {column}), fin du fichier ignorée")
