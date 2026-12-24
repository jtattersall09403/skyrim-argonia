"""The places' form ids the scenes' or quests' seed looked up, with their values now: that step's key in place of every
place's formids*.json whole, so a place that gains, loses or renumbers a ref no seed reads reseeds nothing, and a
renumbered person the seed reads reseeds it.

The seed writes each key it looks up (Talk.PlaceIds: `<place>\\t<key>` lines, ARGONIA_IDS_LOG) and the step keeps
the list when it ends green (`keep`). `of` prints each kept key with its value now (absent ones too, so a key that
appears moves it); with no kept list it prints every place's formids*.json content, the whole set as before.

    python3 -m tools.questform.ids_used keep <log> <kept>
    python3 -m tools.questform.ids_used of <kept> [<places dir>]
"""
import hashlib
import json
import sys
from pathlib import Path

PLACES = Path("newworld/places")


def place_ids(d: Path) -> dict[str, int]:
    """As Talk.PlaceFormIds reads them: formids.json and its numbered parts, less each faction nobody of the place is
    in (its id is kept for life, its record is not made)."""
    ids: dict[str, int] = {}
    files = [d / "formids.json"] + sorted((f for f in d.glob("formids.*.json") if f.name[8:-5].isdigit()),
                                          key=lambda f: int(f.name[8:-5]))
    for f in files:
        if f.exists():
            ids.update(json.loads(f.read_text()))
    if (d / "people.jsonl").exists():
        made = {"fact:town", "fact:crime"}
        for p in (json.loads(ln) for ln in (d / "people.jsonl").read_text().splitlines() if ln.strip()):
            made |= {"fact:" + r["faction"][len(d.name) + 1:] for r in p.get("faction_ranks") or []
                     if r["faction"].startswith(d.name + ".")}
            made.add("fact:household:" + str((p.get("household") or {}).get("id")))
        ids = {k: v for k, v in ids.items() if k in made or not (
            k.startswith("fact:") and (k.count(":") == 1 or k.startswith("fact:household:")))}
    return ids


def keep(log: Path, kept: Path) -> None:
    lines = sorted({ln for ln in log.read_text().splitlines() if "\t" in ln}) if log.exists() else []
    kept.write_text("".join(ln + "\n" for ln in lines))


def of(kept: Path, places: Path = PLACES) -> str:
    if not kept.exists():
        h = hashlib.sha256()
        for f in sorted(places.glob("*/formids*.json")):
            h.update(str(f).encode() + b"\0" + f.read_bytes())
        return f"whole {h.hexdigest()}\n"
    cache: dict[str, dict[str, int]] = {}
    out = []
    for ln in kept.read_text().splitlines():
        place, key = ln.split("\t", 1)
        if place not in cache:
            cache[place] = place_ids(places / place)
        out.append(f"{place}\t{key}\t{cache[place].get(key, '-')}")
    return "".join(x + "\n" for x in out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "keep":
        keep(Path(a[1]), Path(a[2]))
    elif a[0] == "of":
        sys.stdout.write(of(Path(a[1]), Path(a[2]) if len(a) > 2 else PLACES))
    else:
        sys.exit(__doc__)
