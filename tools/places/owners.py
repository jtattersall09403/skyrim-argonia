"""A banner or sign hangs only on what its owner runs: every hung piece whose palette row says what it was made for is
tied to a door, a room or the place itself whose records name that owner or trade.

`python -m tools.places owners <place>` prints the faults; `--all` runs every drafted place; `--list` prints every
owner piece hung with what it is tied to. The draft check runs `faults`.

What a piece was made for. Each row of newworld/sources/art/faction-banners.json, sign-palette.json and
trade-marks.json carries `made_for` (plain words, shown in the piece index) and, for a piece made for one owner or one
trade, `owner`: {"faction": name, "words": [...]} or {"trade": t} or {"words": [...]} (a kind of house: an elders'
house, a xanmeer). A row with no `owner` is a piece any household may hang (a chime, a totem, bunting) and is not
checked here.

What a hung piece is tied to:
  - a piece inside a room: that room;
  - a piece outside with `marks` on its ref: the room it names (a space id), whose door must stand within REACH, or
    "place" (the whole place: a camp, a fort, a ship that is the owner's);
  - any other piece outside: each room whose load door stands within REACH (signs stand a few steps from the door
    they name), and each person whose work spot outside stands within REACH (a stall, a stop).
A room is also a faction's where the place's influences (newworld/story/data/db/place_influence.jsonl) give it that
faction's hall. A faction's banner is also tied where the place record's holder (`held_by`) or a "state" influence
names that faction, the faction whose banner the place carries: at a way in (within WAY_REACH of its threshold in approaches.json, or beside its road out within
ROUTE_REACH), at the place's seat of power and civic buildings, and anywhere in a small ground wholly its holder's
(an outpost, a camp, a fort: WHOLE) (a room whose records name a seat, council, levy,
guard, watch, barracks, jail, keep and the like). Another faction's banner hangs on its own room or locale; a trade's
sign on a room or stall of that trade.

What the records say of a room: its id and the name on its door, every line of the place's design documents that
names it (but a line that tells where signs and banners hang, which is no record of whose a room is), and the services
of the people who live in it or work in it (their work post, or a work hour of their day's routine). Of the place: its record's holder, summary and
notes and its factions. A trade is met by a worker's service of that trade, or by the trade's words in those records;
an owner by its words in them.
"""
from __future__ import annotations

import json
import math
import re
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld" / "places"
ART = ROOT / "newworld" / "sources" / "art"
DB = ROOT / "newworld" / "story" / "data" / "db"
STORY_DB = ROOT / "story" / "data" / "db"
DESIGN_DOCS = ROOT / "docs" / "design" / "places"
SIGNS = re.compile(r"banner|sign|disc\b|discs\b")   # a line that tells where signs hang is not a record of whose
REACH = 10 * 70.0
# a test ground of stations, not a place of the world: its posts tell stations apart (the lead, 2026-12-07)
EXEMPT = {"proving-ground"}
# a small ground wholly its holder's (Skyrim's war camps fly their side's banners at the tents, its forts on gate and
# walls): the holder's banner may hang anywhere in it
WHOLE = {"outpost", "tribal-camp", "outlaw-camp", "logging-camp", "fort", "keep", "lighthouse", "station", "ferry", "mine",
         "quarry", "farm", "homestead"}
WAY_REACH = 20 * 70.0        # a banner flanking a way in stands within 20 m of its threshold
ROUTE_REACH = 8 * 70.0       # or on a pole beside its road out to the world (Skyrim's approach banners)
# a place's seat of power and civic buildings: where the faction that runs the place flies its banner
CIVIC = re.compile(r"\b(seat|council|xanmeer|assembly|levy|guard|watch|barracks|jail|wardens|keep|longhouse|"
                   r"court|customs|toll|garrison)\b")            # 10 m: a sign stands a few steps from the door it names

# a trade's services (people.jsonl services[].kind) and the words that name it in a record
TRADES = {
    "inn": ({"inn-room"}, ["inn", "lodge", "lodging", "tavern", "cornerclub"]),   # a food seller is an innkeeper
                                                                                  # vendor too: only a bed or mat counts
    "smith": ({"trader-blacksmith"}, ["smith", "forge"]),
    "alchemist": ({"trader-apothecary"}, ["alchemist", "apothecary", "sap seller", "balm"]),
    "spells": ({"trader-spells"}, ["spell", "mage", "tree-minders' hall"]),
    "clothier": ({"trader-clothier"}, ["clothier", "weaver", "tailor"]),
    "bookseller": ({"trader-bookseller", "trader-books"}, ["bookseller", "books", "scribe"]),
    "fletcher": ({"trader-fletcher", "trader-hunter"}, ["fletcher", "arrows", "trapper", "hunter"]),
    "pawnbroker": ({"trader-pawnbroker", "trader-fence"}, ["pawnbroker"]),
    "hunter": ({"trader-hunter"}, ["hunter", "trapper", "hide house", "hides", "snares"]),
    "general": (None, ["trader", "shop", "market", "stall", "goods"]),   # None: any trader-* service
}
TRADE_ALIAS = {"general trader": "general", "spell seller": "spells", "bookseller or scribe": "bookseller",
               "fletcher or hunter": "fletcher", "sap": "alchemist", "lodge": "inn", "trader": "general"}


def trade_of(name: str) -> str:
    name = (name or "").strip().lower()
    return TRADE_ALIAS.get(name, name)


def _jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


@lru_cache(maxsize=1)
def pieces(art: Path = ART) -> dict[str, dict]:
    """key -> {made_for, owner, name}: every banner and sign that says what it was made for."""
    out: dict[str, dict] = {}
    fb = art / "faction-banners.json"
    if fb.exists():
        for p in json.loads(fb.read_text())["pieces"]:
            out[p["key"]] = {"made_for": p.get("made_for", ""), "owner": p.get("owner"), "name": p.get("name")}
    pal = art / "sign-palette.json"
    if pal.exists():
        for p in json.loads(pal.read_text())["pieces"]:
            out.setdefault(p["key"], {"made_for": p.get("made_for", ""), "owner": p.get("owner"),
                                      "name": p.get("shows")})
    tm = art / "trade-marks.json"
    if tm.exists():
        b = json.loads(tm.read_text()).get("build", {})
        rows = list(b.get("discs") or []) + ([b["board"]] if isinstance(b.get("board"), dict) else [])
        for r in rows:
            if r.get("key"):
                out.setdefault(r["key"], {"made_for": r.get("made_for", ""), "owner": r.get("owner"),
                                          "name": r.get("name")})
    return out


def _text(*parts) -> str:
    return " ".join(str(p or "") for p in parts).lower()


def _bare(name: str) -> str:
    return re.sub(r"^the\s+", "", (name or "").strip(), flags=re.I).lower()


def design_lines(place: str, pdir: Path, docs: Path = DESIGN_DOCS) -> list[str]:
    files = [pdir / "design.md", pdir / "streets.md"] + sorted(docs.glob(f"{place}-*.md"))
    return [ln for f in files if f.exists() for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip()]


class Records:
    """What a place's records say of each room and of the place."""

    def __init__(self, place: str, pdir: Path, db: Path = DB, docs: Path = DESIGN_DOCS):
        self.place, self.pdir = place, pdir
        self.names = {}
        for sj in (pdir / "spaces").glob("*/space.json"):
            d = json.loads(sj.read_text())
            self.names[sj.parent.name] = d.get("name") or ""
        self.lines = [ln.lower() for ln in design_lines(place, pdir, docs)]
        self.folk = _jsonl(pdir / "people.jsonl")
        rec = next((r for r in _jsonl(db / "place.jsonl") if r.get("id") == place), {})
        notes = [n.get("text") for n in _jsonl(db / "place_note.jsonl") if n.get("place_id") == place]
        factions = [r.get("faction_ref") for r in _jsonl(STORY_DB / "place_faction_presence.jsonl")
                    if str(r.get("place_id", "")).endswith(place)]
        self.place_text = _text(rec.get("name"), rec.get("held_by"), rec.get("summary"), *notes, *factions)
        infl = [r for r in _jsonl(db / "place_influence.jsonl") if r.get("place_id") == place]
        self.ruler_text = _text(rec.get("held_by"), *(r.get("faction") for r in infl if r.get("role") == "state"))
        self.whole = rec.get("place_kind_id") in WHOLE
        self.halls = {}     # space id -> the factions whose own hall or part it is, by the record
        for r in infl:
            if r.get("role") == "hall":
                sps = r.get("spaces") or []
                for sp in (sps.split() if isinstance(sps, str) else sps):
                    self.halls.setdefault(sp, []).append(r.get("faction") or "")
        ap = pdir / "approaches.json"
        self.ways = (json.loads(ap.read_text()).get("ways") or []) if ap.exists() else []

    def at_way_in(self, xy) -> str | None:
        """The way in a point stands at: by its threshold, or beside its road out to the world."""
        for w in self.ways:
            th = w.get("threshold")
            if th and math.dist(th[:2], xy) <= WAY_REACH:
                return w.get("name") or w.get("id")
            route = w.get("route") or []
            if any(_seg(xy, a, b) <= ROUTE_REACH for a, b in zip(route, route[1:])):
                return w.get("name") or w.get("id")
        return None

    def civic(self, text: str) -> bool:
        return bool(CIVIC.search(text))

    def services(self, space: str) -> set[str]:
        out = set()
        for p in self.folk:
            hours = [r.get("at") or {} for r in p.get("routine") or [] if r.get("kind") == "work"]
            if (p.get("work") or {}).get("space") == space or p.get("home") == space or any(
                    a.get("space") == space for a in hours):     # a trader with a second post works its hours there
                out |= {s.get("kind", "") for s in p.get("services") or []}
        return out

    def room_text(self, space: str) -> str:
        name = _bare(self.names.get(space, ""))
        hits = [ln for ln in self.lines if ((name and name in ln) or space.lower() in ln) and not SIGNS.search(ln)]
        return _text(space, self.names.get(space), *hits, *self.halls.get(space, []))

    def says(self, owner: dict, text: str, services: set[str]) -> bool:
        if owner.get("trade"):
            want, words = TRADES.get(trade_of(owner["trade"]), (set(), [trade_of(owner["trade"])]))
            if want is None and any(s.startswith("trader-") for s in services):
                return True
            if want and want & services:
                return True
            return any(w in text for w in words)
        words = [w.lower() for w in owner.get("words") or []] + ([owner["faction"].lower()] if owner.get("faction") else [])
        return any(w in text for w in words)


def _seg(p, a, b) -> float:
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    dx, dy = bx - ax, by - ay
    t = 0.0 if not (dx or dy) else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (ax + t * dx, ay + t * dy))


def _refs(pdir: Path) -> dict[str, list[dict]]:
    out = {}
    for f in sorted((pdir / "spaces").glob("*/refs.jsonl")):
        out[f.parent.name] = _jsonl(f)
    return out


def ties(place: str, pdir: Path | None = None, db: Path = DB, art: Path = ART, docs: Path = DESIGN_DOCS) -> list[dict]:
    """One row per hung owner piece: {id, key, space, made_for, tied (what it is tied to, or None), near}."""
    pdir = pdir or PLACES / place
    owned = {k: v for k, v in pieces(art).items() if v.get("owner")}
    refs = _refs(pdir)
    if not any(r.get("base") in owned for rs in refs.values() for r in rs):
        return []
    rec = Records(place, pdir, db, docs)
    ext = refs.get("exterior", [])
    doors = [(r["door"]["to_space"], r["pos"]) for r in ext
             if (r.get("door") or {}).get("to_space") not in (None, "", "exterior")]
    stalls = []
    by_id = {r["id"]: r for r in ext}
    for p in rec.folk:
        w = p.get("work") or {}
        if w.get("space") != "exterior":
            continue
        at = w.get("pos") or (by_id.get(w.get("ref")) or {}).get("pos")
        if at:
            stalls.append((p.get("name"), at, {s.get("kind", "") for s in p.get("services") or []}))
    out = []
    for space, rs in refs.items():
        for r in rs:
            pc = owned.get(r.get("base"))
            if not pc:
                continue
            owner, row = pc["owner"], {"id": r["id"], "key": r["base"], "space": space, "made_for": pc["made_for"],
                                       "tied": None, "near": []}
            cands = []      # (what, text, services)
            if space != "exterior":
                cands.append((f"room {space}", rec.room_text(space), rec.services(space)))
            elif r.get("marks") == "place":
                cands.append(("the place", rec.place_text, set()))
            else:
                xy = r["pos"][:2]
                # a sign the city kit left a place for hangs where its street sees it, a court's width from the counter
                reach = 2 * REACH if (r.get("kit") or {}).get("sign") else REACH
                near = {s for s, at in doors if math.dist(at[:2], xy) <= reach}
                if r.get("marks"):
                    near &= {r["marks"]}
                for s in sorted(near):
                    cands.append((f"room {s}", rec.room_text(s), rec.services(s)))
                for name, at, sv in stalls:
                    if math.dist(at[:2], xy) <= reach:
                        cands.append((f"{name}'s stall", _text(name), sv))
            row["near"] = [c[0] for c in cands]
            for what, text, sv in cands:
                if rec.says(owner, text, sv):
                    row["tied"] = what
                    break
            if not row["tied"] and owner.get("faction") and rec.says(owner, rec.ruler_text, set()):
                # the faction that runs the place: its ways in, its seat and its civic buildings
                way = rec.at_way_in(r["pos"][:2]) if space == "exterior" else None
                if rec.whole:
                    row["tied"] = "the place, wholly its holder's"
                elif way:
                    row["tied"] = f"the way in {way}, the place being its"
                else:
                    civic = [w for w, text, _ in cands if w.startswith("room ") and rec.civic(text)]
                    if civic:
                        row["tied"] = f"civic {civic[0]}, the place being its"
            out.append(row)
    return out


def faults(place: str, places: Path = PLACES, **kw) -> list[str]:
    pdir = places / place
    if place in EXEMPT or not (pdir / "spaces").exists():
        return []
    bad = unnamed(place, places) if not kw else []
    for t in ties(place, pdir, **kw):
        if not t["tied"]:
            near = ", ".join(t["near"]) or "no door within 10 m"
            bad.append(f"owners: {t['id']} ({t['key']}, made for {t['made_for']}) hangs where no record names its "
                       f"owner (near: {near}); hang it on what its owner runs, or take it down "
                       f"(place-interiors, Banners and signs)")
    return bad


HEADER = ROOT / "skse" / "ArgoniaSignNames" / "core" / "signnames.h"


@lru_cache(maxsize=1)
def quieted_prefixes() -> tuple[str, ...]:
    """The models ArgoniaSignNames shows by name alone (no 'Activate'): its folder and model list."""
    if not HEADER.exists():
        return ()
    body = HEADER.read_text().split("kSignFolders{", 1)[1].split("}", 1)[0]
    return tuple(re.findall(r'"([^"]+)"', body))


def unnamed(place: str, places: Path = PLACES) -> list[str]:
    """Every hung banner or sign of the palette the crosshair would not name: no `shown_name`, or a model the naming
    plugin does not quiet (so the game would add 'Activate')."""
    from tools.places import own_bases as ob
    from tools.places.search.signs import palette
    pal, bad, seen = palette(), [], {}
    for space, rs in _refs(places / place).items():
        for r in rs:
            k = r.get("base")
            p = pal.get(k)
            if not p or p.get("dressing"):
                continue
            if k not in seen:
                why = None
                try:
                    name = ob.shown_name(k)
                except KeyError:
                    name = None
                if not name:
                    why = "has no shown name in its palette row"
                elif k in ob.NAMED:
                    got = ob.named_model(k)
                    m = (got[0] if got else "").replace("\\", "/").lower().removeprefix("meshes/")
                    if not got or not any(m.startswith(q) for q in quieted_prefixes()):
                        why = f"model {m or '?'} is not in ArgoniaSignNames' list, so the game adds 'Activate'"
                seen[k] = why
            if seen[k]:
                bad.append(f"owners: {r['id']} ({k}) {seen[k]}: the crosshair must show its name alone "
                           f"(place-interiors, What the crosshair shows)")
    return bad


OWED = "owners_owed.jsonl"   # this check's owed list in each drafted place (tools/places/check.py OWED_LISTS)


def _ref_of(fault: str) -> str:
    return fault.split()[1] if fault.startswith("owners: ") else ""


def owed_rows(pdir: Path) -> list[dict]:
    return _jsonl(pdir / OWED)


def apply_owed(found: list[str], rows: list[dict]) -> tuple[list[str], list[str]]:
    """(failures, owed): a finding whose ref an owed row names is owed, not failing; an owed row whose ref no longer
    fails is stale and fails, so the list is cured row by row and never rots."""
    ids = {r.get("id") for r in rows}
    fails = [f for f in found if _ref_of(f) not in ids]
    owed = [f for f in found if _ref_of(f) in ids]
    hit = {_ref_of(f) for f in owed}
    fails += [f"owners: owed row {r.get('id')} in {OWED} no longer fails: delete the row" for r in rows if r.get("id") not in hit]
    return fails, owed


def drafted() -> list[str]:
    from tools.places import variant   # the one lister of the game's places
    return [p for p in variant.game_places(PLACES) if (PLACES / p / "spaces").is_dir()]


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    show = "--list" in argv
    names = drafted() if "--all" in argv else [a for a in argv if not a.startswith("--")]
    red = 0
    for p in names:
        if show:
            for t in ties(p):
                print(f"{p}\t{t['id']}\t{t['made_for']}\t{t['tied'] or 'UNTIED'}\t{'; '.join(t['near'])}")
            continue
        bad = faults(p)
        red += len(bad)
        print(f"{p}: {'ok' if not bad else f'{len(bad)} untied'}")
        for b in bad:
            print("  " + b)
    return 1 if red else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
