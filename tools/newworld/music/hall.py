"""Room music: what a seat of rule (hall) or a lodge (tavern) plays inside, made from its town's music by Skyrim's
measured relationship (docs/design/music.md "Hall music", "Tavern music"; the exercise is the skill `hall-music`).

Skyrim's walled cities play one town type in their houses, shops and streets (MUSTownTest), one hall type in a jarl's
hall (MUSCastle) and one tavern type in an inn (MUSTavern, MUSTavernB). The relationship of each room type to the
town's, trait by trait, is kept as numbers in newworld/sources/music/<kind>_relation.json; a piece of ours is briefed
and picked so it stands to its own town's piece as Skyrim's stand to theirs.

    python3 -m tools.newworld.music.hall relation [--kind hall|tavern] --room <file>... --town <file>...
                    measure Skyrim's room and town tracks (the owned game's files, read from the player's archive into
                    the private folder) and write the relationship
    python3 -m tools.newworld.music.hall target [--kind K] <town piece>
                    the traits a piece of that kind for that town should have
    python3 -m tools.newworld.music.hall fit [--kind K] <take> <town piece>
                    each trait of a take against the target, and whether it passes

Needs numpy and scipy (the tools' venv, ~/.argonia/venv). One file is measured at a time (about 0.5 GB at its peak).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

MUSIC = Path(__file__).resolve().parents[3] / "newworld/sources/music"
# traits that scale with the town piece: the room's value is the town's times Skyrim's ratio. A hall is held to the
# halls' bass share and mode too; a tavern's keys are mixed (two major, three minor) and its bass varies, so neither
KINDS = {
    "hall": {"ratio": ("seconds", "lra_lu", "centroid_hz", "onsets_per_s", "percussive", "high_share"), "bass": True, "mode": True},
    "tavern": {"ratio": ("seconds", "lra_lu", "centroid_hz", "onsets_per_s", "percussive", "side_mid"), "bass": False, "mode": False},
}
RATIO = KINDS["hall"]["ratio"]


def relation_file(kind: str) -> Path:
    return MUSIC / f"{kind}_relation.json"
TOLERANCE = 1.5          # a ratio trait passes within this factor of its target, either way
TONAL = (0.2, 0.45)      # measure.distance from the town piece: kin, not a copy (Skyrim's halls: 0.29-0.34 from the
                         # town tracks in their own minor family; the project's floor for a distinct piece is 0.2)


def _row(t: dict) -> dict:
    b = t["bands"]
    return {"seconds": t["seconds"], "lufs": t["lufs"], "lra_lu": t["lra_lu"], "centroid_hz": t["centroid_hz"],
            "onsets_per_s": t["onsets_per_s"], "percussive": t["percussive"], "bass_share": b[0],
            "high_share": round(b[2] + b[3], 3), "mode": t["key"].split()[1], "key": t["key"],
            "pulse_bpm": t["pulse_bpm"], "quiet_share": t["quiet_share"], "side_mid": t["side_mid"]}


def _mean(rows: list[dict], k: str) -> float:
    return sum(r[k] for r in rows) / len(rows)


TYPES = {"hall": "MUSCastle", "tavern": "MUSTavern and MUSTavernB"}


def relation(room: list[str], town: list[str], kind: str = "hall") -> dict:
    from tools.newworld.music.traits import traits
    h = {Path(f).stem: _row(traits(f)) for f in room}
    t = {Path(f).stem: _row(traits(f)) for f in town}
    hr, tr = list(h.values()), list(t.values())
    k = KINDS[kind]
    out = {"about": f"Skyrim's {kind} music ({TYPES[kind]}) against its town music (MUSTownTest's four town day tracks), "
                    "measured by tools/newworld/music/traits.py from the owned game's files (hall.py relation). "
                    "ratio: room mean over town mean; lufs_gap: room mean less town mean; bass_share and modes: the "
                    "room tracks' own values, held only where `rules` says so.",
           "kind": kind, "room": h, "town": t,
           "ratio": {x: round(_mean(hr, x) / _mean(tr, x), 3) for x in k["ratio"]},
           "lufs_gap": round(_mean(hr, "lufs") - _mean(tr, "lufs"), 2),
           "bass_share": [min(r["bass_share"] for r in hr), max(r["bass_share"] for r in hr)],
           "modes": sorted({r["mode"] for r in hr}),
           "rules": {"bass": k["bass"], "mode": k["mode"]}}
    return out


def target(town: dict, rel: dict) -> dict:
    out = {k: round(town[k] * v, 3) for k, v in rel["ratio"].items()}
    if rel["rules"]["bass"]:
        out["bass_share_at_least"] = rel["bass_share"][0]
    if rel["rules"]["mode"]:
        out["mode"] = rel["modes"][0] if len(rel["modes"]) == 1 else rel["modes"]
    out["lufs_over_town"] = rel["lufs_gap"]
    return out


def fit(take: dict, town: dict, distance: float, rel: dict) -> dict:
    """Each trait's factor off its target (1 is on it), the score (the sum of their logs, smaller is nearer) and the
    traits that fail: a ratio trait more than TOLERANCE off, where the kind holds them the bass share under the room
    tracks' and a mode not theirs, a tonal distance from the town piece outside TONAL."""
    tg = target(town, rel)
    off = {k: round(take[k] / tg[k], 2) if tg[k] else 0.0 for k in rel["ratio"]}
    fails = [k for k, v in off.items() if not (1 / TOLERANCE <= v <= TOLERANCE)]
    if rel["rules"]["bass"] and take["bass_share"] < tg["bass_share_at_least"]:
        fails.append("bass_share")
    if rel["rules"]["mode"] and take["mode"] not in rel["modes"]:
        fails.append("mode")
    if not TONAL[0] <= distance <= TONAL[1]:
        fails.append("tonal_distance")
    score = round(sum(abs(math.log(max(v, 1e-6))) for v in off.values()), 3)
    return {"off": off, "bass_share": take["bass_share"], "mode": take["mode"], "tonal_distance": distance,
            "score": score, "fails": fails}


def measure_pair(take_file: str, town_file: str) -> tuple[dict, dict, float]:
    from tools.newworld.music import measure as m
    from tools.newworld.music.traits import traits
    a, b = m.measure(take_file), m.measure(town_file)
    return _row(traits(take_file)), _row(traits(town_file)), m.distance(a, b)


def main(argv: list[str]) -> int:
    kind = "hall"
    if "--kind" in argv:
        i = argv.index("--kind")
        kind, argv = argv[i + 1], argv[:i] + argv[i + 2:]
    if argv[:1] == ["relation"]:
        room = argv[argv.index("--room") + 1:argv.index("--town")]
        town = argv[argv.index("--town") + 1:]
        relation_file(kind).write_text(json.dumps(relation(room, town, kind), indent=1) + "\n")
        print(relation_file(kind))
        return 0
    rel = json.loads(relation_file(kind).read_text())
    if argv[:1] == ["target"]:
        from tools.newworld.music.traits import traits
        print(json.dumps(target(_row(traits(argv[1])), rel)))
        return 0
    if argv[:1] == ["fit"]:
        take, town, d = measure_pair(argv[1], argv[2])
        r = fit(take, town, d, rel)
        print(json.dumps(r))
        return 1 if r["fails"] else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
