"""People's looks (docs/design/appearances.md), first block: the profile hierarchy and the resolver. Nothing here
writes into a place or a plugin.

A person resolves from who they are, never from where they live: race, then their people (Naga, Paatru) or their
culture (`culture_id`, their origin), then their household, then themselves. The result is a look template: one of a
pool per (race, culture, sex), chosen by a stable hash of the person's id, never one another member of their
household holds, and never one another person of the same place holds while the pool has a free one. The template's
own look (head set, markings, palette, complexion, weight) is resolved from the merged profile by the template's own
seed, so the same template always looks the same and every person on it looks like it (they take it whole by Use
Traits: head, body, weight and baked face together).

    python -m tools.places.looks <place_id>     # each person's template and its look
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILES = ROOT / "newworld" / "sources" / "looks" / "profiles.json"
PEOPLE = ROOT / "newworld" / "sources" / "people"
KEYS = ("heads", "hair", "markings", "palette", "weight", "complexion", "age", "skin")


def load(path: Path = PROFILES) -> dict:
    return json.loads(path.read_text())


def _seed(*parts: str) -> int:
    return int(hashlib.sha256("|".join(parts).encode()).hexdigest()[:12], 16)


def _pick(choices: dict, seed: int) -> str:
    total = sum(choices.values())
    x = seed % total
    for name, w in sorted(choices.items()):
        if x < w:
            return name
        x -= w
    raise AssertionError


def _within(rng: list, seed: int) -> float:
    lo, hi = rng
    return round(lo + (hi - lo) * ((seed % 1000) / 999), 2)


def profile(cfg: dict, race: str, culture: str | None, people: str | None = None) -> dict:
    """The merged profile: province, then race, then culture, then a people (Naga) over it; each level names only what
    it changes."""
    out = {k: v for k, v in cfg["province"].items()}
    for level in (cfg["races"].get(race), cfg["cultures"].get(culture or "") if race == "ArgonianRace" else None,
                  cfg.get("peoples", {}).get(people or "")):
        for k, v in (level or {}).items():
            if k in KEYS or k == "unplaceable":
                out[k] = v
    return out


def template_look(cfg: dict, race: str, culture: str | None, sex: str, index: int, people: str | None = None) -> dict:
    """What look template `index` of a pool is: every choice drawn from the merged profile by the template's seed."""
    p = profile(cfg, race, culture, people)
    tid = f"{race}/{people or culture or '-'}/{sex}/{index}"
    look = {"template": tid, "race": race, "sex": sex}
    for k in ("heads", "hair", "markings", "palette", "age"):
        if k in p:
            look[k] = _pick(p[k], _seed(tid, k))
    for k in ("weight", "complexion"):
        look[k] = _within(p[k], _seed(tid, k))
    look["skin"] = p.get("skin")
    return look


def resolve_place(cfg: dict, persons: list[dict]) -> dict[str, dict]:
    """Each person's look template: {person id: look}. A person row: {id, race, sex, culture_id, household: {id},
    people?}. Deterministic; no two of a household share a template, nor two of the place while the pool has room."""
    size = cfg["pool"]["default"]
    used_place: dict[tuple, set] = {}
    used_house: dict[tuple, set] = {}
    out = {}
    for p in sorted(persons, key=lambda r: r["id"]):
        race, sex = p.get("race") or "ArgonianRace", p.get("sex") or "male"
        culture, people = p.get("culture_id"), p.get("people")
        pool = (race, people or culture, sex)
        hid = (p.get("household") or {}).get("id") or p["id"]
        taken_h = used_house.setdefault((hid,) + pool, set())
        taken_p = used_place.setdefault(pool, set())
        start = _seed(p["id"]) % size
        order = [(start + i) % size for i in range(size)]
        free = [i for i in order if i not in taken_h and i not in taken_p] or [i for i in order if i not in taken_h] or order
        i = free[0]
        taken_h.add(i)
        taken_p.add(i)
        out[p["id"]] = template_look(cfg, race, culture, sex, i, people)
    return out


def persons_of(place_id: str) -> list[dict]:
    return json.loads((PEOPLE / f"{place_id}.json").read_text())["people"]


def main(argv: list[str]) -> int:
    cfg = load()
    for pid, look in resolve_place(cfg, persons_of(argv[0])).items():
        print(pid, json.dumps(look))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
