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

Each scene is built as one quest form started as Skyrim starts its town scenes (Whiterun's market and house scenes:
Story Manager quests on the Actor Dialogue event): the engine offers the event when two of its people who are loaded,
awake, idle and not in a scene stand together and are about to chat; the quest starts only when those two are the
scene's speakers, both within `REACH` of the scene's spot, inside the hours both speakers' routines put them outdoors
and awake (`hours`), and not within a day of the last time it played. Its start stage plays the scene, which begins
with the quest and stops it as it ends (its last line sets stage 20). As in every town chat scene of Skyrim.esm, each
line is one phase with one dialogue action and no completion conditions: a phase ends when its line is said, so the
scene lasts its lines' time and holds no one; a death or a fight ends it. `held` reads a built plugin and names any
scene with a phase that has completion conditions (a phase with them waits until they are true, whatever was said). Every stage is hidden: a scene is overheard, never a
journal entry. Its speakers are the place's own placed people (`actor:<id>`); the spot is a marker of the quest at
`near`.

A scene whose speakers' routines never have them both outdoors and awake at one hour could never play: `check` names
it (`never`). `build` builds every scene that keeps its rules and could play, and names the rest; `check` fails on
any.

    python3 -m tools.questform.scenes check [place ...]     # every scene's rules; 0 when all pass
    python3 -m tools.questform.scenes build [--out out/questform] [place ...]   # one form per scene
    python3 -m tools.questform.scenes count                 # scenes per place, by kind
    python3 -m tools.questform.scenes held out/ArgoniaScenes.esp   # built scenes a phase could hold; 0 when none
"""
from __future__ import annotations

import json
import re
import struct
import sys
import zlib
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
SCENES = REPO / "newworld/story/scenes"
PLACES = REPO / "newworld/places"
PEOPLE = REPO / "newworld/sources/people"
PLACES_ESP = "ArgoniaNWPlaces.esp"
SPOT_BASE = "00003B:Skyrim.esm"           # XMarker: the scene's spot
REACH = 1024                              # units: how far from the spot, and from each other, the speakers may stand
RESET_HOURS = 24                          # game hours before a scene may play again (Skyrim's town scenes: 24)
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


def routine_hours(person: dict) -> set[int]:
    """The hours a person's routine has them outdoors and awake."""
    out: set[int] = set()
    for r in person.get("routine") or []:
        if r.get("kind") != "sleep" and (r.get("at") or {}).get("space") == "exterior":
            out |= {(r["start"] + i) % 24 for i in range(r["hours"])}
    return out


def shared_hours(doc: dict, s: dict, root: Path = REPO) -> set[int] | None:
    """The hours both speakers are outdoors and awake; None when a speaker has no routine."""
    f = root / "newworld/places" / doc["place"] / "people.jsonl"
    people = {}
    if f.exists():
        for ln in f.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                p = json.loads(ln)
                people[p["id"]] = p
    sets = []
    for pid in dict.fromkeys(ln[0] for ln in s["lines"]):
        if not (people.get(pid) or {}).get("routine"):
            return None
        sets.append(routine_hours(people[pid]))
    return set.intersection(*sets)


def window(hours: set[int]) -> list[int] | None:
    """The longest run of whole hours (round midnight too) as [from, to): the hours a scene may start."""
    if not hours:
        return None
    if len(hours) == 24:
        return [0, 24]
    best = None
    for h in hours:
        if (h - 1) % 24 in hours:
            continue
        n = 0
        while (h + n) % 24 in hours:
            n += 1
        if best is None or n > best[1]:
            best = (h, n)
    return [best[0], (best[0] + best[1]) % 24 or 24]


def never(doc: dict, root: Path = REPO) -> list[str]:
    """Every scene of the place that could never play: its speakers are never both outdoors and awake at one hour."""
    out = []
    for s in doc.get("scenes") or []:
        h = shared_hours(doc, s, root)
        if h is None:
            out.append(f"{doc['place']}/{s['id']}: a speaker has no routine (people.jsonl)")
        elif not h:
            out.append(f"{doc['place']}/{s['id']}: its speakers' routines never have them both outdoors and awake")
    return out


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "", s.title())


def form_of(doc: dict, s: dict, root: Path = REPO) -> dict:
    place, sid = doc["place"], s["id"]
    ids = formids(place, root)
    key = lambda k: f"{ids[k]:06X}:{PLACES_ESP}"   # noqa: E731
    qid = f"quest.scene.{place}.{sid}"
    scene = f"scene.{place}.{sid}"
    spot = f"spot.scene.{place}.{sid}"
    speakers = list(dict.fromkeys(ln[0] for ln in s["lines"]))
    alias = {pid: f"person.scene.{place}.{pid.split('.')[-1]}" for pid in speakers}
    refs = [{"id": alias[pid], "kind": "person", "placement": {"existing": key(f"actor:{pid}")}, "enabled": True}
            for pid in speakers]
    refs.append({"id": spot, "kind": "marker", "enabled": True,
                 "placement": {"base": {"kind": "existing_base", "id": SPOT_BASE},
                               "anchor": {"near": key(s["near"]), "rule": "surface"}}})
    lines = [{"id": f"{scene}.{i + 1}", "speaker": alias[pid], "kind": "scene", "prompt": None,
              "text": str(text).strip(), "written": True, "conditions": [],
              "results": [{"do": "set_stage", "stage": 20}] if i == len(s["lines"]) - 1 else [],
              "first_stage": 0, "last_stage": 0, "answers": [], "scene": scene}
             for i, (pid, text) in enumerate(s["lines"])]
    return {"version": 1,
            "quest": {"id": qid, "editor_id": f"ARG_SC_{slug(place)}_{slug(sid)}"[:60],
                      "name": f"{place} {sid}", "kind": "minor",
                      "start": {"by": "actor_dialogue", "stage": 0, "speakers": [alias[p] for p in speakers],
                                "spot": spot, "reach": REACH, "hours": window(shared_hours(doc, s, root) or set()),
                                "reset_hours": RESET_HOURS}},
            "stages": [{"number": 0, "shown": False, "ending": "none",
                        "results": [{"do": "play_scene", "scene": scene}], "journal": None},
                       {"number": 20, "shown": False, "ending": "none", "results": [], "journal": None}],
            "objectives": [], "refs": refs, "lines": lines, "triggers": [], "must_live": []}


def held(esp: Path) -> list[str]:
    """The editor ids of the built plugin's scenes with a phase that has completion conditions (CTDA after a phase's
    NEXT, between its two HNAM markers)."""
    d, out = Path(esp).read_bytes(), []

    def walk(off: int, end: int):
        while off < end:
            tag, size = d[off:off + 4], struct.unpack_from("<I", d, off + 4)[0]
            if tag == b"GRUP":
                yield from walk(off + 24, off + size)
                off += size
                continue
            if tag == b"SCEN":
                body = d[off + 24:off + 24 + size]
                yield zlib.decompress(body[4:]) if struct.unpack_from("<I", d, off + 8)[0] & 0x40000 else body
            off += 24 + size

    for body in walk(0, len(d)):
        o, edid, inside, after_next, bad = 0, "", False, False, False
        while o < len(body):
            t, n = body[o:o + 4], struct.unpack_from("<H", body, o + 4)[0]
            v = body[o + 6:o + 6 + n]
            if t == b"EDID":
                edid = v.rstrip(b"\0").decode()
            elif t == b"HNAM":
                inside, after_next = not inside, False
            elif t == b"NEXT" and inside:
                after_next = True
            elif t == b"CTDA" and inside and after_next:
                bad = True
            elif t == b"ALID" and not inside:
                break
            o += 6 + n
        if bad:
            out.append(edid)
    return out


def places(root: Path = REPO) -> list[str]:
    return sorted(p.stem for p in (root / "newworld/story/scenes").glob("*.yaml"))


def main(argv: list[str]) -> int:
    cmd, rest = (argv[0], argv[1:]) if argv else ("check", [])
    out_dir = Path("out/questform")
    if "--out" in rest:
        i = rest.index("--out")
        out_dir, rest = Path(rest[i + 1]), rest[:i] + rest[i + 2:]
    if cmd == "held":
        h = held(Path(rest[0]))
        for x in h:
            print(f"SCENE held: {x}: a phase has completion conditions, so it waits on them after its line")
        print(f"held: {len(h)} scenes")
        return 1 if h else 0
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
        nv = never(doc)
        for x in nv:
            print(f"SCENE never: {x}")
        if cmd == "build":
            # each scene that keeps its rules is built; a faulty one is named above and left out with the never ones
            out_dir.mkdir(parents=True, exist_ok=True)
            built = [s for s in doc["scenes"] if not any(x.startswith(f"{p}/{s.get('id')}:") for x in f)
                     and shared_hours(doc, s)]
            for s in built:
                form = form_of(doc, s)
                (out_dir / f"{form['quest']['id']}.json").write_text(json.dumps(form, indent=1, ensure_ascii=False) + "\n")
            print(f"scenes {p}: {len(built)} forms in {out_dir}; {len(doc['scenes']) - len(built)} left out")
        elif cmd == "check":
            bad += len(nv)
            print(f"scenes {p}: {len(doc['scenes'])} scenes, {len(f)} faults, {len(nv)} never")
    return 1 if bad and cmd == "check" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
