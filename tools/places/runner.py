"""Whether a drafted place shows who runs it as its design's call says (place-design, "Who runs it").

Who runs a place, and how much it shows, is the drafter's call, made case by case from the records and written with
its reason in `newworld/places/<place>/runner.json`:

    {"call": "nobody" | "culture" | "one" | "several",
     "how_strongly": "none" | "light" | "full",
     "why": "<the reason, from the records: a sentence or more>",
     "shows": [{"way": "members", "faction": "<body>", "count": n},
               {"way": "guards", "faction": "<body>"},
               {"way": "talk", "faction": "<body>", "speakers": n},
               {"way": "hall", "faction": "<body>", "spaces": ["<space id>", ...]},
               {"way": "banner", "faction": "<body>"},
               {"way": "hooks", "faction": "<body>"}]}

`call`: nobody runs it; a tribe or people whose feel is cultural, not a faction's marks; one body; several by area.
`shows` is what the drafter says follows from the call, and only that is checked; a call of nobody or culture, or a
light one, may show nothing. Every body a show names is one of the record's influences
(newworld/story/data/db/place_influence.jsonl, place-research).

    python -m tools.places runner <place>     one drafted place: its call, what it shows, its faults
    python -m tools.places runner --all       every drafted place

What each show asks:
  members  at least `count` living people of the place's people source list the body in `factions`;
  guards   what the place's guards say (the `_guard` pool and their own lines) names the body;
  talk     at least `speakers` people with lines of their own speak of the body;
  hall     each space is one of the place's rooms;
  banner   judged by the owners check (`python -m tools.places owners <place>`);
  hooks    the record's `the_state` hooks, or a built place's `present` note, names the body.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "newworld" / "story" / "data" / "db"
PEOPLE = ROOT / "newworld" / "sources" / "people"
TALK = ROOT / "newworld" / "story" / "talk"
PLACES = ROOT / "newworld" / "places"

CALLS = ("nobody", "culture", "one", "several")
STRENGTHS = ("none", "light", "full")
WAYS = ("members", "guards", "talk", "hall", "banner", "hooks")
WHY_WORDS = 6
STOP = {"the", "of", "and", "a", "an", "its", "their", "his", "her"}


def jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def words(body: str, place_name: str = "") -> list[str]:
    """The words that name a body in a record or a line: its name without the articles and the place's own name."""
    own = {w.lower() for w in re.findall(r"[\w'-]+", place_name)}
    return [w for w in re.findall(r"[\w'-]+", body.lower()) if w not in STOP and w not in own] or [body.lower()]


def names(text: str, ws: list[str]) -> bool:
    return any(re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", text.lower()) for w in ws)


def talk_lines(place_id: str, talk: Path = TALK) -> dict[str, str]:
    """Each file of the place's talk store by its stem: a person's id, or a pool (`_guard`, `_place`, ...)."""
    d = talk / place_id
    return {f.stem: f.read_text() for f in sorted(d.glob("*.tsv"))} if d.is_dir() else {}


def load_call(place_id: str, places: Path = PLACES) -> dict | None:
    """The place's call; a variant draft of a place shares its place's."""
    from tools.places import variant
    for pid in dict.fromkeys((place_id, variant.record_id(place_id))):
        p = places / pid / "runner.json"
        if p.exists():
            return json.loads(p.read_text())
    return None


def faults(place_id: str, places: Path = PLACES, db: Path = DB, people_dir: Path = PEOPLE,
           talk: Path = TALK) -> tuple[list[str], list[str]]:
    """(faults, what the place shows) for one drafted place."""
    from tools.places import variant
    rid = variant.record_id(place_id)
    call = load_call(place_id, places)
    if call is None:
        return [f"{place_id}: the design's call on who runs it is not recorded: write runner.json by the skill "
                f"place-design (Who runs it; 'nobody' is a call)"], []
    bad: list[str] = []
    if call.get("call") not in CALLS:
        bad.append(f"{place_id}: runner.json call {call.get('call')!r} is not one of {CALLS}")
    if call.get("how_strongly") not in STRENGTHS:
        bad.append(f"{place_id}: runner.json how_strongly {call.get('how_strongly')!r} is not one of {STRENGTHS}")
    if len(str(call.get("why") or "").split()) < WHY_WORDS:
        bad.append(f"{place_id}: runner.json gives no reason of a sentence or more (why)")
    infl = [r for r in jsonl(db / "place_influence.jsonl") if r["place_id"] == rid]
    bodies = {r["faction"] for r in infl}
    pr = next((r for r in jsonl(db / "place.jsonl") if r["id"] == rid), {})
    pname = pr.get("name") or ""
    shown = [f"call: {call.get('call')}, {call.get('how_strongly')}: {call.get('why')}"]
    shown += [f"record: {r['role']} {r['faction']}" for r in infl]
    src = people_dir / f"{place_id}.json"
    folk = [p for p in (json.loads(src.read_text())["people"] if src.exists() else [])
            if p.get("status", "alive") == "alive"]
    lines = talk_lines(place_id, talk)
    for s in call.get("shows") or []:
        way, body = s.get("way"), s.get("faction") or ""
        if way not in WAYS:
            bad.append(f"{place_id}: a show's way {way!r} is not one of {WAYS}")
            continue
        if body not in bodies:
            bad.append(f"{place_id}: {way} of {body!r}: not one of the record's influences ({sorted(bodies) or 'none'}): "
                       f"record it by the skill place-research first")
            continue
        ws = words(body, pname)
        if way == "members":
            got = [p["name"] for p in folk
                   if any((f.get("faction") or "") == body for f in p.get("factions") or [])]
            shown.append(f"members of {body}: {len(got)} of {s.get('count')}" + (f" ({', '.join(got)})" if got else ""))
            if len(got) < int(s.get("count") or 0):
                bad.append(f"{place_id}: {body} has {len(got)} members among the people (`factions`), the call says "
                           f"{s.get('count')}: by the skill place-people (Members of who runs it)")
        elif way == "guards":
            gtext = lines.get("_guard", "") + "".join(lines.get(p["id"], "") for p in folk if p.get("role") == "guard")
            shown.append(f"guards name {body}: {'yes' if names(gtext, ws) else 'no'}")
            if not names(gtext, ws):
                bad.append(f"{place_id}: its guards never say they answer to {body}: the `_guard` pool by the skill "
                           f"talk-write (rule 10)")
        elif way == "talk":
            own = [k for k, v in lines.items() if not k.startswith("_") and names(v, ws)]
            shown.append(f"people who speak of {body}: {len(own)} of {s.get('speakers')}")
            if len(own) < int(s.get("speakers") or 0):
                bad.append(f"{place_id}: {len(own)} people speak of {body}, the call says {s.get('speakers')}: each in "
                           f"their own stance, by the skill talk-write (rule 10)")
        elif way == "hall":
            miss = [sp for sp in s.get("spaces") or [] if not (places / place_id / "spaces" / sp).is_dir()]
            shown.append(f"hall of {body}: {' '.join(s.get('spaces') or [])}")
            if miss or not s.get("spaces"):
                bad.append(f"{place_id}: hall of {body}: no such room {miss or '(none named)'}")
        elif way == "hooks":
            hooks = " ".join([r["text"] for r in jsonl(db / "place_note.jsonl")
                              if r["place_id"] == rid and r["aspect_id"] == "present"]
                             + [r.get("hooks") or "" for r in jsonl(db / "place_state.jsonl") if r["place_id"] == rid])
            shown.append(f"hooks name {body}: {'yes' if names(hooks, ws) else 'no'}")
            if not names(hooks, ws):
                bad.append(f"{place_id}: its record's hooks never name {body}: by the skill place-story (Hooks of who "
                           f"runs it)")
        else:
            shown.append(f"banner of {body}: the owners check judges it")
    return bad, shown


def drafted(places: Path = PLACES) -> list[str]:
    return sorted(p.name for p in places.iterdir() if (p / "place.json").exists())


def main(argv: list[str]) -> int:
    ids = drafted() if argv[:1] == ["--all"] else argv[:1]
    if not ids:
        print(__doc__)
        return 2
    n = 0
    for pid in ids:
        bad, shown = faults(pid)
        print(f"{pid}: {'ok' if not bad else f'{len(bad)} faults'}")
        for s in shown:
            print(f"  shows  {s}")
        for b in bad:
            print(f"  FAULT  {b}")
        n += len(bad)
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
