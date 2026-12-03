"""People's voices: each person of a place is dealt a vanilla voice type that carries the full set of shared lines
(hellos, idles, combat, hits), by their age and standing, spread over the place so neighbours and households differ
(docs/research/skyrim/people-in-places.md, the voices section; owner #118). The build writes the dealt type into the
record (People.cs, `voice_type`); a person whose row names a voice, or an innkeeper on the rent-a-room list, keeps it.

The pool is vanilla's: no mod adds a usable Argonian voice type (King of the Murkmire's terms forbid its voices).
Only the two native Argonian voices sound Argonian; the rest are human voices that read as neutral. Never on an
Argonian: the Nord types, MaleGuard, the Khajiit types, ElfHaughty, Bandit, Forsworn, Unique types, the Accented and
Dark Elf types.

    python -m tools.places.voices <place_id>...     each place's deal and its voice table, per sex
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PEOPLE = ROOT / "newworld" / "sources" / "people"

NATIVE = {"male": "MaleArgonian", "female": "FemaleArgonian"}
NATIVE_SHARE = 0.3          # about a quarter to a third of a place's Argonians of a sex speak with the native voice
MAX_SHARE = 0.35            # the check: no voice serves more of a place's Argonians of a sex than this (four or more)

# (voice type, who may have it): "any", or a standing the person's row must show
ARGONIAN = {
    "male": [("MaleEvenToned", "any"), ("MaleCommoner", "any"), ("MaleYoungEager", "young"), ("MaleSlyCynical", "any"),
             ("MaleCondescending", "standing"), ("MaleBrute", "rough"), ("MaleOldKindly", "elder"),
             ("MaleOldGrumpy", "elder"), ("MaleCoward", "timid"), ("MaleDrunk", "regular"), ("MaleOrc", "rough"),
             ("MaleSoldier", "guard"), ("MaleCommander", "captain")],
    "female": [("FemaleEvenToned", "any"), ("FemaleCommoner", "any"), ("FemaleYoungEager", "young"),
               ("FemaleSultry", "sultry"), ("FemaleShrill", "any"), ("FemaleCondescending", "standing"),
               ("FemaleOldKindly", "elder"), ("FemaleOldGrumpy", "elder"), ("FemaleCoward", "timid"),
               ("FemaleOrc", "rough"), ("FemaleCommander", "captain")],
}
CHILD = {"male": "MaleChild", "female": "FemaleChild"}
# other races keep the voices vanilla gives their own people
OTHERS = {
    ("DarkElfRace", "male"): ["MaleDarkElf", "DLC2MaleDarkElfCommoner", "DLC2MaleDarkElfCynical", "MaleEvenToned"],
    ("DarkElfRace", "female"): ["FemaleDarkElf", "DLC2FemaleDarkElfCommoner", "FemaleEvenToned"],
    ("KhajiitRace", "male"): ["MaleKhajiit"], ("KhajiitRace", "female"): ["FemaleKhajiit"],
    ("OrcRace", "male"): ["MaleOrc"], ("OrcRace", "female"): ["FemaleOrc"],
    ("HighElfRace", "male"): ["MaleElfHaughty", "MaleEvenToned"], ("HighElfRace", "female"): ["FemaleElfHaughty", "FemaleEvenToned"],
    ("WoodElfRace", "male"): ["MaleElfHaughty", "MaleYoungEager", "MaleEvenToned"],
    ("WoodElfRace", "female"): ["FemaleElfHaughty", "FemaleYoungEager", "FemaleEvenToned"],
}
HUMAN = {"male": ["MaleEvenToned", "MaleCommoner", "MaleYoungEager", "MaleCondescending", "MaleCommonerAccented"],
         "female": ["FemaleEvenToned", "FemaleCommoner", "FemaleYoungEager", "FemaleCondescending", "FemaleSultry"]}

STANDING = {
    "child": re.compile(r"\b(child|boy|girl|hatchling|youngling)\b", re.I),
    "elder": re.compile(r"\b(elder|old|oldest|aged|grandmother|grandfather|longest-serving)\b", re.I),
    "young": re.compile(r"\b(young|apprentice|new gang|youngest|scout|runner|novice)\b", re.I),
    "standing": re.compile(r"\b(speaker|official|clerk|master|magistrate|priest|councillor|steward|gang-master|chief|"
                           r"headman|headwoman|broker|factor|tax)\b", re.I),
    "rough": re.compile(r"\b(hunter|labourer|cutter|loader|porter|smith|warrior|wrestler|bouncer|miner|fisher)\b", re.I),
    "timid": re.compile(r"\b(timid|shy|nervous|fearful|meek|beggar|frightened)\b", re.I),
    "regular": re.compile(r"\b(regular|drinker|drunk|tippler)\b", re.I),
    "sultry": re.compile(r"\b(singer|dancer|innkeeper|broker|server|bard)\b", re.I),
    "captain": re.compile(r"\b(captain|sergeant|commander|warden-chief)\b", re.I),
}


def _seed(*parts: str) -> int:
    return int(hashlib.sha256("|".join(parts).encode()).hexdigest()[:12], 16)


def standing(row: dict) -> set[str]:
    """What a person's row shows of their age and standing (their trade, role, wealth and notes)."""
    text = " ".join([str(row.get("trade") or ""), str(row.get("role") or "")]
                    + [str(n.get("text") or "") for n in row.get("notes") or []])
    trade = f"{row.get('trade') or ''} {row.get('role') or ''}"
    out = {k for k, rx in STANDING.items() if rx.search(trade)}
    out |= {k for k in ("elder", "timid", "regular", "child") if STANDING[k].search(text)}
    if row.get("role") == "guard":
        out |= {"guard", "rough"}
    if str(row.get("wealth") or "") in ("W4", "W5"):
        out.add("standing")
    return out


def allowed(row: dict) -> list[str]:
    """The voice types a person may be dealt, native first for an Argonian."""
    sex = str(row.get("sex") or "male").lower()
    race = str(row.get("race") or "ArgonianRace")
    if race != "ArgonianRace":
        return list(OTHERS.get((race, sex)) or HUMAN[sex])
    st = standing(row)
    if "child" in st:
        return [CHILD[sex]]
    if "guard" in st:
        keep = {"guard", "captain", "rough"}
        return [NATIVE[sex]] + [v for v, who in ARGONIAN[sex] if who in keep and who in st | {"guard", "rough"}
                                and (who != "captain" or "captain" in st)]
    out = [NATIVE[sex]]
    for v, who in ARGONIAN[sex]:
        if who in ("guard", "captain"):
            continue
        if who == "any" or who in st:
            out.append(v)
    if "elder" in st:   # an elder speaks old, natively or with standing
        out = [v for v in out if v == NATIVE[sex] or "Old" in v or "Condescending" in v]
    return out


def deal(place_id: str, rows: list[dict]) -> dict[str, str]:
    """{person id: voice type} for every person of a place: per race and sex, a share of the Argonians on the native
    voice, the rest dealt in a stable order onto the least-used allowed type, never one their household already has
    while another is free. Seeded by place and person ids, so a rebuild deals the same."""
    order = sorted(rows, key=lambda r: _seed(place_id, r["id"]))
    out: dict[str, str] = {}
    used: Counter = Counter()
    house: dict[str, set] = {}
    groups: dict[tuple, list] = {}
    for r in order:
        groups.setdefault((r.get("race") or "ArgonianRace", str(r.get("sex") or "male").lower()), []).append(r)
    for (race, sex), folk in groups.items():
        if race == "ArgonianRace":
            native = NATIVE[sex]
            can = [r for r in folk if native in allowed(r)]
            # a place of eight or fewer hears each voice once; a larger one a share on the native voice
            want = 1 if len(rows) <= 8 else max(1, round(NATIVE_SHARE * len(folk)))
            first = [r for r in can if not any(_house(o) == _house(r) for o in can[:can.index(r)])]
            pick = (first + [r for r in can if r not in first])[:want]   # one native voice per household first
            for r in pick:
                out[r["id"]] = native
                used[native] += 1
                house.setdefault(_house(r), set()).add(native)
        for r in folk:
            if r["id"] in out:
                continue
            opts = [v for v in allowed(r) if not (race == "ArgonianRace" and v == NATIVE[sex])] or allowed(r)
            hh = house.setdefault(_house(r), set())
            # the least-used type the household lacks; another race's own voice first on a tie
            rank = (lambda v: opts.index(v)) if race != "ArgonianRace" else (lambda v: _seed(place_id, r["id"], v))
            pick = min(opts, key=lambda v: (v in hh, used[v], rank(v)))
            out[r["id"]] = pick
            used[pick] += 1
            hh.add(pick)
    return out


def _house(row: dict) -> str:
    h = row.get("household")
    return (h.get("id") if isinstance(h, dict) else h) or row["id"]


def faults(place_id: str, rows: list[dict], voices: dict[str, str]) -> list[str]:
    """A place fails when one voice serves more than MAX_SHARE of its Argonians of a sex (four or more of them), or a
    household of three or more speaks with one voice."""
    out = []
    for sex in ("male", "female"):
        ids = [r["id"] for r in rows if (r.get("race") or "ArgonianRace") == "ArgonianRace"
               and str(r.get("sex") or "male").lower() == sex and r["id"] in voices]
        if len(ids) >= 4:
            v, n = Counter(voices[i] for i in ids).most_common(1)[0]
            if n > MAX_SHARE * len(ids):
                out.append(f"{place_id}: {v} serves {n} of its {len(ids)} Argonian {sex}s (more than {MAX_SHARE:.0%})")
    by_house: dict[str, list] = {}
    for r in rows:
        if r["id"] in voices:
            by_house.setdefault(_house(r), []).append(voices[r["id"]])
    for h, vs in sorted(by_house.items()):
        if len(vs) >= 3 and len(set(vs)) == 1:
            out.append(f"{place_id}: the household {h} of {len(vs)} all speak with {vs[0]}")
    return out


def rows_of(place_id: str) -> list[dict]:
    f = PEOPLE / f"{place_id}.json"
    return json.loads(f.read_text())["people"] if f.exists() else []


def table(rows: list[dict], voices: dict[str, str]) -> dict[str, dict[str, int]]:
    out: dict[str, Counter] = {}
    for r in rows:
        if r["id"] in voices:
            out.setdefault(f"{r.get('race') or 'ArgonianRace'} {r.get('sex')}", Counter())[voices[r["id"]]] += 1
    return {k: dict(v.most_common()) for k, v in sorted(out.items())}


def main(argv: list[str]) -> int:
    bad = 0
    for pid in argv:
        rows = rows_of(pid)
        v = deal(pid, rows)
        print(pid, json.dumps(table(rows, v)))
        for f in faults(pid, rows, v):
            print("  FAIL", f)
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
