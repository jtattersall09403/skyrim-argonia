"""Signs and banners in the piece index: what each says, so plain words find it, the palette in one listing, and a
count of a source place's signs and banners by kind as a comparator.

A base is a sign when its own words name one (sign, banner, tapestry, bunting, flag, pennant, wall hanging) or when it
is in the palette (newworld/sources/art/sign-palette.json, and the factions' banners of faction-banners.json). Its
descriptor gains a plain phrase, with what the piece was made for (its row's `made_for`; tools/places/owners.py checks a
hung one against it): a road sign is a way marker; a shop sign names its trade from the words of its editor
id and model (smith, alchemist, inn, general trader, ...); a palette piece adds what it shows and its kind. The same
words join the row's lexical words (`tags`), so "smith sign" finds a blacksmith's board before a road sign.

  python -m tools.places search palette [--kind K]        every palette piece, by kind, with what it shows
  python -m tools.places search signs-count <source-bundle> [--space S]
                                    a source place's placed signs and banners by kind and space (a reference only)
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PALETTE = ROOT / "newworld" / "sources" / "art" / "sign-palette.json"
FACTION = ROOT / "newworld" / "sources" / "art" / "faction-banners.json"

SIGN = re.compile(r"sign(?!al)|banner|tapestr|bunting|flagline|pennant|wallhanging|wallart")
ROAD = re.compile(r"roadsign|signpost|signpole|milestone|directionsign")
# a trade read from the words of a sign's editor id and model, and the plain words a drafter types for it
TRADES = [
    (r"blacksmith|smith|anvil|forge|armou?rer", "smith blacksmith forge"),
    (r"alchem|apothecar|aromatic|potion|cauldron", "alchemist apothecary potions"),
    (r"(^|[^a-z])inn([^a-z]|$)|tavern|cornerclub|flagon|meadery", "inn tavern"),
    (r"generalgoods|goods|bitsandpieces|market|trader", "general trader goods market"),
    (r"pawn", "pawnbroker"),
    (r"book", "bookseller books"),
    (r"clothier|raiment|tailor", "clothier tailor"),
    (r"magic|spell", "spell seller magic"),
    (r"fletch", "fletcher bows arrows"),
    (r"butcher", "butcher meat"),
    (r"stable", "stables horses"),
    (r"fisher", "fishery fish"),
]
CULTURE_SOURCE = {"mud-mother-grove": "Argonian", "king-of-the-murkmire": "Argonian", "htbm-cipactli": "Argonian",
                  "journey-to-baan-malur": "Dunmer"}


@lru_cache(maxsize=1)
def palette() -> dict[str, dict]:
    """key -> {kind, trade, shows, words, says}: the held pieces of sign-palette.json and the factions' banners."""
    out: dict[str, dict] = {}
    if PALETTE.exists():
        d = json.loads(PALETTE.read_text())
        kinds = d.get("kinds", {})
        for p in d.get("pieces", []):
            out[p["key"]] = p | {"says": kinds.get(p["kind"], "")}
    if FACTION.exists():
        for p in json.loads(FACTION.read_text()).get("pieces", []):
            out.setdefault(p["key"], {"kind": "faction-banner", "trade": "", "shows": f"{p['faction']}: {p['look']}",
                                      "made_for": p.get("made_for", ""),
                                      "words": "faction banner emblem argonian",
                                      "says": f"{p['faction']}'s banner, {'hung openly' if p['shown'] == 'open' else 'a secret faction: its mark is hidden'}"})
    return out


def _squashed(b: dict) -> str:
    model = (b.get("model") or "").lower().replace("\\", "/").rsplit("/", 1)[-1]
    return re.sub(r"[^a-z]", "", f"{b.get('edid') or ''}{model}{b.get('name') or ''}".lower())


def sign_words(b: dict) -> tuple[bool, str, list[str]]:
    """(is a sign, the phrase its descriptor gains, the words that join its lexical words)."""
    pal = palette().get(b.get("key", ""))
    s = _squashed(b)
    if not pal and not SIGN.search(s):
        return False, "", []
    if not pal and ROAD.search(s):
        return True, "a road's way marker pointing to towns", ["road", "way", "marker"]
    words = ["sign", "banner"] if pal else ["sign"]
    trade = ""
    if pal:
        trade = pal.get("trade") or ""
        words += pal.get("words", "").split()
    else:
        spaced = re.sub(r"([a-z])([A-Z])", r"\1 \2", f"{b.get('edid') or ''} {b.get('model') or ''}").lower()
        for pat, w in TRADES:
            if re.search(pat, s) or re.search(pat, spaced):
                trade = trade or w.split()[0]
                words += w.split()
    if trade:
        words += ["shop", "trade"]
    culture = CULTURE_SOURCE.get(b.get("source") or "")
    if culture:
        words.append(culture.lower())
    parts = ["a sign or banner, a marker of whose a place is or what is plied there"]
    if pal:
        parts += [pal.get("says", ""), "it shows " + pal.get("shows", "")]
        if pal.get("made_for"):
            parts.append("made for " + pal["made_for"])
    if trade:
        parts.append(f"shop sign of the {trade} trade")
    if culture:
        parts.append(f"{culture} piece")
    return True, "; ".join(p for p in parts if p), sorted(set(words))


def kind_of(key: str, row: dict | None = None) -> str:
    p = palette().get(key)
    if p:
        return p["kind"]
    if not row:
        return "sign"
    s = _squashed(row)
    if ROAD.search(s):
        return "road-sign"
    if "shop" in (row.get("tags") or []):
        return "shop-sign"
    return "banner-or-hanging" if re.search(r"banner|tapestr|bunting|flag|pennant|hanging", s) else "sign"


def list_palette(kind: str | None = None) -> list[str]:
    from tools.places.search.index import Index
    rows = {r["key"]: r for r in Index.open().rows}
    by = defaultdict(list)
    for k, p in palette().items():
        if not kind or p["kind"] == kind:
            by[p["kind"]].append((k, p))
    lines = []
    for kd in sorted(by):
        lines.append(f"## {kd}")
        for k, p in sorted(by[kd], key=lambda x: (x[1].get("trade") or "", x[0])):
            r = rows.get(k)
            lines.append(f"  {k}  {r.get('edid') if r else '(not in the index)'}  "
                         f"{('[' + p['trade'] + '] ') if p.get('trade') else ''}{p.get('shows', '')}"
                         f"{('  -- made for ' + p['made_for']) if p.get('made_for') else ''}")
    return lines


def count(bundle: str, space: str | None = None) -> dict:
    """A source place's placed signs and banners, counted by kind and by space, from its bundle's refs: a reference
    for the drafter's own call, never a quota."""
    from tools.places.search.index import Index, out_dir
    d = out_dir() / "bundles" / (bundle if bundle.startswith("src.") else f"src.{bundle}")
    rows = {r["key"]: r for r in Index.open().rows}
    total, per = Counter(), defaultdict(Counter)
    for f in sorted((d / "spaces").glob("*/refs.jsonl")):
        if space and f.parent.name != space:
            continue
        for line in f.open(encoding="utf-8"):
            if not line.strip():
                continue
            ref = json.loads(line)
            r = rows.get(ref.get("base"))
            if r and r.get("sign"):
                kd = kind_of(r["key"], r)
                total[kd] += 1
                per[f.parent.name][f"{kd} {r.get('edid')}"] += 1
    return {"bundle": d.name, "by_kind": dict(total), "by_space": {s: dict(c) for s, c in per.items()}}
