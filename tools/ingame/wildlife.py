"""The wildlife reading of a place in the running game: the animals and critter spawners round a spot, beside what
the ecology build put there, and what each animal does over a minute.

    python3 -m tools.ingame.wildlife <place> [--spot <ref or x,y>] [--range 80] [--gap 20] [--dry]
    python3 -m tools.ingame.wildlife <place> --read <still.json> <still.json> <still.json> [--spot ...]

The player is set at the place's arrival (`arrival.json`), or at `--spot`: a reference of the place's files, a
point, or `country` (the build's benign animal within COUNTRY_M of the arrival with the most benign neighbours in range), and three stills are taken `--gap` seconds of play apart, each with the hand plugin's reading beside it
(skse/ArgoniaHandState: the high process's actors with their base, race, aggression and combat target, and the
activator references of the attached cells, critter spawners among them). `--read` judges three stills already taken.

Expected: the ecology build's own placements (out/newworld/plugin/ecology: the actor shards `cy*.jsonl`, the critter
shards `critters/cy*.jsonl`, `actors.json` for each actor's temper) within `--range` metres of the spot. A reading's
actor or spawner is the build's when its form id's last six digits are a shard's `fid`.

Each benign animal is judged over the three readings: attacks (its combat target is the player), flees (in combat or
hostile, and its distance to the player grows by FLEE_M or more), ignores (otherwise). The dead within range are
listed by race with their killer as the game keeps it (none for a fall or a script's kill). Exit 1 when the benign
animals within range are under half of what the build put there, when
a benign animal attacks the player, or when a critter spawner the build put in range is absent or disabled; exit 2
when the game cannot be read. `--dry` prints the expected counts and the hand calls without making them.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

from tools.game_units import UNITS_PER_M, say  # Bethesda's scale, 70 units a metre

REPO = Path(__file__).resolve().parents[2]
PLACES = REPO / "newworld" / "places"
ECOLOGY = REPO / "out" / "newworld" / "plugin" / "ecology"
HAND = Path(__file__).with_name("hand.sh")
COUNTRY_M = 600.0           # the place's country: within this of its arrival
FLEE_M = 5.0                # a fleeing animal opens the distance by this much between two readings


def floor(expected: float) -> int:
    """The fewest benign animals a reading may hold where `expected` were placed: half (an animal wanders from its
    spot, and the high process holds only the actors near the player)."""
    return math.ceil(expected / 2)


def fid6(form_id: str) -> str:
    """The last six hex digits of a reading's id ("Spike-Ox 0AF55393" or "0AF55393")."""
    return form_id.split()[-1][-6:].upper()


def placed(spot: tuple[float, float], range_m: float, eco: Path = ECOLOGY) -> tuple[dict, dict]:
    """(fid -> shard actor row with `hostile` and `flees`, fid -> critter row) the build put within range of spot."""
    reach = range_m * UNITS_PER_M
    temper = {a["name"]: a for a in json.loads((eco / "actors.json").read_text())["actors"]}
    near = lambda o: math.dist((o["x"], o["y"]), spot) <= reach

    def rows(glob):
        for f in sorted(eco.glob(glob)):
            for ln in f.read_text(encoding="utf-8").splitlines():
                if ln:
                    yield json.loads(ln)
    # a calm animal flees when its author made it Cowardly with an aggro ring (eco_authored.tsv, the writer's record of
    # each author's behaviour; an override row's ring wins), else it stands and ignores the player
    auth = {}
    if (eco / "eco_authored.tsv").exists():
        import csv
        for r in csv.DictReader((eco / "eco_authored.tsv").open(encoding="utf-8"), delimiter="\t"):
            ov = json.loads(r["override"]) if r.get("override") else {}
            ring = isinstance(ov["ring"], list) if "ring" in ov else r["aggro_radius"] == "True"
            auth[r["edid"]] = ring and ov.get("confidence", r["confidence"]) == "Cowardly"
    actors = {}
    for o in rows("cy*.jsonl"):
        if near(o):
            a = temper.get(o["actor"], {})
            flees = auth.get(f"ANW_Eco_{a.get('src', ':').split(':', 1)[1]}_{a.get('edid_suffix') or a.get('band', '')}", False)
            actors[o["fid"].upper()] = {**o, "hostile": a.get("hostile", o.get("hostile", True)), "flees": flees}
    critters = {o["fid"].upper(): o for o in rows("critters/cy*.jsonl") if near(o)}
    return actors, critters


def behaviour(tracks: list[dict | None], me: list[list[float]]) -> str:
    """attacks, flees or ignores, from one animal's three readings (None where it was not read)."""
    seen = [(t, p) for t, p in zip(tracks, me) if t]
    if any(t.get("targets_player") for t, _ in seen):
        return "attacks"
    if seen and "targets_player" not in seen[0][0] and any(t.get("combat") and t.get("hostile") for t, _ in seen) and \
            all(math.dist(t["pos"][:2], p[:2]) / UNITS_PER_M < 3 for t, p in seen[-1:]):
        return "attacks"   # a plugin without the combat target: hostile, in combat and at the player's side
    d = [math.dist(t["pos"][:2], p[:2]) / UNITS_PER_M for t, p in seen]
    if any(t.get("combat") or t.get("hostile") for t, _ in seen) and len(d) > 1 and d[-1] - d[0] >= FLEE_M:
        return "flees"
    return "ignores"


def judge(states: list[dict], actors: dict, critters: dict, range_m: float, at_least: int = 0) -> tuple[list[str], list[str]]:
    """(lines to print, faults) for three readings' states against what the build placed."""
    me = [s.get("pos") or [0, 0, 0] for s in states]
    reach = range_m * UNITS_PER_M
    by_fid = [{fid6(p["id"]): p for p in s.get("people") or [] if not p.get("dead")} for s in states]
    lines, faults = [], []
    benign_placed = [f for f, o in actors.items() if not o["hostile"]]
    in_range = [f for f in benign_placed if f in by_fid[0] and math.dist(by_fid[0][f]["pos"][:2], me[0][:2]) <= reach]
    # an animal of the place's own (not a shard's), calm by the engine's reading, counts as benign too
    others = [p for f, p in by_fid[0].items() if f not in actors and p.get("aggression", -1) == 0 and not p.get("hostile")
              and p.get("race") and "Argonian" not in p.get("race", "") and math.dist(p["pos"][:2], me[0][:2]) <= reach]
    lo = floor(len(benign_placed))
    lines.append(f"benign animals within {range_m:.0f} m: {len(in_range)} of the build's {len(benign_placed)} "
                 f"(floor {lo}), and {len(others)} calm animals of the place's own")
    if len(in_range) + len(others) < lo:
        faults.append(f"{len(in_range) + len(others)} benign animals read within {range_m:.0f} m, under the floor {lo} "
                      f"of the {len(benign_placed)} the build placed")
    calm_read = len(in_range) + len(others)
    kinds = Counter()
    for f, o in sorted(actors.items(), key=lambda kv: kv[1]["kind"]):
        tracks = [b.get(f) for b in by_fid]
        if not any(tracks):
            continue
        t = next(x for x in tracks if x)
        how = behaviour(tracks, me)
        temper = "hostile" if o["hostile"] else ("flees" if o["flees"] else "ignores")
        kinds[(o["kind"], temper, how)] += 1
        lines.append(f"  {o['kind']:22} {t.get('name') or '?'} {t['id']} base {t.get('base') or '?'} race "
                     f"{t.get('race') or '?'} aggression {t.get('aggression', '?')}: built to {temper}, read {how}"
                     f"{', in combat' if t.get('combat') else ''}")
        if not o["hostile"] and how == "attacks":
            faults.append(f"{o['kind']} {t['id']}: a benign kind attacks the player")
    # every other actor the game has loaded, the build's beyond range among them: race, distance and what it does
    for f, t in sorted(by_fid[0].items(), key=lambda kv: math.dist(kv[1]["pos"][:2], me[0][:2])):
        if f in actors and math.dist(t["pos"][:2], me[0][:2]) <= reach:
            continue
        how = behaviour([b.get(f) for b in by_fid], me)
        lines.append(f"  loaded {t.get('name') or '?'} {t['id']} race {t.get('race') or '?'} at "
                     f"{say(math.dist(t['pos'][:2], me[0][:2]))}, aggression {t.get('aggression', '?')}"
                     f"{', ' + actors[f]['kind'] + ' of the build' if f in actors else ''}: read {how}")
    dead = [p for p in states[0].get("people") or [] if p.get("dead") and math.dist(p["pos"][:2], me[0][:2]) <= reach]
    by_race = Counter(p.get("race") or p.get("name") or "?" for p in dead)
    lines.append(f"dead within {range_m:.0f} m: {sum(by_race.values())}" + "".join(f"; {n} {r}" for r, n in sorted(by_race.items())))
    for p in dead:
        lines.append(f"  dead {p.get('name') or '?'} {p['id']} ({p.get('race') or '?'}): killed by "
                     f"{p.get('killer') or ('nobody the game names' if 'killer' in p else 'unread (the hand plugin predates the killer reading)')}")
    if "spawners" not in states[0]:
        lines.append("critter spawners: the running hand plugin predates the spawner reading (rebuild ArgoniaHandState)")
    else:
        sp = {fid6(r["id"]): r for r in states[0]["spawners"]}
        got = [f for f in critters if f in sp and sp[f].get("enabled", True)]
        lines.append(f"critter spawners within {range_m:.0f} m: {len(got)} of the build's {len(critters)} present and enabled")
        for f, o in sorted(critters.items()):
            if f not in sp:
                faults.append(f"critter spawner {f} ({o['kind']}, {o['base']}) the build placed is not loaded")
            elif not sp[f].get("enabled", True):
                faults.append(f"critter spawner {f} ({o['kind']}) is disabled")
    life = calm_read + (len(got) if "spawners" in states[0] else 0)
    lines.append(f"life read: {life} ({calm_read} benign animals, {life - calm_read} critter spawners)")
    if life < at_least:
        faults.append(f"{life} calm animals and critter spawners read within {range_m:.0f} m, under Skyrim's {at_least}")
    return lines, faults


def country(arrival: tuple[float, float], range_m: float, eco: Path = ECOLOGY) -> tuple[float, float]:
    """The spot of the place's country where a reading should meet the most benign animals: the build's benign
    animal within COUNTRY_M of the arrival with the most benign animals within range of it."""
    calm = [(o["x"], o["y"]) for o in placed(arrival, COUNTRY_M, eco)[0].values() if not o["hostile"]]
    if not calm:
        return arrival
    reach = range_m * UNITS_PER_M
    return max(calm, key=lambda c: (sum(math.dist(c, d) <= reach for d in calm), -math.dist(c, arrival)))


def spot_of(place: str, spot: str | None, places: Path = PLACES, range_m: float = 80.0, eco: Path = ECOLOGY) -> tuple[float, float]:
    if spot is None or spot == "country":
        a = json.loads((places / place / "arrival.json").read_text())
        at = float(a["x"]), float(a["y"])
        return country(at, range_m, eco) if spot == "country" else at
    if "," in spot:
        x, y = spot.split(",")[:2]
        return float(x), float(y)
    from tools.ingame.look import refs
    r = refs(place, places)
    key = next((k for k in r if k == spot or k.endswith(spot)), None)
    if key is None:
        raise SystemExit(f"{place}: no reference {spot}")
    return float(r[key][0]), float(r[key][1])


def take(place: str, at: tuple[float, float], gap: int, dry: bool) -> list[Path]:
    """Three stills `gap` seconds of play apart, the first at the spot (tools.ingame.look), each with its reading."""
    x, y = at
    first = [sys.executable, "-m", "tools.ingame.look", "--label", f"wildlife-{place}", "--", place, f"{x},{y}", f"{x + 100},{y}"]
    later = lambda i: ["bash", str(HAND), f"wildlife-{place}-{i}", "-Settle", str(gap)]
    if dry:
        for c in (first, later(2), later(3)):
            print("would run: " + " ".join(c))
        return []
    out = []
    for c in (first, later(2), later(3)):
        r = subprocess.run(c, capture_output=True, text=True, cwd=REPO)
        still = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        if not still.endswith(".jpg"):
            print(r.stderr, file=sys.stderr)
            raise SystemExit(2)
        out.append(Path(still).with_suffix(".json"))
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.ingame.wildlife", description=__doc__.split("\n\n")[0])
    ap.add_argument("place")
    ap.add_argument("--spot")
    ap.add_argument("--range", type=float, default=80.0)
    ap.add_argument("--gap", type=int, default=20)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--read", nargs=3, metavar="STILL_JSON")
    ap.add_argument("--ecology", type=Path, default=ECOLOGY)
    ap.add_argument("--at-least", type=int, default=0, help="a fault when fewer calm animals and critter spawners are read in range")
    a = ap.parse_args(argv)
    at = spot_of(a.place, a.spot, range_m=a.range, eco=a.ecology)
    actors, critters = placed(at, a.range, a.ecology)
    benign = sum(not o["hostile"] for o in actors.values())
    print(f"{a.place} at {at[0]:.0f},{at[1]:.0f}: the build placed {benign} benign and {len(actors) - benign} hostile "
          f"animals and {len(critters)} critter spawners within {a.range:.0f} m (benign floor {floor(benign)})")
    files = [Path(p) for p in a.read] if a.read else take(a.place, at, a.gap, a.dry)
    if not files:
        return 0
    states = [(json.loads(f.read_text()).get("state") or {}) for f in files]
    if not all(states):
        print("no hand plugin state in a still: the game cannot be read", file=sys.stderr)
        return 2
    lines, faults = judge(states, actors, critters, a.range, a.at_least)
    print("\n".join(lines + [f"stills: {', '.join(str(f.with_suffix('.jpg')) for f in files)}"]))
    for f in faults:
        print("FAULT: " + f)
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
