"""Every minor place's name says where it comes from (docs/design/places-of-wonder.md, "Names").

A record's `name_from` is one of:

    {"from": "map"}                                 the name stands on Project Tamriel's map; "tweak" says what was changed
    {"from": "lore", "source": "Lore:Slough Point"} the lore has a place of this name here
    {"from": "built", "by": "who gave it and when", "language": "jel", "means": "what the whole means",
     "like": "a lore name of the same pattern, and its page",
     "words": [{"word": "Norg", "means": "forbidden", "source": "The Sharper Tongue: A Jel Primer"}, ...]}

A word may have a `language` of its own ("person" for somebody's name). Jel and Ayleid words are read from the tables of
docs/research/place-names.md, where each has its meaning and source.

    python3 -m tools.newworld.place_names check                     # every minor place; exit 1 on a fault
    python3 -m tools.newworld.place_names check --base origin/main  # only a name, or a derivation, that changed since BASE
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

from tools.newworld import discovery, place_record

TABLES = Path(__file__).resolve().parents[2] / "docs/research/place-names.md"
LANGUAGES = {"jel", "ayleid", "dunmer", "imperial", "english", "person"}
SMALL = {"the", "of", "a", "an", "in", "on", "at", "and", "under"}
THE_SHARE = 20      # at most one built name in this many begins with "The" (four of 130 do in the lore)


def _section(text: str, head: str) -> str:
    m = re.search(rf"^#+ {re.escape(head)}.*?\n(.*?)(?=^#+ |\Z)", text, re.M | re.S)
    if not m:
        raise ValueError(f"{TABLES}: no section {head!r}")
    return m.group(1)


def lexicon(path: Path = TABLES) -> dict[str, dict[str, str]]:
    """Each language's words with a stated meaning, as the research lists them."""
    text = path.read_text(encoding="utf-8")
    jel = {}
    for ln in _section(text, "4. Jel lexicon").splitlines():
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if ln.startswith("|") and len(c) == 3 and "not stated" not in c[1] and not set(c[0]) <= set("-") and c[0] != "word":
            jel[c[0].lower().strip("-")] = c[1]
    ayleid = {}
    for ln in _section(text, "Ayleid / Barsaebic").splitlines():
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if ln.startswith("|") and len(c) == 5 and c[0] not in ("Element", "---"):
            for w, m in ((c[0], c[1]), (c[3], c[4])):
                ayleid[re.sub(r"\(.*?\)", "", w).lower()] = m
    return {"jel": jel, "ayleid": ayleid}


def _tokens(name: str) -> list[str]:
    return [t for w in re.split(r"[\s-]+", name.lower().replace("’", "'")) if (t := re.sub(r"'s?$", "", w)) and t not in SMALL]


def faults_of(name: str, name_from: dict | None, on_map: bool, lex: dict[str, dict[str, str]]) -> list[str]:
    f = name_from
    if not f:
        return [] if on_map else ["no `name_from`: say who gave the name, when, and from which attested words"]
    kind = f.get("from")
    if kind == "map":
        return [] if on_map or f.get("tweak") else ["`name_from` says the map, and the map does not have this name: write what was changed in `tweak`"]
    if kind == "lore":
        return [] if f.get("source") else ["`name_from` says the lore and gives no `source`"]
    if kind != "built":
        return [f"`name_from` has from {kind!r}: want map, lore or built"]
    out = [f"`name_from` lacks {k!r}" for k in ("by", "language", "means", "like") if not f.get(k)]
    words = f.get("words") or []
    if not words:
        return out + ["`name_from` lists no words"]
    said = [str(w.get("word", "")).lower() for w in words]
    for w, row in zip(said, words):
        out += [f"the word {w!r} lacks {k!r}" for k in ("means", "source") if not row.get(k)]
        lang = row.get("language") or f.get("language")
        if lang not in LANGUAGES:
            out.append(f"the word {w!r} is of {lang!r}: want one of {', '.join(sorted(LANGUAGES))}")
        elif lang in lex and w not in lex[lang]:
            out.append(f"{w!r} is no {lang.capitalize()} word with a stated meaning in docs/research/place-names.md")
    whole = "|".join(re.escape(x) for x in sorted({p for w in said for p in (w, *_tokens(w))} - {""}, key=len, reverse=True))
    out += [f"{t!r} is in the name and not in the derivation" for t in _tokens(name) if not re.fullmatch(f"(?:{whole})+", t)]
    return out


def check(recs: dict[str, dict], place: dict[str, dict], only: set[str] | None = None,
          lex: dict[str, dict[str, str]] | None = None) -> list[str]:
    """`recs` are the minor places' records. `only` limits the places read; the share of "The" is of the whole set."""
    lex = lex or lexicon()
    name = {i: r.get("name") or place[i]["name"] for i, r in recs.items()}
    held = Counter(p["name"].lower() for i, p in place.items() if i not in recs) + Counter(n.lower() for n in name.values())
    out = []
    for i, r in sorted(recs.items()):
        if only is None or i in only:
            bad = faults_of(name[i], r.get("name_from"), discovery.on_the_map(r, place[i]), lex)
            if held[name[i].lower()] > 1:
                bad.append("another place has this name")
            out += [f"{i} ({name[i]}): {b}" for b in bad]
    if only is None:
        ours = [name[i] for i, r in recs.items() if not discovery.on_the_map(r, place[i])]
        the = [n for n in ours if n.startswith("The ")]
        if len(the) * THE_SHARE > len(ours):
            out.append(f"{len(the)} of our {len(ours)} names begin with 'The': at most one in {THE_SHARE}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("act", choices=("check",))
    ap.add_argument("--base")
    a = ap.parse_args(argv)
    minor, place, _ = discovery.load()
    only = None
    stand = place_record.kept()         # signed-off places keep their names, whatever gave them
    if not a.base:
        minor = {i: r for i, r in minor.items() if i not in stand}
    else:
        old = place_record.records(a.base)
        only = {i for i, r in minor.items() if any(r.get(k) != old.get(i, {}).get(k) for k in ("name", "name_from"))} - stand
    bad = check(minor, place, only)
    print("\n".join(bad))
    print(f"place names: {len(minor) if only is None else len(only)} read, {len(bad)} fault(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
