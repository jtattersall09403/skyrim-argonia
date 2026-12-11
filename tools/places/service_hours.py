"""The hours a person says they trade, read from their own Services lines (newworld/story/talk/<place>/<place>.<id>.tsv,
`talk.services`): "from eight until seven in the evening", "between nine and six", "I open at eight in the morning and
close at eight in the evening". The services check holds them to the person's vendor faction's hours, so where and
when a trader says they sell, they sell (F132: Meeja-Tsoi's line said eight until seven, her vendor record two until
seven).

A line spoken of someone else (it names another person of the place) is not the speaker's own hours, nor is one that
does not speak of the speaker (it opens with neither I, My, We nor Our, nor "At my").
"""
from __future__ import annotations

import re
from pathlib import Path

NUM = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
NUM.update({"noon": 12, "midday": 12, "midnight": 24})
_T = (r"(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|noon|midday|midnight|\d{1,2})"
      r"(?:\s+(in the morning|in the afternoon|in the evening|at night|o'clock))?")
PAIRS = [re.compile(r"from\s+" + _T + r"\s+(?:until|till|to)\s+" + _T, re.I),
         re.compile(r"between\s+" + _T + r"\s+and\s+" + _T, re.I),
         re.compile(r"(?:open|start)\w*(?:\s+\w+)?\s+at\s+" + _T + r".*?(?:close|stop|shut|finish)\w*\s+at\s+" + _T, re.I)]
OWN = re.compile(r"(I|My|We|Our|At my)\b")


def _hour(word: str, suffix: str | None, after: int | None = None) -> int:
    w = word.lower()
    h = int(w) if w.isdigit() else NUM[w]
    if w in ("noon", "midday", "midnight"):
        return h
    if suffix and suffix.lower() in ("in the afternoon", "in the evening", "at night") and h < 12:
        return h + 12
    if after is not None and h <= after and h < 12:   # "from eight until seven": the end is the evening's
        return h + 12
    return h


def ranges(text: str) -> list[tuple[int, int]]:
    """Every (start, end) hour pair a line states, on the 24-hour clock."""
    out = []
    for rx in PAIRS:
        for m in rx.finditer(text):
            a = _hour(m.group(1), m.group(2))
            out.append((a, _hour(m.group(3), m.group(4), a)))
    return out


def own_lines(talk: Path, others: set[str]) -> list[str]:
    """A person's own Services lines; `others`: the names of the place's other people, whose trade a line may tell."""
    if not talk.is_file():
        return []
    out = []
    for ln in talk.read_text(encoding="utf-8").splitlines():
        key, _, text = ln.partition("\t")
        if key == "talk.services" and OWN.match(text) and not any(o and o in text for o in others):
            out.append(text)
    return out


def said_hours(talk: Path, others: set[str]) -> tuple[int, int] | None:
    """The span of hours a person's own Services lines state (earliest start, latest end), or None where they state
    none."""
    got = [r for text in own_lines(talk, others) for r in ranges(text)]
    return (min(a for a, _ in got), max(b for _, b in got)) if got else None


def _bare(name: str) -> str:
    return re.sub(r"^the\s+", "", name.strip(), flags=re.I).lower()


def said_places(talk: Path, others: set[str], rooms: list[str]) -> set[str]:
    """The rooms of the place (by the names their doors show) a person's own Services lines name."""
    text = " ".join(own_lines(talk, others)).lower()
    return {r for r in rooms if r and _bare(r) in text}
