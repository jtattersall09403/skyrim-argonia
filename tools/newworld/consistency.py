"""Whether every data record of the new world agrees with every other (decision 0040; owner ruling #80, 2026-11-19).

    ~/.argonia/venv/bin/python -m tools.newworld.consistency [--place ID] [--json] [--family F] [--summary]

Reads the real data in place: the place database (newworld/story/data/db), the quest records
(newworld/story/quests/**), the story-line pages (story/design/quests/lines), the drafts (newworld/places/<id>), the
Atlas raster and classified water (out/newworld), the built place checks (out/places/shards/<id>/check.json) and
the generated pages (story digest, story explorer, Atlas). Reports every inconsistency with file:line evidence,
grouped by cause. Edits nothing.

Check families, each a function of one context dict so the tests feed it a small broken fixture:
  internal   a place record against itself. Its number of people and its footprint radius are
             early estimates that bind nobody (owner, 2026-12-23): no rule holds either to a range. A friendly
             lived place gives no fight inside it but in what its design has under it; a hostile or abandoned place no service; a second loot store
             stands only as the reward of a fight the record gives; a trade needs people; an ore vein a mine;
             held_by, the people note's number and the words agree with the population and disposition.
  ground     a record's water words, siting and on_water against the raster (the source note, which is about the
             build source, is not read); every Hist pool is a pool of sap: worded as water is a fault, and so is a
             record that names a Hist pool and never says sap
  source     the source note against the allocated source (place_source rank 0); main-quest sources judged;
             a shared source's notes say how each adaptation differs
  atlas      tier and region against the record (the region is derived from its cell at build: the rule
             guards that derivation's freshness); a town or city (by its tier or kind) is on a road or on a travel
             route. A record's region, culture and symbol are foreign keys the database build enforces, and the map
             page is generated from the records (its freshness is the generated family's), so neither is checked here
  story      every place, person, faction named by the quests and the line pages exists; what a quest says of a
             place is in its record or draft; each placement's place exists, and a drafted place has its spot
             (quests.jsonl), or, for a person, a person of its people source cast as that ref; an undrafted
             place's spots are made when it is drafted.
             The main quest is the fixed side: the record is reported as wrong, never the quest.
  draft      a drafted place: draft.plan has a delivered row per gives row and look line and a verdict per structure;
             its people against the ceiling of its kind; the built check (nordic, seat, primitives) green and newer than the draft
  generated  the story digest, the story explorer and the Atlas current with their sources
  names      no live file uses a retired faction, order, house, company or office name outside its allowed sense
             (story/design/retired-names.json: the names, their allowed senses, the exempt history and the owed paths)

draft.plan's shape and faults are tools/places/draft/plan.py's.

A run exits 1 on any finding that is of a place being delivered (docs/place-progress/places.json) or of no one place; one of
any other place is owed, printed with the rest. `make consistency` is a gate stage. tools/newworld/record_check.py runs this
checker's internal and ground families for named places, for place-research.
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from tools.newworld import place_designs, place_record
from tools.places import variant
from tools.places.handover import built_check_current, code_only_stale, current_check, main_owes, out_root  # noqa: F401  the draft rule's home

REPO = Path(__file__).resolve().parents[2]
DBREL = Path("newworld/story/data/db")


def _m_per_px() -> float:
    from tools.newworld import frame
    return frame.UNITS_PER_PX / frame.UNITS_PER_METRE


M_PER_PX = _m_per_px()  # metres per Atlas raster pixel


@dataclass
class Finding:
    family: str
    cause: str
    place: str | None
    what: str
    evidence: str


class Report:
    def __init__(self):
        self.items: list[Finding] = []
        self.owed: list[Finding] = []   # known work still owed, listed and never failing (a draft awaiting its redraft)

    def add(self, family, cause, place, what, evidence):
        self.items.append(Finding(family, cause, place, what, evidence))

    def owe(self, family, cause, place, what, evidence):
        self.owed.append(Finding(family, cause, place, what, evidence))


# ---------------------------------------------------------------- loading
def load_table(root: Path, name: str) -> list[tuple[dict, str]]:
    p = root / DBREL / f"{name}.jsonl"
    rel = DBREL / f"{name}.jsonl"
    rows = []
    if p.exists():
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip():
                rows.append((json.loads(line), f"{rel}:{i}"))
    return rows


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.;!?])\s+", text or "") if s.strip()]


def load(root: Path = REPO, out: Path | None = None) -> dict:
    out = out or out_root(root)
    T = {n: load_table(root, n) for n in (
        "place", "place_note", "place_give", "place_danger", "place_source", "source_place", "settlement_tier",
        "symbol", "region", "culture", "road_node", "place_alias", "person", "travel_route", "place_quest_need")}
    ctx: dict = {"root": root, "out": out}
    ctx["places"] = {r["id"]: r for r, _ in T["place"]}
    ctx["place_ev"] = {r["id"]: ev for r, ev in T["place"]}
    notes: dict = collections.defaultdict(dict)
    for r, ev in T["place_note"]:
        notes[r["place_id"]][r["aspect_id"]] = (r["text"], ev)
    ctx["notes"] = notes
    gives: dict = collections.defaultdict(list)
    for r, ev in T["place_give"]:
        gives[r["place_id"]].append(dict(r, _ev=ev))
    ctx["gives"] = gives
    needs: dict = collections.defaultdict(list)
    for r, _ in T["place_quest_need"]:
        needs[r["place_id"]].append(r["needs"])
    ctx["quest_needs"] = needs
    ctx["danger"] = {r["place_id"]: dict(r, _ev=ev) for r, ev in T["place_danger"]}
    ps: dict = collections.defaultdict(list)
    for r, ev in T["place_source"]:
        ps[r["place_id"]].append(dict(r, _ev=ev))
    ctx["place_source"] = ps
    records, kit_names = place_record.records(), place_designs.kit_names()
    ctx["under"] = {i for i, r in records.items() if r.get("under", "none") != "none"}
    ctx["signed_off"] = place_record.kept(root)
    ctx["kit_built"] = {i for i, r in records.items() if r.get("made") and not place_designs.takes_source(r["made"])}
    ctx["source_note"] = {i: n for i, r in records.items() if (n := place_designs.source_note(r.get("made") or {}, kit_names))}
    ctx["source_place"] = {r["id"]: r for r, _ in T["source_place"]}
    ctx["tiers"] = {r["id"]: r for r, _ in T["settlement_tier"]}
    ctx["symbols"] = {r["id"]: r for r, _ in T["symbol"]}
    ctx["regions"] = {r["id"]: r for r, _ in T["region"]}
    ctx["cultures"] = {r["id"]: r for r, _ in T["culture"]}
    ctx["on_road"] = {r["place_id"] for r, _ in T["road_node"] if r.get("place_id")}
    ctx["on_route"] = {r[k] for r, _ in T["travel_route"] for k in ("from_place_id", "to_place_id")}
    al: dict = collections.defaultdict(list)
    for r, _ in T["place_alias"]:
        al[r["place_id"]].append(r["alias"])
    ctx["aliases"] = al
    ctx["person_names"] = {r["name"].lower() for r, _ in T["person"] if r.get("name")}
    fj = root / "story/data/db/faction.jsonl"
    ctx["factions"] = {json.loads(x)["id"] for x in fj.read_text().splitlines() if x.strip()} if fj.exists() else set()
    ctx["quests"] = load_quests(root)
    ctx["lines"] = {str(p.relative_to(root)): p.read_text(encoding="utf-8")
                    for p in sorted((root / "story/design/quests/lines").glob("*.md"))}
    ctx["drafts"] = load_drafts(root, out)
    ctx["main"] = main_places(ctx)
    ctx["ground"] = load_ground(out, ctx["places"])
    ctx["generated"] = generated_state(root)
    ctx["names_table"], ctx["name_files"] = load_names(root)
    return ctx


def load_quests(root: Path) -> list[dict]:
    import yaml
    qs = []
    for p in sorted(glob.glob(str(root / "newworld/story/quests/**/*.yaml"), recursive=True)):
        text = Path(p).read_text(encoding="utf-8")
        qs.append({"path": str(Path(p).relative_to(root)), "text": text, "data": yaml.safe_load(text) or {}})
    return qs


def built_words(promises: Path) -> str:
    rows = [json.loads(x) for x in promises.read_text().splitlines() if x.strip()] if promises.exists() else []
    return " ".join(r.get("what") or "" for r in rows if r.get("verdict") == "built")


def load_drafts(root: Path, out: Path) -> dict:
    def cast_spots(root, pid) -> set[str]:
        """A person a quest places who is one of the place's own people (`cast` in its people source) stands where
        that person's day puts them (tools.places.quest_draft never drafts a spot for one)."""
        src = root / "newworld/sources/people" / f"{pid}.json"
        if not src.exists():
            return set()
        return {f"cast/{p['cast']}" for p in json.loads(src.read_text()).get("people") or [] if p.get("cast")}

    d = {}
    for pid in variant.game_places(root / "newworld/places"):   # a variant draft is never checked or counted
        pj = root / "newworld/places" / pid / "place.json"
        people = pj.parent / "people.jsonl"
        spaces = pj.parent / "spaces"
        chk, chk_ok, chk_why = current_check(root, out, pid)   # the check that stands for this tree's files
        d[pid] = {"place": json.loads(pj.read_text()), "rel": str(pj.relative_to(root)),
                  "people": sum(1 for x in people.read_text().splitlines() if x.strip()) if people.exists() else 0,
                  # each room by its id and by the name its door shows (space.json `name`, given by the names stage)
                  "spaces": sorted({p.stem for p in spaces.glob("*")} | {
                      json.loads((p / "space.json").read_text()).get("name") or p.stem
                      for p in spaces.glob("*") if (p / "space.json").exists()}) if spaces.exists() else [],
                  "spots": ({json.loads(x)["id"] for x in (pj.parent / "quests.jsonl").read_text().splitlines()
                             if x.strip()} if (pj.parent / "quests.jsonl").exists() else set())
                           | cast_spots(root, pid),
                  # what the place itself holds, by id: a quest placement whose formKey is one of these needs no spot
                  "ids": {k.split(":")[-1] for k in json.loads((pj.parent / "formids.json").read_text())}
                  if (pj.parent / "formids.json").exists() else set(),
                  # what the promise list says is built there, in its own words
                  "built": built_words(pj.parent / "promises.jsonl"),
                  "check": chk, "check_newer": chk_ok, "check_why": chk_why,
                  "check_owed": not chk_ok and (code_only_stale(chk, root, out, pid) or main_owes(root, out, pid))}
    return d


def main_places(ctx) -> set[str]:
    txt = "".join(q["text"] for q in ctx["quests"] if "/main/" in q["path"])
    txt += ctx["lines"].get("story/design/quests/lines/main-plot.md", "")
    low = txt.lower()
    found = set()
    for pid, p in ctx["places"].items():
        for n in [pid, p["name"].lower()]:
            if re.search(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", low):
                found.add(pid)
    return found


def load_ground(out: Path, places: dict) -> dict:
    """Distance (m) from each place to each water group, and the raster's water at its pixel."""
    try:
        import numpy as np
        from PIL import Image
        from scipy import ndimage as ndi
    except ImportError:
        return {}
    wp, lp, jp = out / "newworld/raster/water.png", out / "newworld/water_classified.png", out / "newworld/water_classified.json"
    if not (wp.exists() and lp.exists() and jp.exists()):
        return {}
    water = np.array(Image.open(wp)).astype(bool)
    lab = np.array(Image.open(lp)).astype(np.int32)
    kinds = {w["raster_index"]: w["water_kind_id"] for w in json.loads(jp.read_text())}
    groups = {"sea": {"ocean", "bay", "shallow-coast", "estuary"}, "river": {"river", "stream", "estuary"},
              "lake": {"lake", "pond"}, "swamp": {"blackwater-swamp", "green-marsh"}}
    edt = {g: ndi.distance_transform_edt(~np.isin(lab, [i for i, k in kinds.items() if k in ks])) * M_PER_PX
           for g, ks in groups.items()}
    edt["any"] = ndi.distance_transform_edt(~(water | (lab > 0))) * M_PER_PX
    g = {}
    for pid, p in places.items():
        x, y = int(p["px"]), int(p["py"])
        if 0 <= y < water.shape[0] and 0 <= x < water.shape[1]:
            g[pid] = {"d": {k: float(a[y, x]) for k, a in edt.items()}, "water": bool(water[y, x]),
                      "ev": f"out/newworld/raster/water.png px {x},{y}"}
    return g


def generated_state(root: Path) -> dict:
    st = {"digest": digest_stale(root)}
    if os.environ.get("PAGES_DEFERRED") == "1":
        return st   # a landing's gate: the published pages are the lead's, after it (tooling/pages.py)
    try:
        from tools.newworld import atlas_state, story_explorer
        st["atlas"] = atlas_state.check(root)
        st["explorer"] = story_explorer.check(root)
    except Exception as e:  # noqa: BLE001 - reported, not hidden
        st["error"] = f"{type(e).__name__}: {e}"
    return st


def digest_stale(root: Path) -> list[str]:
    """The story digest's files that differ from a fresh generation (story/design/world)."""
    try:
        from tools.newworld import story_digest as sd
    except Exception as e:  # noqa: BLE001
        return [f"story digest could not be imported: {e}"]
    with tempfile.TemporaryDirectory() as td:
        try:
            sd.generate(Path(td), today="0000-00-00") if "today" in sd.generate.__code__.co_varnames else sd.generate(Path(td))
        except Exception as e:  # noqa: BLE001
            return [f"story digest failed to generate: {type(e).__name__}: {e}"]
        stale = []
        for f in sorted(Path(td).rglob("*.md")):
            rel = f.relative_to(td)
            cur = sd.OUT / rel
            new = re.sub(r"\d{4}-\d{2}-\d{2}", "D", f.read_text(encoding="utf-8"))
            old = re.sub(r"\d{4}-\d{2}-\d{2}", "D", cur.read_text(encoding="utf-8")) if cur.exists() else None
            if new != old:
                stale.append(str(cur.relative_to(root)) if cur.is_relative_to(root) else str(cur))
        return stale


# ---------------------------------------------------------------- helpers
def tier_of(ctx, p):
    s = ctx["symbols"].get(p.get("symbol_id"), {})
    t = ctx["tiers"].get(s.get("settlement_tier_id"))
    return (t, s.get("id", "").endswith("seat")) if t else (None, False)


def texts(ctx, pid) -> dict[str, tuple[str, str]]:
    t = {a: v for a, v in ctx["notes"].get(pid, {}).items()}
    t["summary"] = (ctx["places"][pid].get("summary") or "", ctx["place_ev"].get(pid, "place"))
    g = ctx["gives"].get(pid, [])
    t["gives"] = (" . ".join(x.get("detail") or "" for x in g), g[0]["_ev"] if g else "place_give")
    return t


DEAD = ("ruined", "abandoned", "sunken", "wrecked", "derelict")
SERVICES = {"trader-general", "trader-innkeeper", "trader-hunter", "trader-blacksmith", "trader-apothecary",
            "trader-spells", "trader-jeweller", "trader-clothier", "trader-bookseller", "trader-fletcher", "inn-room",
            "free-bed", "trainer", "shrine-blessing", "fence"}
TREASURE = {"treasure", "boss-chest", "gold-hoard"}
DEALS = re.compile(r"\bguests?\b|\bwhoever has beaten\b")     # whom the people of a hostile place will still deal with, in the give's words
LIVED_IN = ("city", "town", "village", "hamlet", "estate")
# the true settlements' tiers, smallest first: a place of a tier never has fewer people than one of the tier below
SETTLEMENT_TIERS = ["village", "town", "small-city", "large-city", "metropolis", "megalopolis"]
TOWN_TIERS = set(SETTLEMENT_TIERS[1:])
FIGHTS = ("combat-foes", "combat-boss", "combat-creature")


# ---------------------------------------------------------------- 1 internal
def check_internal(ctx, R: Report, only=None):
    P = ctx["places"]
    for pid, p in P.items():
        if only and pid != only:
            continue
        ev = ctx["place_ev"].get(pid, "place")
        pop = p.get("population") or 0
        dg = ctx["danger"].get(pid, {})
        disp = dg.get("disposition_id")
        G = ctx["gives"].get(pid, [])
        kinds = collections.Counter(g["give_kind_id"] for g in G)
        T = texts(ctx, pid)
        if pop > 0 and p.get("status") in DEAD:
            R.add("internal", "a dead place with people", pid, f"status {p['status']} but population {pop}", ev)
        if pop == 0 and p.get("status") == "inhabited":
            R.add("internal", "an inhabited place with nobody", pid, "status inhabited, population 0", ev)
        if disp == "friendly" and p.get("place_kind_id") in LIVED_IN:
            bad = [g for g in G if g["give_kind_id"] in ("combat-boss", "combat-foes")
                   and g.get("setting") != "nearby"                                            # out on the ground beyond it
                   and not (g.get("setting") == "interior" and pid in ctx.get("under", ()))]   # its dungeon below
            for g in bad:
                R.add("internal", "a friendly place gives a fight inside it", pid,
                      f"friendly {p['place_kind_id']} gives {g['give_kind_id']}: {(g.get('detail') or '')[:80]}", g["_ev"])
        if disp in ("abandoned", "hostile"):
            for g in G:
                dealt = disp == "hostile" and pop and (g["give_kind_id"] == "fence" or DEALS.search(g.get("detail") or ""))
                if g["give_kind_id"] in SERVICES and not dealt:
                    R.add("internal", "a hostile or abandoned place offers a service", pid,
                          f"{disp} place gives {g['give_kind_id']}", g["_ev"])
        if disp == "abandoned" and pop > 0:
            R.add("internal", "a dead place with people", pid, f"disposition abandoned, population {pop}", dg.get("_ev", ev))
        if pop == 0:
            for g in G:
                if g["give_kind_id"].startswith("trader") or g["give_kind_id"] == "inn-room":
                    R.add("internal", "trade with no people to keep it", pid,
                          f"population {pop} but gives {g['give_kind_id']}", g["_ev"])
        tr = [g for g in G if g["give_kind_id"] in TREASURE]
        rewards = {g.get("reward_kind_id") for g in G if g["give_kind_id"] in FIGHTS}
        loose = [g for g in tr if g["give_kind_id"] not in rewards]
        if len(tr) >= 2 and loose:
            R.add("internal", "more than one treasure", pid,
                  f"{len(tr)} loot stores; {', '.join(g['give_kind_id'] for g in loose)} the reward of no fight",
                  loose[0]["_ev"])
        if pop > 0 and (p.get("held_by") or "").lower().startswith("nobody"):
            R.add("internal", "held_by says nobody where people live", pid, f"population {pop}, held_by '{p['held_by']}'", ev)
        look = T.get("look", ("", ""))
        if p.get("status") == "inhabited" and pop > 0 and disp == "friendly" and re.search(
                r"\b(abandoned|deserted|uninhabited|nobody lives|no one lives)\b", T["summary"][0] + " " + look[0], re.I):
            R.add("internal", "the words say empty where people live", pid, "summary or look says abandoned/empty", look[1] or ev)
        if pop <= 3 and pid in ctx["drafts"]:      # a cast people: an undrafted record's number is an estimate
            for a in ("look", "present"):
                s, e = T.get(a, ("", ""))
                if re.search(r"\b(busy|bustling|crowded|thronged|packed|teeming)\b", s, re.I):
                    R.add("internal", "the words say busy where few live", pid, f"population {pop}; {a} says busy", e)
        if kinds.get("ore-vein") and p.get("place_kind_id") not in ("mine", "cave", "quarry") and not re.search(
                r"\b(ore|mine|vein|quarry|pit|seam)\b", " ".join(v for v, _ in T.values()), re.I):
            R.add("internal", "a give the record's words never name", pid, "ore-vein with no ore or mine in the record",
                  next(g["_ev"] for g in G if g["give_kind_id"] == "ore-vein"))
        s, e = T.get("people", ("", ""))
        mm = re.search(r"\b(\d+) (?:people|residents|souls)\b", s)
        if mm and pop and abs(int(mm.group(1)) - pop) > max(3, pop // 4):
            R.add("internal", "the people note's number differs from the population", pid,
                  f"people note says '{mm.group(0)}', population {pop}", e)
        if disp == "hostile" and re.search(r"\b(welcom\w*|friendly|hospitable)\b", T.get("present", ("", ""))[0], re.I):
            R.add("internal", "the words say welcoming where the place is hostile", pid, "present says welcoming",
                  T["present"][1])


# ---------------------------------------------------------------- 2 ground
WATER_RULES = [
    ("river", r"\b(rivers?|creeks?|streams?|weirs?|rapids|ford|mill-?race|riverbank)\b", ["river"], 700),
    ("harbour", r"\b(harbou?rs?|quays?|wharf|wharves|slipway)\b", ["sea", "river", "lake"], 500),
    ("docks", r"\b(docks?|jett(?:y|ies)|piers?|landing stage|boat-?lanes?|boat sheds?|boathouses?)\b", ["any"], 300),
    ("boats", r"\b(boats?|canoes?|punts?|rafts?|barges?|ferr(?:y|ies))\b", ["any"], 500),
    ("fishing", r"\b(fishing|fish traps?|fisher(?:men|folk)?)\b", ["any"], 500),
    ("over water", r"\b(over (?:the |shallow |open )?water|above the water|on the water)\b", ["any"], 150),
    ("lake", r"\b(lakes?|lagoons?|meres?)\b", ["lake", "swamp"], 900),
    ("pool", r"\b(ponds?|pools?|tarns?)\b", ["any"], 250),
    ("sea", r"\b(sea|ocean|tides?|tidal|surf|beach|shoreline|coastal|coast)\b", ["sea"], 2500),
    ("flooded", r"\b(flooded|half-sunken|waterlogged|submerged|drowned)\b", ["any"], 200),
]
NEG = re.compile(r"\b(no|not|without|never|dry|nor|far from|away from|lacks?|none)\b", re.I)
HIST_WATER = re.compile(r"(pond|bathe|wade|spring water|clear water|cool water|pool of water|"
                        r"waters? of the (?:hist )?pool|fed by|water[- ]fed)", re.I)


def check_ground(ctx, R: Report, only=None):
    G = ctx["ground"]
    for pid, p in ctx["places"].items():
        if only and pid != only:
            continue
        T = texts(ctx, pid)
        # Hist pools are sap (no raster needed): worded as water anywhere, or named where the record never says sap
        says_sap = any(re.search(r"\bsap\b", v, re.I) for v, _ in T.values())
        hard, soft = [], []
        for a, (v, e) in T.items():
            for s in sentences(v):
                if re.search(r"\bHist\b", s) and re.search(r"\b(pool|pond|pools|basin|spring)\b", s, re.I) \
                        and not re.search(r"\bsap\b", s, re.I):
                    (hard if HIST_WATER.search(s) else soft).append((a, s, e))
        if hard:
            a, s, e = hard[0]
            R.add("ground", "a Hist pool worded as water, not sap", pid, f"[{a}] {s[:140]}", e)
        elif soft and not says_sap:
            a, s, e = soft[0]
            R.add("ground", "a Hist pool the record never calls sap", pid, f"[{a}] {s[:140]}", e)
        g = G.get(pid)
        if not g:
            continue
        d = g["d"]
        for name, rx, grps, lim in WATER_RULES:
            near = min(d[x] for x in grps)
            if near <= lim:
                continue
            for a in ("look", "under", "present", "summary", "gives", "dangers", "economy"):
                v, e = T.get(a, ("", ""))
                hit = None
                for s in sentences(v):
                    if NEG.search(s) or (name == "pool" and re.search(r"\bHist\b|sap|egg|hatch", s, re.I)):
                        continue
                    if name == "river" and re.search(r"river[- ]road|\b[A-Z][a-z]+ (River|Creek)\b", s):
                        continue
                    if name == "sea" and re.search(r"sea of|Sea-?Folk|coast road", s, re.I):
                        continue
                    m = re.search(rx, s, re.I)
                    if m:
                        hit = (m.group(0), s)
                        break
                if hit:
                    R.add("ground", "a water word with no such water on the ground", pid,
                          f"[{a}] says '{hit[0]}' but the nearest {'/'.join(grps)} water is {near:.0f} m away (limit {lim} m)",
                          f"{e}; {g['ev']}")
                    break
        need = {"riverbank": ("river", 700), "coast": ("sea", 900), "lakeshore": ("lake", 700), "island": ("any", 400)}
        s = p.get("siting")
        if s in need:
            grp, lim = need[s]
            n = min(d["lake"], d["swamp"]) if s == "lakeshore" else d[grp]
            if n > lim:
                R.add("ground", "siting without its water", pid, f"siting {s} but the nearest {grp} water is {n:.0f} m away",
                      f"{ctx['place_ev'][pid]}; {g['ev']}")
        if s == "swamp" and d["any"] > 1500:
            R.add("ground", "siting without its water", pid, f"siting swamp, no water within {d['any']:.0f} m",
                  f"{ctx['place_ev'][pid]}; {g['ev']}")
        if bool(p.get("on_water")) != g["water"]:
            R.add("ground", "on_water disagrees with the raster", pid,
                  f"on_water={p.get('on_water')}, raster says {g['water']}", f"{ctx['place_ev'][pid]}; {g['ev']}")


# ---------------------------------------------------------------- 3 source
def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
         "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
         "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60}


def number(tok: str) -> int | None:
    if tok.isdigit():
        return int(tok)
    parts = tok.lower().split("-")
    if all(x in WORDS for x in parts):
        return sum(WORDS[x] for x in parts)
    return None


def check_source(ctx, R: Report, only=None):
    SP = ctx["source_place"]
    shared: dict = collections.defaultdict(list)
    for pid, rows in ctx["place_source"].items():
        r0 = [r for r in rows if r["rank"] == 0]
        if r0:
            shared[r0[0]["source_place_id"]].append(pid)
    for pid, p in ctx["places"].items():
        if only and pid != only:
            continue
        rows = [r for r in ctx["place_source"].get(pid, []) if r["rank"] == 0]
        note, nev = ctx.get("source_note", {}).get(pid, ""), f"{place_record.RECORDS} {pid}/made"
        if pid in ctx.get("kit_built", ()):
            if rows:
                R.add("source", "a kit-built place with an allocated source", pid, rows[0]["source_place_id"], rows[0]["_ev"])
            continue
        if not rows:
            R.add("source", "no allocated source", pid, "no place_source rank 0", ctx["place_ev"][pid])
            continue
        r0 = rows[0]
        s0 = SP.get(r0["source_place_id"])
        if not s0:
            R.add("source", "the allocated source is not in source_place", pid, r0["source_place_id"], r0["_ev"])
            continue
        if not note:
            R.add("source", "no source note", pid, f"allocated {s0['title']}", r0["_ev"])
            continue
        m = re.search(r"Its main source, (.*?) \(", note)
        nm = norm(s0.get("name") or s0["title"])
        if m and nm not in norm(note) and " ".join(nm.split()[:2]) not in norm(note):
            R.add("source", "the source note names another source than the allocated one", pid,
                  f"note names '{m.group(1)}', allocated '{s0['title']}'", f"{nev}; {r0['_ev']}")
        if "fixed" not in (r0.get("why") or ""):
            for key in ("buildings", "interiors", "people"):
                sk = "residents" if key == "people" else key
                first = next((x for x in sentences(note) if "Its main source" in x), "")
                mm = re.search(r"\b([a-z-]+|\d+) " + key + r"\b", first)
                n = number(mm.group(1)) if mm else None
                if n is not None and s0.get(sk) is not None and n != s0[sk] and m:
                    R.add("source", "the source note's counts differ from the source", pid,
                          f"note says {mm.group(0)}, {s0['title']} has {s0[sk]} {key}", f"{nev}; {r0['_ev']}")
        if pid in ctx["main"] and not re.search(r"judged|fixed|closest match|from the (asset )?pool", (r0.get("why") or "") + " " + note, re.I):
            R.add("source", "a main-quest place whose source is not judged", pid,
                  f"allocated {s0['title']} by score {r0.get('score')}; no judgement recorded", f"{r0['_ev']}; {nev}")
        others = [q for q in shared[r0["source_place_id"]] if q != pid]
        if others:
            missing = [q for q in others if norm(ctx["places"][q]["name"]) not in norm(note)]
            if missing and not re.search(r"\b(unlike|differs?|whereas|instead of)\b", note, re.I):
                R.add("source", "a shared source whose note does not say how this adaptation differs", pid,
                      f"{s0['title']} also serves {', '.join(ctx['places'][q]['name'] for q in missing[:4])}", nev)


# ---------------------------------------------------------------- 4 atlas
def check_atlas(ctx, R: Report, only=None):
    P = ctx["places"]
    names: dict = collections.defaultdict(list)
    for pid, p in P.items():
        names[norm(p["name"])].append(pid)
    for pid, p in P.items():
        if only and pid != only:
            continue
        ev = ctx["place_ev"][pid]
        if len(names[norm(p["name"])]) > 1:
            R.add("atlas", "two places share a name", pid, f"'{p['name']}' also {names[norm(p['name'])]}", ev)
        cr = ctx.get("cell_region", {}).get(f"{p.get('cell_x')},{p.get('cell_y')}")
        if cr and cr != p.get("region_id"):
            R.add("atlas", "the record's region differs from its cell's", pid,
                  f"record {p.get('region_id')}, cell {p.get('cell_x')},{p.get('cell_y')} in {cr}", f"{ev}; out/newworld/cell_region.json")
        t, _ = tier_of(ctx, p)
        kmap = {"city": {"large-city", "metropolis", "small-city"}, "town": {"town", "small-city"},
                "village": {"village", "town", "outpost"}}
        if t and p.get("place_kind_id") in kmap and t["id"] not in kmap[p["place_kind_id"]]:
            R.add("atlas", "the symbol's tier differs from the kind", pid, f"kind {p['place_kind_id']} drawn as {t['id']}", ev)
        if pid not in ctx["on_road"] and pid not in ctx.get("on_route", set()) and (
                (t and t["id"] in TOWN_TIERS) or p.get("place_kind_id") in ("city", "town")):
            R.add("atlas", "a town or city on no road or travel route", pid,
                  f"{p.get('place_kind_id')} drawn as {t['id'] if t else p.get('symbol_id')}, pop {p.get('population')}",
                  ev)


# ---------------------------------------------------------------- 5 story
FEATURES = ["quay", "jetty", "landing", "market", "pool", "dock", "inn", "tavern", "temple", "shrine", "gatehouse",
            "tower", "bridge", "weir", "lodge", "trapdoor", "cage", "forge", "warehouse", "prison", "barracks",
            "boathouse"]
PLACE_ID = re.compile(r"(?<![\w-])(?:[a-z]+-)*(?:outpost|tribal-camp|abandoned-village|imperial-ruin|kothringi-ruin|ruin|cave|camp|"
                      r"shrine|fort|village|wreck)(?:-[a-z0-9]+)*-m?\d+-m?\d+\b")


def walk(o, path=()):
    if isinstance(o, dict):
        yield path, o
        for k, v in o.items():
            yield from walk(v, path + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + (i,))


def line_of(text: str, needle: str) -> int:
    i = text.find(needle)
    return text.count("\n", 0, i) + 1 if i >= 0 else 1


def room_names(d) -> list[str]:
    rn = (d["place"].get("draft") or {}).get("room_names") or {}
    vals = rn.values() if isinstance(rn, dict) else rn
    return [v.get("name", "") if isinstance(v, dict) else str(v) for v in vals] + list(d["spaces"])


def place_words(ctx, pid) -> str:
    w = " ".join(v for v, _ in texts(ctx, pid).values())
    w += " " + " ".join(g["give_kind_id"].replace("-", " ") for g in ctx["gives"].get(pid, []))
    w += " " + " ".join(ctx["aliases"].get(pid, [])) + " " + (ctx["places"][pid].get("held_by") or "")
    d = ctx["drafts"].get(pid)
    if d:
        w += " " + " ".join(room_names(d)) + " " + d.get("built", "")
    w += " " + " ".join(ctx.get("quest_needs", {}).get(pid, []))   # what the record says its quests need of it
    return w.lower()


def has_feature(words: str, f: str) -> bool:
    return re.search(r"\b" + f + r"(s|es)?\b", words) is not None


def check_story(ctx, R: Report, only=None):
    P = ctx["places"]
    by_name = {norm(p["name"]): pid for pid, p in P.items()}
    for pid, al in ctx["aliases"].items():
        for a in al:
            by_name.setdefault(norm(a), pid)
    defined_factions = set(ctx["factions"])
    for q in ctx["quests"]:
        for _, o in walk(q["data"]):
            fid = o.get("id")
            if isinstance(fid, str) and fid.startswith("faction.") and ("name" in o or "kind" in o) and "access" not in o:
                defined_factions.add(fid)
            ref = o.get("ref")
            if isinstance(ref, str) and ref.startswith("faction."):
                defined_factions.add(ref)
    for q in ctx["quests"]:
        data, path, text = q["data"], q["path"], q["text"]
        main = "/main/" in path
        cause_sfx = " (main quest: the record is wrong)" if main else ""
        qid = data.get("id", path)
        refs = []  # (place id, context, need words)
        for v in [data.get("settlement")] + list(data.get("anchorPlaces") or []):
            if isinstance(v, str):
                refs.append((v, "settlement", ""))
            elif isinstance(v, dict) and v.get("place"):
                refs.append((v["place"], "anchorPlaces", ""))
        for c in data.get("cast") or []:
            if not isinstance(c, dict):
                continue
            if not isinstance(c.get("persona"), dict):
                c = dict(c, persona={})
            home = c["persona"].get("home")
            if isinstance(home, str):
                home = re.split(r"[ ,(]", home.strip(), maxsplit=1)[0]
            if home:
                refs.append((home, f"cast {c.get('id')} home", ""))
            name = (c.get("persona") or {}).get("name")
            if (c.get("persona") or {}).get("status") in ("canon", "bmv", "existing") and name and \
                    name.lower() not in ctx["person_names"]:
                R.add("story", "a quest names a person not in the records", home,
                      f"{qid}: cast {c.get('id')} '{name}' ({c['persona']['status']})", f"{path}:{line_of(text, name)}")
        for pl in data.get("placements") or []:
            a = pl.get("anchor") if isinstance(pl, dict) else None
            if not isinstance(a, dict) or not a.get("place"):
                continue
            pid = a["place"]
            refs.append((pid, f"placement {pl.get('ref')}", a.get("need") or ""))
            ln = f"{path}:{line_of(text, 'ref: ' + str(pl.get('ref')))}"
            if pid in P and (not only or pid == only):
                spot = f"{qid.split('.')[-1] if isinstance(qid, str) else qid}/{pl.get('ref')}"
                d = ctx["drafts"].get(pid)
                spots = d["spots"] if d else set()   # quests.jsonl spots and the place's own people cast as a quest ref
                own = str(pl.get("formKey") or "").split(":")[-1] in (d or {}).get("ids", ())   # the place's own thing
                if d and not own and not any(s.endswith("/" + str(pl.get("ref"))) for s in spots):
                    R.add("story", "a quest placement with no spot in its place's quests.jsonl", pid, spot, ln)
                room = a.get("room")
                if room and d:
                    rooms = {norm(x) for x in room_names(d)}
                    # an outdoor enclosure a quest calls a room (a cage) is the quest's own named door or thing,
                    # standing at its spot in this place's quests.jsonl
                    rooms |= {norm(str(o.get("name"))) for o in data.get("placements") or [] if isinstance(o, dict)
                              and o.get("name") and (o.get("anchor") or {}).get("place") == pid
                              and any(s.endswith("/" + str(o.get("ref"))) for s in spots)}
                    if norm(room) not in rooms:
                        R.add("story", "a quest names a room the draft does not have" + cause_sfx, pid,
                              f"{qid}: room '{room}'", ln)
        missing_seen = set()
        for pid, where, need in refs:
            if only and pid != only:
                continue
            if pid not in P:
                if pid in missing_seen:
                    continue
                missing_seen.add(pid)
                R.add("story", "a quest names a place not in the records", pid, f"{qid}: {where} '{pid}'",
                      f"{path}:{line_of(text, pid)}")
                continue
            if need:
                words = place_words(ctx, pid)
                for f in FEATURES:
                    if has_feature(need.lower(), f) and not has_feature(words, f):
                        R.add("story", "a quest asks of a place what its record and draft lack" + cause_sfx, pid,
                              f"{qid} {where}: '{f}' ({need[:90]})", f"{path}:{line_of(text, need[:40])}; {ctx['place_ev'][pid]}")
        for _, o in walk(data):
            for k in ("id", "faction"):
                v = o.get(k)
                if isinstance(v, str) and v.startswith("faction.") and v not in defined_factions and not only:
                    R.add("story", "a quest names a faction not in the records", None, f"{qid}: {v}",
                          f"{path}:{line_of(text, v)}")
                    defined_factions.add(v)  # once per faction
        named = {r[0] for r in refs}
        for m in PLACE_ID.finditer(text):
            if m.group(0) not in P and m.group(0) not in named and (not only or m.group(0) == only):
                named.add(m.group(0))
                R.add("story", "a quest names a place not in the records", m.group(0), f"{qid}: '{m.group(0)}'",
                      f"{path}:{text.count(chr(10), 0, m.start()) + 1}")
    # the story-line pages: place ids and real place names that no record carries
    src_names = {}
    world_names = {norm(r.get("name", "")) for r in ctx["regions"].values()} | {norm(c.get("name", "")) for c in ctx["cultures"].values()}
    squashed = {k.replace(" ", "") for k in by_name}
    alltext = "\n".join(ctx["lines"].values())
    for s in ctx["source_place"].values():
        n = (s.get("name") or "").strip()
        if norm(n).replace(" ", "") in squashed or re.search(r"\b" + re.escape(n.lower()) + r"\b", alltext):
            continue  # a record carries it, or the pages use it as a common word
        if s.get("mined_group") == "bmv" and len(n) >= 5 and n[0].isupper() and norm(n) not in by_name \
                and norm(n) not in world_names and not any(norm(n) in w or w in norm(n) for w in world_names if w):
            src_names[n] = s["id"]
    for rel, text in ctx["lines"].items():
        main = rel.endswith("main-plot.md")
        for m in PLACE_ID.finditer(text):
            if m.group(0) not in P and (not only or m.group(0) == only):
                R.add("story", "a story page names a place not in the records", m.group(0), m.group(0),
                      f"{rel}:{text.count(chr(10), 0, m.start()) + 1}")
        if only:
            continue
        seen = set()
        for n in src_names:
            for m in re.finditer(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", text):
                if n in seen:
                    break
                seen.add(n)
                R.add("story", "a story page names a source place no record carries" + (" (main quest)" if main else ""),
                      None, f"'{n}' ({src_names[n]})", f"{rel}:{text.count(chr(10), 0, m.start()) + 1}")


# ---------------------------------------------------------------- 6 drafts
def check_redraft(ctx, R: Report, pid: str, d: dict):
    """A draft is of its allocated source (place_source rank 0). One whose source was changed after it was drafted
    carries place.json `redraft` {source_id: the allocated source, why}: listed as owed, never failing, until it is
    redrafted; a draft of another source with no such mark, or a mark naming another source, fails."""
    pl, rel = d["place"], d["rel"]
    if (d["place"].get("source_id") or "").startswith("kit."):
        return                                       # laid out by a kit: it has no source place to be compared with
    alloc = next((r["source_place_id"] for r in ctx["place_source"].get(pid, []) if r["rank"] == 0), None)
    src, red = pl.get("source_id"), pl.get("redraft")
    if red is not None and not (isinstance(red, dict) and red.get("source_id") and len(red.get("why") or "") >= 20):
        R.add("draft", "a redraft mark without its new source and a reason", pid, json.dumps(red)[:160], rel)
    elif red and src == red["source_id"]:
        R.add("draft", "a redraft mark on a draft already of its source", pid, f"drafted from {src}", rel)
    elif red and red["source_id"] != alloc:
        R.add("draft", "a redraft mark naming another source than the allocated one", pid,
              f"mark {red['source_id']}, allocated {alloc}", rel)
    elif red:
        R.owe("draft", "a draft awaiting its redraft from a new source", pid,
              f"drafted from {src}; {red['why']}", rel)
    elif alloc and src and src != alloc:
        R.add("draft", "a draft from another source than its allocated one", pid,
              f"drafted from {src}, allocated {alloc} (redraft it, or mark place.json `redraft`)", rel)


def check_drafts(ctx, R: Report, only=None):
    for pid, d in ctx["drafts"].items():
        if only and pid != only:
            continue
        p = ctx["places"].get(pid)
        rel = d["rel"]
        if not p:
            R.add("draft", "a draft with no place record", pid, rel, rel)
            continue
        check_redraft(ctx, R, pid, d)
        from tools.places import character
        if pid in character.drafted():
            for fault in character.faults_of(pid):
                # a place the owner signed off stands as he read it: a note it never had is his to ask for
                (R.owe if pid in ctx.get("signed_off", ()) else R.add)("draft", "the place's character falls short", pid, fault,
                      f"place_note:{pid}; newworld/sources/people/{pid}.json")
        draft = d["place"].get("draft") or {}
        from tools.places.draft import plan
        gives = ctx["gives"].get(pid, [])
        for cause, detail in plan.faults(draft.get("plan"), gives):
            ev = next((g["_ev"] for g in gives if cause == plan.NO_GIVE and f" {g['give_kind_id']} " in detail), None)
            R.add("draft", cause, pid, detail, f"{rel}; {ev}" if ev else rel)
        from tools.places import populations as PP
        pm = PP.measure(pid, PP.records().get(pid, {}))
        if (o := PP.owed(pm)):
            R.owe("draft", "the place's people are owed a cut to Skyrim's range for its kind", pid, o,
                  f"newworld/places/{pid}/people.jsonl; tools/places/populations.py OWED")
        for f in PP.place_faults(pm):
            R.add("draft", "the place's people are over Skyrim's range for its kind", pid, f,
                  f"newworld/places/{pid}/people.jsonl; tools/places/populations.py RULES")
        ck = d["check"]
        if not ck:
            # owed, never failing: the update builds every place of main's newest commit itself and reads it back
            R.owe("draft", "a draft with no built check", pid, "no out/places/shards/<id>/check.json", rel)
            continue
        if not d["check_newer"] and d.get("check_owed"):
            # the place's own files are as checked; only code or shared records moved: owed, cleared by one command
            R.owe("draft", "the built check is owed a refresh", pid,
                  f"{d.get('check_why')}; clear it with `python -m tools.places verify`", f"out/places/shards/{pid}/check.json")
        elif not d["check_newer"]:
            R.owe("draft", "the built check is stale against the draft", pid, d.get("check_why") or "a file the build or checks read changed",
                  f"out/places/shards/{pid}/check.json")
            continue                          # what it found was of other files
        causes = {"nordic": "a Nordic piece in the draft", "seat": "a floating or sunk piece in the draft",
                  "land": "a floating or sunk piece in the draft", "primitives": "an unresolved model in the draft"}
        found = R.add if d["check_newer"] else R.owe   # a check owed a refresh says what it found, and judges nothing
        for k, r in (ck.get("results") or {}).items():
            if r and not r.get("ok"):
                found("draft", causes.get(k, "a red built check"), pid,
                      f"{k}: {r.get('n')} failures: {'; '.join(map(str, r.get('failures', [])[:2]))[:160]}",
                      f"out/places/shards/{pid}/check_failures/{k}.txt")


# ---------------------------------------------------------------- 7 generated
def check_generated(ctx, R: Report, only=None):
    if only:
        return
    g = ctx["generated"]
    if g.get("error"):
        R.add("generated", "a generated page could not be checked", None, g["error"], "tools/newworld")
    if g.get("atlas"):
        # said here; the deploy check's `pages` stage is the one that fails for it (tooling/pages.py), so one page is one red
        R.owe("generated", "the Atlas is behind its sources", None, g["atlas"][:200], "tools/newworld/atlas.json")
    if g.get("explorer"):
        R.owe("generated", "the story explorer is behind its sources", None, g["explorer"][:200],
              "tools/newworld/story_explorer.json")
    for f in g.get("digest") or []:
        R.add("generated", "the story digest is behind its sources", None, f, f)


RETIRED = Path("story/design/retired-names.json")
NAME_SKIP_DIRS = {".git", "out", "worktrees", "node_modules", "__pycache__", ".venv"}
NAME_SUFFIXES = {".md", ".json", ".jsonl", ".yaml", ".yml", ".py", ".txt", ".tsv", ".sql", ".psc", ".cs", ".sh", ".toml"}


def _glob_rx(g: str) -> re.Pattern:
    """A path glob (`**` any depth, `*` within one segment, `[..]` a class) as an anchored pattern."""
    out, i = "", 0
    while i < len(g):
        if g.startswith("**", i):
            out, i = out + ".*", i + 2
        elif g[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif g[i] == "[":
            j = g.index("]", i)
            out, i = out + g[i:j + 1], j + 1
        else:
            out, i = out + re.escape(g[i]), i + 1
    return re.compile(out + r"\Z")


def _needles(row: dict) -> set[str]:
    """A cheap literal sieve for a row: each pattern's longest run of letters, looked for in lower-cased text."""
    return {max(re.findall(r"[a-z]+", re.sub(r"\\.", " ", m.lower())), key=len) for m in row["match"]}


def load_names(root: Path, paths: list[str] | None = None) -> tuple[dict, dict[str, str]]:
    """The retired-names table and every text file it governs (exempt paths are not read); only `paths` (repository
    paths) when given."""
    p = root / RETIRED
    if not p.exists():
        return {}, {}
    table = json.loads(p.read_text(encoding="utf-8"))
    exempt = [_glob_rx(e["glob"]) for e in table["scope"]["exempt"]]
    needles = {k for n in table["names"] for k in _needles(n)}
    files: dict[str, str] = {}
    walk = os.walk(root) if paths is None else [(str(root / Path(p).parent), [], [Path(p).name]) for p in paths]
    for d, ds, fs in walk:
        ds[:] = [x for x in ds if x not in NAME_SKIP_DIRS]
        for f in fs:
            fp = Path(d) / f
            if not fp.is_file() or fp.suffix not in NAME_SUFFIXES or fp.is_symlink():
                continue
            rel = fp.relative_to(root).as_posix()
            if any(rx.match(rel) for rx in exempt):
                continue
            try:
                text = fp.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            low = text.lower()
            if any(k in low for k in needles):   # only files that could hold a retired name are kept
                files[rel] = text
    return table, files


def retired_names_in(root: Path, paths: list[str]) -> list[Finding]:
    """The retired names the given files use outside their allowed sense (the lane check's cut of check_names: the
    files a change touched, in a second)."""
    table, files = load_names(root, paths)
    R = Report()
    check_names({"names_table": table, "name_files": files}, R)
    return [f for f in R.items if f.cause == "a retired name in a live file"]


def check_names(ctx, R: Report, only=None):
    """No live file uses a retired faction, order, house, company or office name outside its allowed sense
    (story/design/retired-names.json); a path on its owed list is reported as owed until its work lands, and an owed
    path with nothing left to clear fails until it leaves the list."""
    if only:
        return
    table, files = ctx.get("names_table") or {}, ctx.get("name_files") or {}
    if not table:
        return
    owed = [(_glob_rx(o["glob"]), o) for o in table["scope"]["owed"]]
    quoted = [_glob_rx(g) for g in table["scope"].get("quoted", {}).get("globs", [])]
    rows = []
    for n in table["names"]:
        fl = 0 if n.get("case") else re.I
        rows.append((n, re.compile("|".join(f"(?:{m})" for m in n["match"]), fl), _needles(n),
                     [re.compile(a) for a in n.get("allow", [])], [_glob_rx(g) for g in n.get("allow_paths", [])]))
    owed_hit: set[str] = set()
    for rel, text in sorted(files.items()):
        ow = next((o for rx, o in owed if rx.match(rel)), None)
        quotes = any(q.match(rel) for q in quoted)
        low = text.lower()
        for n, rx, needles, allow, apaths in rows:
            if not any(k in low for k in needles) or any(a.match(rel) for a in apaths) or not rx.search(text):
                continue
            for i, line in enumerate(text.splitlines(), 1):
                if not any(k in line.lower() for k in needles):
                    continue
                m = rx.search(line)
                if not m or any(a.search(line) for a in allow) or (quotes and line.lstrip().startswith(">")):
                    continue
                what = f"'{m.group(0)}' is retired: {n['new']}"
                if ow:
                    owed_hit.add(ow["glob"])
                    R.owe("names", "a retired name in a live file", None, what, f"{rel}:{i} ({ow['why']})")
                else:
                    R.add("names", "a retired name in a live file", None, what, f"{rel}:{i}")
    for rx, o in owed:
        if o["glob"] not in owed_hit:
            R.add("names", "an owed path with no retired name left", None, o["glob"], str(RETIRED))


FAMILIES = {"internal": check_internal, "ground": check_ground, "source": check_source, "atlas": check_atlas,
            "story": check_story, "draft": check_drafts, "generated": check_generated, "names": check_names}


def run(ctx, only=None, families=None) -> Report:
    R = Report()
    for name, fn in FAMILIES.items():
        if not families or name in families:
            fn(ctx, R, only)
    return R


def in_scope(root: Path = REPO) -> set[str]:
    """The places being delivered (docs/place-progress/places.json, the lead's list): the owner has nothing begun beyond
    them (chat, 2026-12-25: "deliver up to the end of main quest 7 ... not the whole game")."""
    p = root / "docs/place-progress/places.json"
    return {x["id"] for x in json.loads(p.read_text())} if p.exists() else set()


def to_scope(R: Report, scope: set[str]) -> None:
    """A finding on a place outside `scope` is owed, said with the rest and never failing."""
    if not scope:
        return
    out = [f for f in R.items if f.place is not None and f.place not in scope]
    R.items = [f for f in R.items if f.place is None or f.place in scope]
    R.owed += [Finding(f.family, f"outside what is being delivered: {f.cause}", f.place, f.what, f.evidence) for f in out]


def counts(R: Report) -> dict[str, int]:
    c = collections.Counter(f"{f.family}: {f.cause}" for f in R.items)
    return dict(sorted(c.items()))


def render(R: Report) -> str:
    by: dict = collections.defaultdict(list)
    for f in R.items:
        by[(f.family, f.cause)].append(f)
    lines = []
    for (fam, cause), fs in sorted(by.items()):
        lines.append(f"\n## {fam}: {cause}  ({len(fs)})")
        for f in fs:
            lines.append(f"- {f.place or '-'}: {f.what}  [{f.evidence}]")
    if R.owed:
        lines.append(f"\n## owed, not failing  ({len(R.owed)})")
        lines += [f"- {f.place or '-'}: {f.cause}: {f.what}  [{f.evidence}]" for f in R.owed]
    lines.append(f"\n{len(R.items)} inconsistencies in {len(by)} causes")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--place")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--family", action="append", choices=sorted(FAMILIES))
    ap.add_argument("--summary", action="store_true", help="only the counts per cause")
    a = ap.parse_args(argv)
    ctx = load()
    cr = out_root() / "newworld/cell_region.json"
    ctx["cell_region"] = json.loads(cr.read_text()) if cr.exists() else {}
    R = run(ctx, a.place, a.family)
    if not a.place:
        to_scope(R, in_scope())
    c = counts(R)
    if a.json:
        print(json.dumps({"total": len(R.items), "causes": c, "findings": [asdict(f) for f in R.items],
                          "owed": [asdict(f) for f in R.owed]}, indent=1))
    elif a.summary:
        for k, v in c.items():
            print(f"{v:5d}  {k}")
            for f in [f for f in R.items if f"{f.family}: {f.cause}" == k][:5]:   # which place, so a log says it
                print(f"         {f.place}: {str(f.what)[:200]}")
        print(f"{len(R.items):5d}  total" + (f" ({len(R.owed)} owed, not failing)" if R.owed else ""))
        for (cause, n) in sorted(collections.Counter(f.cause for f in R.owed).items()):
            print(f"  owed {n:3d}  {cause}: {', '.join(sorted({f.place or f.evidence.split(':')[0] for f in R.owed if f.cause == cause}))[:240]}")
    else:
        print(render(R))
    return 1 if R.items else 0


if __name__ == "__main__":
    sys.exit(main())
