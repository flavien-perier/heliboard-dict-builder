"""Découpage d'un texte en suites de mots consécutifs."""

import re
from typing import NamedTuple

_PRIVATE = re.compile(
    r"(?:https?://|www\.)\S+"  # liens
    r"|\S+@\S+"  # e-mails
    r"|\b[\w-]+(?:\.[\w-]+)*\.(?:com|fr|net|org|io|eu|be|ch|dev|app|me|info)\b(?:/\S*)?",
    re.IGNORECASE,
)
_WORD = re.compile(r"\w+(?:['-]\w+)*")
_SENTENCE_END = re.compile(r"[.!?…\n:]")
MAX_LENGTH = 40  # le format .dict s'arrête à 48


class Token(NamedTuple):
    word: str
    starts_sentence: bool  # sa majuscule éventuelle n'est pas significative


def segments(text: str) -> list[list[Token]]:
    """Seuls deux mots séparés par de simples espaces se suivent dans un segment."""
    text = text.replace("’", "'").replace("\r", "\n")
    text = _PRIVATE.sub(" | ", text)
    result: list[list[Token]] = [[]]
    end, starts = 0, True
    for match in _WORD.finditer(text):
        gap, end = text[end : match.start()], match.end()
        starts = starts or bool(_SENTENCE_END.search(gap))
        if gap.strip() or "\n" in gap:
            result.append([])
        word = match.group()
        if all(c.isalpha() or c in "'-" for c in word) and len(word) <= MAX_LENGTH:
            result[-1].append(Token(word, starts))
        else:  # contient un chiffre ou un « _ » : numéro, code, identifiant
            result.append([])
        starts = False
    return [s for s in result if s]
