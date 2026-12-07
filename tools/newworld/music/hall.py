"""Hall music: what a seat of rule plays inside, made from its town's music by Skyrim's measured relationship
(docs/design/music.md "Hall music"; the exercise is the skill `hall-music`).

Skyrim's walled cities play one town type in their houses, shops and streets (MUSTownTest) and one hall type in a
jarl's hall (MUSCastle). The relationship between the two, trait by trait, is kept as numbers in
newworld/sources/music/hall_relation.json; a hall piece of ours is briefed and picked so it stands to its own town's
piece as Skyrim's halls stand to theirs.

    python3 -m tools.newworld.music.hall relation --hall <file>... --town <file>...
                    measure Skyrim's hall and town tracks (the owned game's files, read from the player's archive into
                    the private folder) and write the relationship
    python3 -m tools.newworld.music.hall target <town piece>
                    the traits a hall piece of that town should have
    python3 -m tools.newworld.music.hall fit <take> <town piece>
                    each trait of a take against the target, and whether it passes

Needs numpy and scipy (the tools' venv, ~/.argonia/venv). One file is measured at a time (about 0.5 GB at its peak).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

RELATION = Path(__file__).resolve().parents[3] / "newworld/sources/music/hall_relation.json"
# traits that scale with the town piece: the hall's value is the town's times Skyrim's ratio
RATIO = ("seconds", "lra_lu", "centroid_hz", "onsets_per_s", "percussive", "high_share")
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


def relation(hall: list[str], town: list[str]) -> dict:
    from tools.newworld.music.traits import traits
    h = {Path(f).stem: _row(traits(f)) for f in hall}
    t = {Path(f).stem: _row(traits(f)) for f in town}
    hr, tr = list(h.values()), list(t.values())
    out = {"about": "Skyrim's hall music (MUSCastle) against its town music (MUSTownTest's four town day tracks), "
                    "measured by tools/newworld/music/traits.py from the owned game's files (hall.py relation). "
                    "ratio: hall mean over town mean; lufs_gap: hall mean less town mean; hall_bass_share and "
                    "hall_modes: the halls' own values.",
           "hall": h, "town": t,
           "ratio": {k: round(_mean(hr, k) / _mean(tr, k), 3) for k in RATIO},
           "lufs_gap": round(_mean(hr, "lufs") - _mean(tr, "lufs"), 2),
           "hall_bass_share": [min(r["bass_share"] for r in hr), max(r["bass_share"] for r in hr)],
           "hall_modes": sorted({r["mode"] for r in hr})}
    return out


def target(town: dict, rel: dict) -> dict:
    out = {k: round(town[k] * rel["ratio"][k], 3) for k in RATIO}
    out["bass_share_at_least"] = rel["hall_bass_share"][0]
    out["mode"] = rel["hall_modes"][0] if len(rel["hall_modes"]) == 1 else rel["hall_modes"]
    out["lufs_over_town"] = rel["lufs_gap"]
    return out


def fit(take: dict, town: dict, distance: float, rel: dict) -> dict:
    """Each trait's factor off its target (1 is on it), the score (the sum of their logs, smaller is nearer) and the
    traits that fail: a ratio trait more than TOLERANCE off, the bass share under the halls', a mode not theirs, a
    tonal distance from the town piece outside TONAL."""
    tg = target(town, rel)
    off = {k: round(take[k] / tg[k], 2) if tg[k] else 0.0 for k in RATIO}
    fails = [k for k, v in off.items() if not (1 / TOLERANCE <= v <= TOLERANCE)]
    if take["bass_share"] < tg["bass_share_at_least"]:
        fails.append("bass_share")
    if take["mode"] not in rel["hall_modes"]:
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
    if argv[:1] == ["relation"]:
        hall = argv[argv.index("--hall") + 1:argv.index("--town")]
        town = argv[argv.index("--town") + 1:]
        RELATION.write_text(json.dumps(relation(hall, town), indent=1) + "\n")
        print(RELATION)
        return 0
    rel = json.loads(RELATION.read_text())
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
