"""People's voices: each person of a place is dealt a vanilla voice type that carries the full set of shared lines
(hellos, idles, combat, hits), by their age and standing, spread over the place so neighbours and households differ
(docs/research/skyrim/people-in-places.md, the voices section; owner #118). The build writes the dealt type into the
record (People.cs, `voice_type`); a person whose row names a voice, or an innkeeper on the rent-a-room list, keeps it.

The pool is vanilla's: no mod adds a usable Argonian voice type (King of the Murkmire's terms forbid its voices).
Only the two native Argonian voices sound Argonian; the rest are human voices that read as neutral. Never on an
Argonian: the Nord types, MaleGuard, the Khajiit types, the Orc types (Skyrim gives an Orc voice its strongholds' talk:
RelationshipOrcs, DialogueCrimeOrcs), ElfHaughty, Bandit, Forsworn, Unique types, the Accented and Dark Elf types.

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

# the plain voices carry the bulk: the native one, even-toned, commoner and young-eager for anyone not old or a child;
# the old voices for the old; soldier for a guard, commander for a captain
PLAIN = {"male": ["MaleEvenToned", "MaleCommoner", "MaleYoungEager"],
         "female": ["FemaleEvenToned", "FemaleCommoner", "FemaleYoungEager"]}
OLD = {"male": ["MaleOldKindly", "MaleOldGrumpy"], "female": ["FemaleOldKindly", "FemaleOldGrumpy"]}
GUARD = {"male": ["MaleSoldier"], "female": []}
CAPTAIN = {"male": "MaleCommander", "female": "FemaleCommander"}
# the marked voices: each only where the row gives its reason, and at most MARKED_SHARE of a place's Argonians of a sex
MARKED = {
    "male": [("MaleSlyCynical", "sly"), ("MaleCondescending", "standing"), ("MaleBrute", "rough"),
             ("MaleCoward", "timid"), ("MaleDrunk", "regular")],
    "female": [("FemaleShrill", "shrill"), ("FemaleSultry", "sultry"), ("FemaleCondescending", "standing"),
               ("FemaleCoward", "timid")],
}
MARKED_SHARE = 0.06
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
    "shrill": re.compile(r"\b(quarrel\w*|scold\w*|sharp-tongued|complain\w*|nag\w*|shouts?|hawker|crier|haggl\w*|"
                         r"boss)\b", re.I),
    "sly": re.compile(r"\b(smuggl\w*|thief|fence|gambl\w*|dockhand|broker|swindl\w*|cheat\w*|sly)\b", re.I),
    "standing": re.compile(r"\b(speaker|official|clerk|master|magistrate|priest|councillor|steward|gang-master|chief|"
                           r"headman|headwoman|broker|factor|tax)\b", re.I),
    "rough": re.compile(r"\b(hunter|labourer|cutter|loader|porter|smith|warrior|wrestler|bouncer|miner|fisher)\b", re.I),
    "timid": re.compile(r"\b(timid|shy|nervous|fearful|meek|beggar|frightened)\b", re.I),
    "regular": re.compile(r"\b(regular|drinker|drunk|tippler)\b", re.I),
    "sultry": re.compile(r"\b(singer|dancer|innkeeper|broker|server|bard)\b", re.I),
    "captain": re.compile(r"\b(captain|sergeant|commander|warden-chief)\b", re.I),
}


AGE_BANDS = ("child", "young", "grown", "old")
HOUSE_AGE = {"child": "child", "elder": "old", "grown child": "young", "head": "grown", "partner": "grown",
             "levy": "grown"}
OLD_WORDS = re.compile(r"\b(elder|oldest|old (wo)?man|grandmother|grandfather|grandchild|grey-scaled|"
                       r"(forty|fifty|sixty|seventy|many) years|longest-serving|more months than any)\b", re.I)
YOUNG_WORDS = re.compile(r"\b(young|youngest|apprentice|first (year|season|months)|new gang|novice|hatchling)\b", re.I)


def age_band(row: dict, rows: dict[str, dict]) -> tuple[str | None, str]:
    """(band, reason) from what the records say: the place in the household, kin ties (a parent of a parent is old;
    a parent of a grown child is grown), then the backstory's words. (None, why) where nothing says."""
    notes = " ".join(str(n.get("text") or "") for n in row.get("notes") or [])
    role = (row.get("household") or {}).get("role")
    kids = [rows[x["to"]] for x in row.get("relations") or [] if x.get("kind") == "parent-of" and x.get("to") in rows]
    if role == "child":
        return "child", "a child of the household"
    if any(any(y.get("kind") == "parent-of" for y in k.get("relations") or []) for k in kids):
        return "old", "a grandparent (a parent of a parent)"
    if role == "elder":
        return "old", "the household's elder"
    if OLD_WORDS.search(notes):
        return "old", f"the backstory: '{OLD_WORDS.search(notes).group(0)}'"
    if role == "grown child":
        return "young", "a grown child of the household"
    if YOUNG_WORDS.search(notes) or YOUNG_WORDS.search(str(row.get("trade") or "")):
        m = YOUNG_WORDS.search(notes) or YOUNG_WORDS.search(str(row.get("trade") or ""))
        return "young", f"the row: '{m.group(0)}'"
    if any((k.get("household") or {}).get("role") == "grown child" for k in kids):
        return "grown", "a parent of a grown child"
    if role in HOUSE_AGE:
        return HOUSE_AGE[role], f"the household's {role}"
    return None, f"nothing in the records says (a {role or 'person'} with no age in the backstory)"


def write_age_bands(place_id: str) -> list[str]:
    """Write `age_band` and `age_band_why` onto each row of the place's people source; return the flagged rows."""
    f = PEOPLE / f"{place_id}.json"
    raw = f.read_text()
    doc = json.loads(raw)
    rows = {r["id"]: r for r in doc["people"]}
    flagged = []
    for r in doc["people"]:
        band, why = age_band(r, rows)
        r.pop("age_band", None)
        r["age_band_why"] = why
        if band:
            r["age_band"] = band
        else:
            flagged.append(f"{place_id}: {r.get('name')} ({r['id']}): {why}")
    f.write_text(json.dumps(doc, indent=1 if raw.startswith('{\n "') else 2, ensure_ascii=False) + "\n")
    return flagged


def _seed(*parts: str) -> int:
    return int(hashlib.sha256("|".join(parts).encode()).hexdigest()[:12], 16)


def standing(row: dict) -> set[str]:
    """What a person's row shows of their age and standing (their trade, role, wealth and notes)."""
    text = " ".join([str(row.get("trade") or ""), str(row.get("role") or "")]
                    + [str(n.get("text") or "") for n in row.get("notes") or []])
    trade = f"{row.get('trade') or ''} {row.get('role') or ''}"
    out = {k for k, rx in STANDING.items() if rx.search(trade)}
    out |= {k for k in ("timid", "regular", "shrill", "sly") if STANDING[k].search(text)}
    if any(x.get("kind") == "rival-of" for x in row.get("relations") or []):
        out.add("shrill")
    if row.get("role") == "guard":
        out |= {"guard", "rough"}
    if str(row.get("wealth") or "") in ("W4", "W5"):
        out.add("standing")
    return out


def allowed(row: dict) -> list[str]:
    """The voice types a person may be dealt: by their age band (`age_band`, written by `age`), the plain voices for
    anyone, and each marked voice only where the row gives its reason."""
    sex = str(row.get("sex") or "male").lower()
    race = str(row.get("race") or "ArgonianRace")
    if race != "ArgonianRace":
        return list(OTHERS.get((race, sex)) or HUMAN[sex])
    age, st = row.get("age_band") or "grown", standing(row)
    if age == "child":
        return [CHILD[sex]]
    out = [NATIVE[sex]]
    if "guard" in st:
        out += GUARD[sex] + ([CAPTAIN[sex]] if "captain" in st else [])
    else:
        out += OLD[sex] if age == "old" else PLAIN[sex]
    out += [v for v, why in MARKED[sex] if why in st and not (age == "old" and why == "rough")]
    return out


def marked(voice: str) -> bool:
    return any(voice == v for vs in MARKED.values() for v, _ in vs)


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
            # and never more than the check allows (MAX_SHARE of four or more of a sex)
            want = 1 if len(rows) <= 8 else max(1, round(NATIVE_SHARE * len(folk)))
            if len(folk) >= 4:
                want = max(1, min(want, int(MAX_SHARE * len(folk))))
            first = [r for r in can if not any(_house(o) == _house(r) for o in can[:can.index(r)])]
            pick = (first + [r for r in can if r not in first])[:want]   # one native voice per household first
            for r in pick:
                out[r["id"]] = native
                used[native] += 1
                house.setdefault(_house(r), set()).add(native)
        cap = max(1, int(MARKED_SHARE * len(folk)))
        for r in folk:
            if r["id"] in out:
                continue
            opts = [v for v in allowed(r) if not (race == "ArgonianRace" and v == NATIVE[sex])
                    and not (race == "ArgonianRace" and marked(v) and used[v] >= cap)] or allowed(r)[:1]
            if race == "ArgonianRace" and len(folk) >= 4:      # a watch of many: past the check's share, a guard has a plain voice
                most = max(1, int(MAX_SHARE * len(folk)))
                if all(used[v] >= most for v in opts) and r.get("age_band") != "child":
                    opts = [v for v in PLAIN[sex] if used[v] < most] or opts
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
    if argv[:1] == ["age"]:
        for pid in argv[1:]:
            for f in write_age_bands(pid):
                print("  FLAG", f)
        return 0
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
