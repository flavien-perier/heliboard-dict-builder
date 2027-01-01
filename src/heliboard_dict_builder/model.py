"""Chaîne de Markov d'ordre 1, mélangeant deux sources selon un poids fixe."""

import math
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field

from .text import Token, segments

# Bornes du dictionnaire français officiel : un mot personnel rare ne doit pas
# passer devant un mot français courant.
MIN_FREQUENCY, MAX_FREQUENCY = 75, 221
MAX_BIGRAM_FREQUENCY = 250
LOG_BASE = math.log(1.15)  # un cran de fréquence divise la probabilité par 1,15


@dataclass
class Counts:
    words: Counter[str] = field(default_factory=Counter)
    pairs: Counter[tuple[str, str]] = field(default_factory=Counter)
    followed: Counter[str] = field(default_factory=Counter)


@dataclass
class Entry:
    frequency: int
    next: dict[str, int]


def _spellings(tokens: Iterable[Token]) -> dict[str, str]:
    """Casse la plus fréquente de chaque mot, hors début de phrase."""
    seen: dict[str, Counter[str]] = defaultdict(Counter)
    for word, starts_sentence in tokens:
        if not starts_sentence:
            seen[word.lower()][word] += 1
    return {low: max(forms, key=lambda w: (forms[w], w == low, w)) for low, forms in seen.items()}


def _count(source: list[list[Token]], spelling: dict[str, str]) -> Counts:
    counts = Counts()
    for segment in source:
        words = [spelling.get(t.word.lower(), t.word.lower()) for t in segment]
        counts.words.update(words)
        for previous, following in zip(words, words[1:]):
            counts.pairs[previous, following] += 1
            counts.followed[previous] += 1
    return counts


def count_sources(sms: Iterable[str], wiki: Iterable[str]) -> tuple[Counts, Counts]:
    sources = [[s for text in texts for s in segments(text)] for texts in (sms, wiki)]
    spelling = _spellings(t for source in sources for segment in source for t in segment)
    return _count(sources[0], spelling), _count(sources[1], spelling)


def _mix(weighted: list[tuple[float, int, int]]) -> float:
    """Moyenne pondérée de (poids, occurrences, total), sans les sources muettes."""
    known = [(weight, n / total) for weight, n, total in weighted if total]
    return sum(w * p for w, p in known) / sum(w for w, _ in known)


def word_probability(word: str, sms: Counts, wiki: Counts, sms_weight: float) -> float:
    return _mix([
        (sms_weight, sms.words[word], sms.words.total()),
        (1, wiki.words[word], wiki.words.total()),
    ])


def transition_probability(pair: tuple[str, str], sms: Counts, wiki: Counts, sms_weight: float) -> float:
    return _mix([
        (sms_weight, sms.pairs[pair], sms.followed[pair[0]]),
        (1, wiki.pairs[pair], wiki.followed[pair[0]]),
    ])


def build(sms: Counts, wiki: Counts, sms_weight: float = 2, min_count: int = 2) -> dict[str, Entry]:
    kept = [w for w, n in (sms.words + wiki.words).items() if n >= min_count]
    if not kept:
        return {}
    probability = {w: word_probability(w, sms, wiki, sms_weight) for w in kept}
    low, high = math.log(min(probability.values())), math.log(max(probability.values()))
    span = (high - low) or 1
    model = {
        w: Entry(round(MIN_FREQUENCY + (MAX_FREQUENCY - MIN_FREQUENCY) * (math.log(p) - low) / span), {})
        for w, p in sorted(probability.items(), key=lambda item: (-item[1], item[0]))
    }
    for pair, n in (sms.pairs + wiki.pairs).items():
        previous, following = pair
        if n < min_count or previous not in model or following not in model:
            continue
        # n / (n + 2) : une paire vue deux fois n'est pas une certitude.
        p = transition_probability(pair, sms, wiki, sms_weight) * n / (n + 2)
        frequency = round(MAX_BIGRAM_FREQUENCY + math.log(p) / LOG_BASE)
        if frequency > model[following].frequency:  # sinon la paire n'apporte rien
            model[previous].next[following] = frequency
    return model
