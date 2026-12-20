"""What a new player knows at a place, and a gloss for each of a speaker's own terms outside it (talk-write; the
writing rule B04 of dialogue-write/bans.yaml reads the list).

The list: `player_knows` of newworld/story/talk/knows.yaml (the 45d bar: Morrowind-level knowledge, none of
Argonia's) with the place's own name and its region's. A term is a gloss form of knows.yaml or of the glossary
(story/data/db/glossary_term.jsonl with its forms), found in the text a brief hands the speaker; each one outside the
list is given with its gloss, knows.yaml's first (it speaks of 4E 201; the glossary may speak of an earlier era).
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import yaml

from tools.argonia_world import db

KNOWS = db.REPO / "newworld/story/talk/knows.yaml"
GLOSSARY = db.REPO / "story/data/db"


@lru_cache(maxsize=None)
def _data(path: Path = KNOWS) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


@lru_cache(maxsize=None)
def glosses(path: Path = KNOWS, glossary: Path = GLOSSARY) -> tuple[tuple[str, tuple[str, ...], str, str], ...]:
    """(term, its forms, gloss, source) for every term, knows.yaml's first and the glossary's after it."""
    out, seen = [], set()
    for g in _data(path).get("glosses") or []:
        forms = tuple(g.get("forms") or [g["term"]])
        out.append((g["term"], forms, g["gloss"], g.get("source", str(path))))
        seen |= {f.lower() for f in forms}
    terms = glossary / "glossary_term.jsonl"
    forms_f = glossary / "glossary_form.jsonl"
    if terms.exists() and forms_f.exists():
        fs: dict[str, list[str]] = {}
        for ln in forms_f.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                r = json.loads(ln)
                fs.setdefault(r["glossary_term_id"], []).append(r["value"])
        for ln in terms.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            t = json.loads(ln)
            f = tuple(x for x in fs.get(t["id"], []) if x.lower() not in seen)
            if f and not t.get("opaque"):
                out.append((f[0], f, t["gloss"], f"{terms.relative_to(db.REPO) if terms.is_relative_to(db.REPO) else terms} ({t['id']})"))
                seen |= {x.lower() for x in f}
    return tuple(out)


def player_knows(place_name: str, region_name: str | None = None, path: Path = KNOWS) -> list[str]:
    return list(_data(path).get("player_knows") or []) + [n for n in (place_name, region_name) if n]


def _said(text: str, form: str) -> bool:
    flags = re.I if form == form.lower() else 0
    return re.search(rf"(?<![\w-]){re.escape(form)}(?![\w-])", text, flags) is not None


def terms_in(text: str, knows: list[str]) -> list[tuple[str, str, str]]:
    """(term, gloss, source) of each term said in `text` that the player does not know, in glossary order."""
    known = {k.lower() for k in knows}
    out = []
    for term, forms, gloss, src in glosses():
        if term.lower() in known or any(f.lower() in known for f in forms):
            continue
        if any(_said(text, f) for f in forms):
            out.append((term, gloss, src))
    return out


def section(text: str, place_name: str, region_name: str | None) -> list[str]:
    """The brief's section: the player-knows list, then each of the speaker's own terms with its gloss."""
    knows = player_knows(place_name, region_name)
    L = ["## What a new player knows (B04: anything else is glossed in the same line, or left out)",
         "- " + ", ".join(knows)]
    own = terms_in(text, knows)
    if own:
        L.append("- your own terms a new player does not know, each with a few words you can gloss it with (in your "
                 "own voice; once a line has glossed it, later lines of the same answer may use it bare):")
        L += [f"  - {t}: {g}" for t, g, _ in own]
    return L + [""]
