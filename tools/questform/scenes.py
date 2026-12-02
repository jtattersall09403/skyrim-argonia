"""A place's overheard scenes: its arrival moment and its town scenes, each one small quest of the one form
(docs/design/town-character.md, "Overheard talk, arrival events and town scenes").

A place's scenes are data, kept as `newworld/story/scenes/<place id>.yaml`:

    place: jal-veesa
    scenes:
    - id: arrival                 # unique in the place
      kind: arrival               # arrival (the moment at a way in) or town (a scene between two people at their work)
      near: <a key of the place's formids.json: a placed ref the trigger box stands at>
      cites: place_note:jal-veesa/arrival      # the record row the scene says: the arrival, the conflict, a news note
      lines:                      # four to six, two speakers taking turns, each a person of the place's people source
      - [<person id>, <text>]

Each scene is built as one quest form: it runs from a new game, waits at stage 0, and the player entering a trigger box
at `near` (the arrival block, `arrive`; blocks.md station 23) moves it to stage 10, which plays the scene (the scene
block, `play_scene`; station 29); the last line sets stage 20, its ending. Every stage is hidden: a scene is overheard,
never a journal entry. Its speakers are the place's own placed people (`actor:<id>`), so nothing is added to the world
but the box.

    python3 -m tools.questform.scenes check [place ...]     # every scene's rules; 0 when all pass
    python3 -m tools.questform.scenes build [--out out/questform] [place ...]   # one form per scene
    python3 -m tools.questform.scenes count                 # scenes per place, by kind
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
SCENES = REPO / "newworld/story/scenes"
PLACES = REPO / "newworld/places"
PEOPLE = REPO / "newworld/sources/people"
PLACES_ESP = "ArgoniaNWPlaces.esp"
ZONE_BASE = "033F50:Skyrim.esm"           # defaultSetStageTRIG, as the arrival block's box
CITE = re.compile(r"^(place_note:[\w-]+/(arrival|conflict|idea)|person_note:[\w.-]+/(news|relationships))$")
MIN_LINES, MAX_LINES = 4, 6


def load(place: str, root: Path = REPO) -> dict:
    return yaml.safe_load((root / "newworld/story/scenes" / f"{place}.yaml").read_text(encoding="utf-8"))


def formids(place: str, root: Path = REPO) -> dict[str, int]:
    ids: dict[str, int] = {}
    for f in sorted((root / "newworld/places" / place).glob("formids*.json")):
        ids |= json.loads(f.read_text())
    return ids


def faults(doc: dict, root: Path = REPO) -> list[str]:
    """Every broken rule of a place's scenes."""
    place = doc["place"]
    people = {p["id"]: p for p in json.loads((root / "newworld/sources/people" / f"{place}.json").read_text())["people"]}
    ids = formids(place, root)
    out, seen = [], set()
    for s in doc.get("scenes") or []:
        sid = s.get("id")
        where = f"{place}/{sid}"
        if not sid or sid in seen:
            out.append(f"{where}: no id, or an id used twice")
        seen.add(sid)
        if s.get("kind") not in ("arrival", "town"):
            out.append(f"{where}: kind is arrival or town")
        if s.get("near") not in ids:
            out.append(f"{where}: near {s.get('near')!r} is no placed ref of the place (formids.json)")
        if not CITE.match(s.get("cites") or ""):
            out.append(f"{where}: cites a place's arrival, conflict or idea note, or a person's news or relationships note")
        lines = s.get("lines") or []
        if not MIN_LINES <= len(lines) <= MAX_LINES:
            out.append(f"{where}: {len(lines)} lines, not {MIN_LINES} to {MAX_LINES}")
        speakers = [ln[0] for ln in lines if ln]
        if len(set(speakers)) != 2:
            out.append(f"{where}: two speakers, not {len(set(speakers))}")
        if any(a == b for a, b in zip(speakers, speakers[1:])):
            out.append(f"{where}: the speakers take turns")
        for pid in set(speakers):
            if pid not in people:
                out.append(f"{where}: {pid} is not a person of the people source")
            elif f"actor:{pid}" not in ids:
                out.append(f"{where}: {pid} has no placed ref (formids.json)")
        if any(len(ln) != 2 or not str(ln[1]).strip() for ln in lines):
            out.append(f"{where}: every line is [person id, text]")
    arrivals = [s for s in doc.get("scenes") or [] if s.get("kind") == "arrival"]
    if not arrivals:
        out.append(f"{place}: no arrival scene")
    return out


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "", s.title())


def form_of(doc: dict, s: dict, root: Path = REPO) -> dict:
    place, sid = doc["place"], s["id"]
    ids = formids(place, root)
    key = lambda k: f"{ids[k]:06X}:{PLACES_ESP}"   # noqa: E731
    qid = f"quest.scene.{place}.{sid}"
    scene = f"scene.{place}.{sid}"
    zone = f"zone.scene.{place}.{sid}"
    speakers = list(dict.fromkeys(ln[0] for ln in s["lines"]))
    alias = {pid: f"person.scene.{place}.{pid.split('.')[-1]}" for pid in speakers}
    refs = [{"id": alias[pid], "kind": "person", "placement": {"existing": key(f"actor:{pid}")}, "enabled": True}
            for pid in speakers]
    refs.append({"id": zone, "kind": "marker", "enabled": True,
                 "placement": {"base": {"kind": "existing_base", "id": ZONE_BASE},
                               "anchor": {"near": key(s["near"]), "rule": "surface"}}})
    lines = []
    for i, (pid, text) in enumerate(s["lines"]):
        last = i == len(s["lines"]) - 1
        lines.append({"id": f"{scene}.{i + 1}", "speaker": alias[pid], "kind": "scene", "prompt": None,
                      "text": str(text).strip(), "written": True, "conditions": [],
                      "results": [{"do": "set_stage", "stage": 20}] if last else [],
                      "first_stage": 10, "last_stage": 10, "answers": [], "scene": scene})
    return {"version": 1,
            "quest": {"id": qid, "editor_id": f"ARG_SC_{slug(place)}_{slug(sid)}"[:60],
                      "name": f"{place} {sid}", "kind": "minor", "start": {"by": "game", "stage": 0}},
            "stages": [{"number": 0, "shown": False, "ending": "none", "results": [], "journal": None},
                       {"number": 10, "shown": False, "ending": "none",
                        "results": [{"do": "play_scene", "scene": scene}], "journal": None},
                       {"number": 20, "shown": False, "ending": "none", "results": [], "journal": None}],
            "objectives": [], "refs": refs, "lines": lines,
            "triggers": [{"id": f"arrive.{zone}.0-10", "kind": "arrive", "ref": zone, "prerequisite": 0, "sets": 10}],
            "must_live": []}


def places(root: Path = REPO) -> list[str]:
    return sorted(p.stem for p in (root / "newworld/story/scenes").glob("*.yaml"))


def main(argv: list[str]) -> int:
    cmd, rest = (argv[0], argv[1:]) if argv else ("check", [])
    out_dir = Path("out/questform")
    if "--out" in rest:
        i = rest.index("--out")
        out_dir, rest = Path(rest[i + 1]), rest[:i] + rest[i + 2:]
    pl = rest or places()
    if cmd == "count":
        for p in pl:
            ss = load(p)["scenes"]
            print(f"{p}: {sum(s['kind'] == 'arrival' for s in ss)} arrival, {sum(s['kind'] == 'town' for s in ss)} town")
        return 0
    bad = 0
    for p in pl:
        doc = load(p)
        f = faults(doc)
        for x in f:
            print(f"SCENE {x}")
        bad += len(f)
        if cmd == "build" and not f:
            out_dir.mkdir(parents=True, exist_ok=True)
            for s in doc["scenes"]:
                form = form_of(doc, s)
                (out_dir / f"{form['quest']['id']}.json").write_text(json.dumps(form, indent=1, ensure_ascii=False) + "\n")
            print(f"scenes {p}: {len(doc['scenes'])} forms in {out_dir}")
        elif cmd == "check":
            print(f"scenes {p}: {len(doc['scenes'])} scenes, {len(f)} faults")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
