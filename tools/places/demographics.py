"""Who lives in each place, by race: the plan against the people as cast (story/design/world/92-demographics.md).

The plan is written bottom-up. Each region's shares of the ten playable races are reasoned from the lore and its
places (newworld/sources/demographics/regions.json). Each place's record carries a `demographics` entry, written when
the place is researched: how many of its people are of each race and why they live there, started from its region's
shares and its kind (`suggest`) and then set by the place's own facts. Its people are cast to the entry, and each
person's source actor is found for the race and sex cast (`actors`). The province's tally is a count of what the
places say, for reporting; nothing is pushed down from it.

    python -m tools.places demographics                  every place, region and the province: plan against cast
    python -m tools.places demographics <place>          one place: its entry, its region's suggestion, its people
    python -m tools.places demographics suggest <place>  the starting counts for a place's research, from its
                                                         region's shares and its kind
    python -m tools.places demographics recount <place>  write an as-built entry counted from the place's people
    python -m tools.places demographics actors <race> [male|female]
                                                         source actors of that race and sex in the held sources'
                                                         bundles, the least used first

A place's entry, in its research record:
    "demographics": {"basis": "planned" | "as-built", "reasoning": "<how this place differs from its region>",
                     "counts": {"<race id>": n, ...}, "why": {"<race id>": "<why they live here>", ...},
                     "strays": {"<race id>": "<why the cast differs from the count>"}}
A planned entry's counts sum to the record's population and give a reason for every race but the Argonians. The
planned entry and the record's population are early estimates, never a figure to reach: the cast is designed from the
built place, its stories, its culture and its services (place-design), then `recount` writes the as-built entry and
sets the record's population to the cast. The draft check (`faults`) judges a place's people as cast against its entry: a planned entry's race split is an approximate
target: each race within a whole person or a tenth of the people cast (whichever is more) of its share, or a recorded
stray; an as-built
entry exactly, and the record's population (where not 0) equal to the people cast.
"""
from __future__ import annotations

import glob
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGIONS = ROOT / "newworld" / "sources" / "demographics" / "regions.json"
PRIORS = ROOT / "story" / "data" / "sources" / "demographics" / "population-priors.json"
RESEARCH = ROOT / "newworld" / "sources" / "research" / "places"
DB = ROOT / "newworld" / "story" / "data" / "db"
PLACES = ROOT / "newworld" / "places"
BUNDLES = ROOT / "out" / "places" / "bundles"
ARGONIAN = "ArgonianRace"
RACES = ("ArgonianRace", "DarkElfRace", "ImperialRace", "KhajiitRace", "WoodElfRace", "HighElfRace", "BretonRace",
         "RedguardRace", "NordRace", "OrcRace")
SHORT = {"ArgonianRace": "Argonian", "DarkElfRace": "Dunmer", "ImperialRace": "Imperial", "KhajiitRace": "Khajiit",
         "WoodElfRace": "Bosmer", "HighElfRace": "Altmer", "BretonRace": "Breton", "RedguardRace": "Redguard",
         "NordRace": "Nord", "OrcRace": "Orc"}
BASES = ("planned", "as-built")


def _jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def regions(path: Path = REGIONS) -> dict[str, dict]:
    return {r["region"]: r for r in json.loads(path.read_text(encoding="utf-8"))["regions"]}


def kinds(path: Path = PRIORS) -> dict[str, float]:
    return {k: v["weight"] for k, v in json.loads(path.read_text(encoding="utf-8"))["kinds"].items()}


def places(db: Path = DB) -> dict[str, dict]:
    """The place table: id, region, kind, population."""
    return {p["id"]: p for p in _jsonl(db / "place.jsonl")}


def research_files(research: Path = RESEARCH) -> list[Path]:
    return sorted(Path(p) for p in glob.glob(str(research / "*.json")))


def entries(research: Path = RESEARCH) -> dict[str, dict]:
    """{place id: its record's demographics entry}, for every record that has one."""
    out = {}
    for f in research_files(research):
        for r in json.loads(f.read_text(encoding="utf-8")).get("records", []):
            if r.get("demographics"):
                out[r["id"]] = r["demographics"]
    return out


def apportion(total: int, shares: dict[str, float]) -> dict[str, int]:
    """Whole people from shares by the largest remainder; ties to the larger share, then the race's order."""
    s = sum(shares.values()) or 1.0
    raw = {r: total * v / s for r, v in shares.items()}
    out = {r: int(v) for r, v in raw.items()}
    left = total - sum(out.values())
    for r in sorted(raw, key=lambda r: (-(raw[r] - out[r]), -shares[r], RACES.index(r)))[:left]:
        out[r] += 1
    return {r: n for r, n in out.items() if n}


def suggest(pid: str, pl: dict | None = None, rg: dict | None = None, kw: dict | None = None) -> dict:
    """The starting counts for a place: its region's outsider share, scaled by its kind's weight against the region's
    people-weighted mean weight (so the region's places together add up to the region's shares), split among the other
    races as the region splits them; Argonians take the rest. Returns {counts, outsider_share, weight, scale}."""
    pl, rg, kw = pl or places(), rg or regions(), kw or kinds()
    p = pl[pid]
    reg = rg[p["region_id"]]["shares"]
    pop = int(p.get("population") or 0)
    lived = [q for q in pl.values() if q["region_id"] == p["region_id"] and (q.get("population") or 0) > 0]
    people = sum(q["population"] for q in lived)
    mean = (sum(q["population"] * kw.get(q["place_kind_id"], 1.0) for q in lived) / people) if people else 1.0
    w = kw.get(p["place_kind_id"], 1.0)
    out_region = 1.0 - reg.get(ARGONIAN, 0.0)
    o = min(1.0, out_region * w / mean) if mean else 0.0
    others = {r: v for r, v in reg.items() if r != ARGONIAN and v > 0}
    split = {r: o * v / out_region for r, v in others.items()} if out_region else {}
    shares = {ARGONIAN: 1.0 - o, **split}
    return {"counts": apportion(pop, shares), "outsider_share": round(o, 4), "weight": w, "scale": round(1 / mean, 3)}


def cast_races(pid: str, places_dir: Path = PLACES) -> dict[str, str]:
    """{person id: race} as the place's people source casts them (empty before it exists)."""
    from tools.places import identities
    src = identities.source(pid, places_dir)
    if not src.exists():
        return {}
    return {r["id"]: r["race"] for r in json.loads(src.read_text(encoding="utf-8")).get("people", []) if r.get("race")}


def cast(pid: str, places_dir: Path = PLACES) -> Counter | None:
    """The races of a place's people as cast: each row of its people source, the built-on actor's race where a row
    gives none. None when the place has no people source."""
    from tools.places import identities, variant
    src = identities.source(pid, places_dir)
    if not src.exists():
        return None
    rows = json.loads(src.read_text(encoding="utf-8")).get("people", [])
    c = Counter()
    missing = [r for r in rows if not r.get("race")]
    races = _actor_races(variant.record_id(pid), places_dir) if missing else {}
    for r in rows:
        c[r.get("race") or races.get(r.get("id")) or "unknown"] += 1
    return c


def _actor_races(pid: str, places_dir: Path) -> dict[str, str]:
    """{person id: race} from each person's built-on actor (people.jsonl base_from) in the source bundles."""
    f = places_dir / pid / "people.jsonl"
    if not f.exists():
        return {}
    want = {r["id"]: r.get("base_from") for r in _jsonl(f)}
    keys = set(want.values())
    race = {}
    for nf in glob.glob(str(BUNDLES / "src.*" / "npcs.jsonl")):
        for n in _jsonl(Path(nf)):
            if n.get("key") in keys and n.get("race_edid"):
                race[n["key"]] = n["race_edid"]
    return {i: race[b] for i, b in want.items() if b in race}


# the race split is an approximate target (owner, 2026-12-19): a race is off only when more than a whole person and
# more than this share of the people cast away from its planned share
SPLIT_SLACK = 0.1


def entry_faults(pid: str, e: dict, population: int | None) -> list[str]:
    """What a demographics entry itself must say."""
    bad = []
    if e.get("basis") not in BASES:
        bad.append(f"{pid}: demographics basis {e.get('basis')!r} is not one of {BASES}")
    counts = e.get("counts") or {}
    unknown = sorted((set(counts) | set(e.get("why") or {}) | set(e.get("strays") or {})) - set(RACES))
    if unknown:
        bad.append(f"{pid}: demographics lists races that are not the ten: {unknown}")
    if not (e.get("reasoning") or "").strip():
        bad.append(f"{pid}: demographics has no reasoning")
    if e.get("basis") == "planned":
        if population is not None and sum(counts.values()) != population:
            bad.append(f"{pid}: demographics counts sum to {sum(counts.values())}, the record's population is "
                       f"{population}")
        bad += [f"{pid}: demographics gives no reason why its {SHORT.get(r, r)} live here"
                for r, n in counts.items() if n and r != ARGONIAN and not ((e.get("why") or {}).get(r) or "").strip()]
    return bad


def faults(pid: str, places_dir: Path = PLACES, research: Path = RESEARCH, db: Path = DB) -> list[str]:
    """The draft check's rule: a place whose people are cast (its people source exists) and whose record is one of
    ours is judged against its demographics entry."""
    from tools.places import variant
    rid = variant.record_id(pid)
    c = cast(pid, places_dir)
    if c is None:
        return []
    pl = places(db)
    if rid not in pl:
        return []
    e = entries(research).get(rid)
    if e is None:
        return [f"{pid}: its record has no demographics entry: write it by the skill place-research "
                f"(`python -m tools.places demographics suggest {rid}` gives the starting counts)"]
    bad = entry_faults(rid, e, pl[rid].get("population"))
    counts = {r: n for r, n in (e.get("counts") or {}).items() if n}
    if e.get("basis") == "as-built":
        have = {r: n for r, n in c.items() if n}
        if have != counts:
            bad.append(f"{pid}: its people as cast ({_fmt(have)}) are not its as-built demographics ({_fmt(counts)}): "
                       f"`python -m tools.places demographics recount {rid}`, or plan the place anew by place-research")
        pop, n = pl[rid].get("population") or 0, sum(c.values())
        if pop and pop != n:
            bad.append(f"{pid}: its record's population is {pop}, its designed cast is {n} people of its own (the "
                       f"quests' people placed there count only against its kind's ceiling): the record follows the cast "
                       f"(`python -m tools.places demographics recount {rid}`)")
        return bad
    n, total = sum(c.values()), sum(counts.values()) or 1
    strays = e.get("strays") or {}
    # the Argonians are the rest: each other race is judged against its count, and they follow
    for r in sorted((set(counts) | set(c)) - {ARGONIAN}, key=lambda r: RACES.index(r) if r in RACES else 99):
        want = counts.get(r, 0) * n / total
        if abs(c.get(r, 0) - want) > max(1, SPLIT_SLACK * n) and not (strays.get(r) or "").strip():
            bad.append(f"{pid}: {c.get(r, 0)} {SHORT.get(r, r)} cast where its demographics plan {want:.1f} of {n} "
                       f"people: cast near the plan, or record why in demographics.strays")
    return bad


def _fmt(c: dict) -> str:
    return ", ".join(f"{SHORT.get(r, r)} {n}" for r, n in sorted(c.items(), key=lambda kv: -kv[1])) or "nobody"


def recount(pid: str, places_dir: Path = PLACES, research: Path = RESEARCH) -> dict:
    """Write the place's as-built entry from its people as cast, keeping any reasons the entry already gives."""
    from tools.places import variant
    rid = variant.record_id(pid)
    c = cast(pid, places_dir)
    if c is None:
        raise SystemExit(f"{pid}: no people source to count")
    for f in research_files(research):
        doc = json.loads(f.read_text(encoding="utf-8"))
        for r in doc.get("records", []):
            if r["id"] != rid:
                continue
            old = r.get("demographics") or {}
            counts = {k: c[k] for k in RACES if c.get(k)}
            r["demographics"] = {
                "basis": "as-built",
                "reasoning": old.get("reasoning") or "Counted from its people as drafted; the owner ruled the places "
                                                     "drafted before the demographics plan fine as they stand.",
                "counts": counts,
                "why": {k: v for k, v in (old.get("why") or {}).items() if k in counts}}
            if r.get("population"):     # 0 is a place nobody lives at (a band works it): it stays 0
                r["population"] = sum(counts.values())
            f.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            return r["demographics"]
    raise SystemExit(f"{rid}: no research record")


def actors(race: str, sex: str | None = None, bundles: Path = BUNDLES, places_dir: Path = PLACES) -> list[tuple]:
    """Source actors a person of the race (and sex) can be built on, from every source bundle, with how many people of
    our places are built on each: [(uses, key, edid, name, sex, source)], the least used first."""
    from tools.places.draft.people import usable
    used = Counter()
    for f in glob.glob(str(places_dir / "*" / "people.jsonl")):
        if "@" in Path(f).parent.name:
            continue
        used.update(r.get("base_from") for r in _jsonl(Path(f)))
    out, seen = [], set()
    for nf in sorted(glob.glob(str(bundles / "src.*" / "npcs.jsonl"))):
        npcs = {n["key"]: n for n in _jsonl(Path(nf))}
        for k, n in npcs.items():
            if k in seen or str(n.get("race_edid") or "").lower() != race.lower():
                continue
            if sex and str(n.get("sex") or "").lower() != sex.lower():
                continue
            if not usable(n, npcs, race_wanted=race):
                continue
            seen.add(k)
            out.append((used.get(k, 0), k, n.get("edid"), n.get("name"), n.get("sex"), Path(nf).parent.name[4:]))
    return sorted(out, key=lambda t: (t[0], t[5], t[1]))


def load(w) -> None:
    """The region plan and every place's entry into the database (tools/newworld/stockdb.py loads them with the
    people)."""
    for r in regions().values():
        w.insert_many("region_race", [{"region_id": r["region"], "race_id": k, "share": r["shares"][k],
                                       "why": r["why"][k], "cites": " ".join(r["cites"][k]),
                                       "statement_tier_id": r["tier"]} for k in RACES])
    have = {p.id for p in w.rows("place")}
    for pid, e in sorted(entries().items()):
        if pid not in have:
            continue
        w.insert("place_demographics", place_id=pid, basis=e["basis"], reasoning=e["reasoning"])
        counts = e.get("counts") or {}
        w.insert_many("place_race", [{"place_id": pid, "race_id": k, "count": counts.get(k, 0),
                                      "why": (e.get("why") or {}).get(k), "stray": (e.get("strays") or {}).get(k)}
                                     for k in RACES if counts.get(k) or (e.get("strays") or {}).get(k)])


def tally(pl=None, rg=None, kw=None, en=None, places_dir: Path = PLACES) -> dict:
    """{place id: (basis, planned counts, cast counts or None)} for every place with people, planned from its entry
    or, before it has one, from `suggest`."""
    pl, rg, kw = pl or places(), rg or regions(), kw or kinds()
    en = entries() if en is None else en
    out = {}
    for pid, p in sorted(pl.items()):
        if not (p.get("population") or 0) and pid not in en:
            continue
        e = en.get(pid)
        planned = {k: v for k, v in (e or {}).get("counts", {}).items() if v} if e else \
            suggest(pid, pl, rg, kw)["counts"]
        c = cast(pid, places_dir)
        out[pid] = (e["basis"] if e else "suggested", planned, dict(c) if c is not None else None)
    return out


def _row(label: str, c: dict, width: int = 34) -> str:
    n = sum(c.values()) or 1
    return f"{label:{width}s} {sum(c.values()):5d}  " + " ".join(f"{SHORT[r]} {c.get(r, 0) / n:.3f}" for r in RACES
                                                                if c.get(r))


def report(places_dir: Path = PLACES) -> int:
    pl, rg, kw = places(), regions(), kinds()
    t = tally(pl, rg, kw, places_dir=places_dir)
    print("Drafted places: the plan against the people as cast")
    for pid, (basis, planned, c) in t.items():
        if c is not None:
            print(f"  {pid} ({basis})")
            print("    " + _row("planned", planned, 10))
            print("    " + _row("cast", c, 10))
    print("\nRegions: the region's shares, the places' plans together, and the people cast so far")
    for rid, r in sorted(rg.items()):
        mine = [v for k, v in t.items() if pl.get(k, {}).get("region_id") == rid]
        planned, castc = Counter(), Counter()
        for _, p_, c in mine:
            planned.update(p_)
            castc.update(c or {})
        print(f"  {rid}")
        print("    region shares " + " ".join(f"{SHORT[k]} {v:.3f}" for k, v in r["shares"].items() if v))
        print("    " + _row("places planned", planned, 14))
        if castc:
            print("    " + _row("cast so far", castc, 14))
    planned, castc = Counter(), Counter()
    for _, p_, c in t.values():
        planned.update(p_)
        castc.update(c or {})
    print("\nProvince (a count of what the places say, for reporting)")
    print("  " + _row("planned", planned, 10))
    print("  " + _row("cast so far", castc, 10))
    print("  absent from the plan: " + (", ".join(SHORT[r] for r in RACES if not planned.get(r)) or "none"))
    print("  absent from the people cast so far: " + (", ".join(SHORT[r] for r in RACES if not castc.get(r)) or "none"))
    return 0


def show(pid: str) -> int:
    pl = places()
    if pid not in pl:
        print(f"{pid}: no such place", file=sys.stderr)
        return 2
    p = pl[pid]
    s = suggest(pid, pl)
    print(f"{pid}: {p['place_kind_id']} in {p['region_id']}, population {p.get('population')}")
    print(f"  suggested from the region (kind weight {s['weight']}, outsiders {s['outsider_share']}): "
          f"{_fmt(s['counts'])}")
    e = entries().get(pid)
    if e:
        print(f"  entry ({e['basis']}): {_fmt(e.get('counts') or {})}")
        print(f"    {e.get('reasoning')}")
        for r, why in (e.get("why") or {}).items():
            print(f"    {SHORT.get(r, r)}: {why}")
    else:
        print("  no entry yet")
    c = cast(pid)
    print(f"  cast: {_fmt(dict(c)) if c is not None else 'no people source yet'}")
    bad = faults(pid)
    for b in bad:
        print("  FAULT " + b)
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if not argv:
        return report()
    if argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "suggest" and len(argv) == 2:
        s = suggest(argv[1])
        print(json.dumps(s, indent=1))
        return 0
    if argv[0] == "recount" and len(argv) == 2:
        print(json.dumps(recount(argv[1]), indent=1, ensure_ascii=False))
        return 0
    if argv[0] == "actors" and len(argv) in (2, 3):
        rows = actors(argv[1], argv[2] if len(argv) == 3 else None)
        for u, k, edid, name, sx, src in rows:
            print(f"{u:3d}  {k:40s} {edid or '':32s} {name or '':28s} {sx or '':7s} {src}")
        if not rows:
            print(f"no usable {argv[1]} {argv[2] if len(argv) == 3 else ''} in the source bundles: cut a source that "
                  "has one (place-plan, people_from)")
        return 0
    if len(argv) == 1:
        return show(argv[0])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
