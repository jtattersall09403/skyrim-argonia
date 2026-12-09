"""A place's overheard scenes: its arrival moment and its town scenes, each one small quest of the one form
(docs/design/town-character.md, "Overheard talk, arrival events and town scenes").

A place's scenes are data, kept as `newworld/story/scenes/<place id>.yaml`:

    place: jal-veesa
    scenes:
    - id: arrival                 # unique in the place
      kind: arrival               # arrival (the moment at a way in), town (two people at their work outdoors) or
                                  # hearing (a matter put to an elder inside a hall: `space`, and `start` for the one
                                  # heard on first coming in)
      near: <a key of the place's formids.json: a placed ref the trigger box stands at>
      cites: place_note:jal-veesa/arrival      # the record row the scene says: the arrival, the conflict, a news note
      lines:                      # four to six, two speakers taking turns, each a person of the place's people source
      - [<person id>, <text>]

A hearing is spoken where its two speakers' routines put them in the room `space` (a space of the place's
people.jsonl), and is started one of two ways. Without `start` it is a town scene of that room, offered at any hour
the routines have both speakers there and the player near, and after it plays it waits `HEARING_RESET_HOURS` (24 game
days) before it may play again, as Skyrim's courts are made: every court scene an Actor Dialogue quest gated only on
its speakers, never on the hour, the speakers in the hall by their own routines (Dragonsreach's nine, Understone's
fifteen, the Palace of the Kings' nine, each with a reset of 576 hours; the Blue Palace's ten). A hall's hearings are
many, so a player passing through it again hears another. With `start: first_entry` and `enter: <a key of the place's
formids.json>` it is heard the first time the player comes in, as Understone Keep's court is (Skyrim.esm: DialogueMarkarthKeepIntroCourtScene, set to its
stage 10 by the set-stage box MarkarthCourtSceneTrigger on the way in; the scene begins with that stage and its end
ends the quest): the quest runs hidden from the game's start, an `arrive` box of the quest at `enter` sets stage 10,
which plays the scene once, and the last line sets stage 20, after which nothing
moves it again (an ending would show in the journal, and an overheard scene never does).

Each other scene is built as one quest form started as Skyrim starts its town scenes (Whiterun's market and house scenes:
Story Manager quests on the Actor Dialogue event): the engine offers the event when two of its people who are loaded,
awake, idle and not in a scene stand together and are about to chat; the quest starts only when those two are the
scene's speakers, both within `REACH` of the scene's spot, inside the hours both speakers' routines put them outdoors
and awake (`hours`), and not within `RESET_HOURS` of the last time it played. Its start stage plays the scene, which begins
with the quest and stops it as it ends (its last line sets stage 20). As in every town chat scene of Skyrim.esm, each
line is one phase with one dialogue action and no completion conditions: a phase ends when its line is said, so the
scene lasts its lines' time and holds no one; a death or a fight ends it. `held` reads a built plugin and names any
scene with a phase that has completion conditions (a phase with them waits until they are true, whatever was said). Every stage is hidden: a scene is overheard, never a
journal entry. Its speakers are the place's own placed people (`actor:<id>`); the spot is a marker of the quest at
`near`.

A scene can follow the main quest (`while: {quest: <quest id>, from: <stage>, to: <stage>}`): a hall's hearing heard
only while that quest stands within those stages (its Story Manager node holds that quest's stage, as Windhelm's palace
scenes hold DialogueWindhelm's), or an overheard scene (`kind: overheard`): two people of a hostile place who talk at a
spot while the quest stands there, heard by a player who comes near unseen. As Skyrim's camp scenes are made
(dunHaltedStreamCampQST 0A409D, dunPinewatchQST 0786B9: the speakers in place, the first line waiting for the player
within `within` units, the scene ending when they fight), its quest starts at the `from` stage, holds both speakers
within a few steps of the spot from then until the `to` stage passes (the `waits` block), plays its scene when the
player comes within `within`, and leaves them to their routines when the scene has played or the quest has moved past
`to`; a fight ends the scene, so a camp that sees the player is never heard. A scene that follows a quest is built
with the quests (`build --gated`, run by `plugin.sh quests`), since the quests' plugin loads after the scenes'.

A scene whose speakers' routines never have them both awake within `REACH` of its spot (outdoors, or in a hearing's
room) at one hour could never play: `check` names it (`never`). `build` builds every scene that keeps its rules and could play, and names the rest; `check` fails on
any.

    python3 -m tools.questform.scenes check [place ...]     # every scene's rules; 0 when all pass
    python3 -m tools.questform.scenes build [--out out/questform] [place ...]   # one form per scene that follows no quest
    python3 -m tools.questform.scenes build --gated --out out/questform-nw         # one per scene that follows a quest
    python3 -m tools.questform.scenes count                 # scenes per place, by kind
    python3 -m tools.questform.scenes held out/ArgoniaScenes.esp   # built scenes a phase could hold; 0 when none
"""
from __future__ import annotations

import hashlib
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
RESET_HOURS = 24                          # game hours before a town scene may play again
HEARING_RESET_HOURS = 576                 # and a hearing (Skyrim's courts: 576, 24 game days, after each plays)
CITE = re.compile(r"^(place_note:[\w-]+/(arrival|conflict|idea|present)|person_note:[\w.-]+/(news|relationships))$")
ZONE_BASE = "033F50:Skyrim.esm"          # defaultSetStageTRIG: a first-entry hearing's box (the arrive trigger)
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
        if s.get("kind") not in ("arrival", "town", "hearing", "overheard"):
            out.append(f"{where}: kind is arrival, town, hearing or overheard")
        w = s.get("while")
        if w is not None and not (isinstance(w, dict) and str(w.get("quest", "")).startswith("quest.")
                                  and isinstance(w.get("from"), int) and isinstance(w.get("to"), int) and w["from"] <= w["to"]):
            out.append(f"{where}: while is {{quest: <quest id>, from: <stage>, to: <stage>}}")
        if s.get("kind") == "hearing" and not w:
            out += [f"{where}: {x}" for x in outcome_faults(s, ids)]
        if str(s.get("heard")) != lines_key(s):
            out.append(f"{where}: its lines have not passed the listener test as they stand (python3 -m "
                       f"tools.questform.scenes listen {place} {sid}; dialogue-write, Overheard)")
        if s.get("kind") == "overheard":
            if w is None:
                out.append(f"{where}: an overheard scene follows a quest (while)")
            if not (isinstance(s.get("within"), int) and 256 <= s["within"] <= 4096):
                out.append(f"{where}: an overheard scene's within is the player's distance in units, 256 to 4096")
        elif w is not None and s.get("kind") != "hearing":
            out.append(f"{where}: only a hearing or an overheard scene follows a quest")
        if s.get("kind") == "hearing":
            if not s.get("space"):
                out.append(f"{where}: a hearing names its room (space)")
            first = s.get("start") == "first_entry"
            if "at" in s:
                out.append(f"{where}: a hearing has no hour (at): it plays whenever its speakers are in the room")
            if s.get("start") not in (None, "first_entry"):
                out.append(f"{where}: a hearing's start is first_entry or none")
            if first and s.get("enter") not in ids:
                out.append(f"{where}: enter {s.get('enter')!r} is no placed ref of the place (formids.json)")
            elif first and s.get("space"):
                out += [f"{where}: {x}" for x in way_in_faults(place, s["space"], str(s["enter"]).removeprefix("ref:"), root)]
        if s.get("near") not in ids:
            out.append(f"{where}: near {s.get('near')!r} is no placed ref of the place (formids.json)")
        if not CITE.match(s.get("cites") or ""):
            out.append(f"{where}: cites a place's arrival, conflict or idea note, or a person's news or relationships note")
        lines = s.get("lines") or []
        if not MIN_LINES <= len(lines) <= MAX_LINES:
            out.append(f"{where}: {len(lines)} lines, not {MIN_LINES} to {MAX_LINES}")
        speakers = [ln[0] for ln in lines if ln]
        if len(set(speakers)) != 2 and not (s.get("kind") == "hearing" and len(set(speakers)) == 3):
            out.append(f"{where}: two speakers (a hearing: two or three), not {len(set(speakers))}")
        if any(a == b for a, b in zip(speakers, speakers[1:])):
            out.append(f"{where}: the speakers take turns")
        for pid in set(speakers):
            if pid not in people:
                out.append(f"{where}: {pid} is not a person of the people source")
            elif f"actor:{pid}" not in ids:
                out.append(f"{where}: {pid} has no placed ref (formids.json)")
        if any(len(ln) != 2 or not str(ln[1]).strip() for ln in lines):
            out.append(f"{where}: every line is [person id, text]")
    seen_held: dict[str, str] = {}
    for s in hearings(doc):
        if not s.get("space") or not s.get("lines"):
            continue
        for pid in brought(doc, s, root):
            if pid in seen_held:
                out.append(f"{place}/{s['id']}: {pid} is brought to the hall for {seen_held[pid]} already; one hearing a person")
            seen_held[pid] = s["id"]
    arrivals = [s for s in doc.get("scenes") or [] if s.get("kind") in ("arrival", "overheard")]
    if not arrivals:
        out.append(f"{place}: no arrival scene")
    return out


def routine_hours(person: dict, space: str = "exterior", spot=None, refs=None) -> set[int]:
    """The hours a person's routine has them awake in a space (outdoors unless another is named). A patrol stop walks
    its patrol chain, whose points are outdoors, whatever its `at` names: its hours are outdoor hours. Given the scene's
    `spot` (x, y) and the space's ref positions, a stop at a point (its `pos` or its `ref`) farther from the spot than
    `REACH` and the stop's radius is somewhere else in the space: its hours do not count."""
    out: set[int] = set()
    for r in person.get("routine") or []:
        at = r.get("at") or {}
        where = "exterior" if r.get("kind") == "patrol" else at.get("space")
        if r.get("kind") == "sleep" or where != space:
            continue
        pt = at.get("pos") or (refs or {}).get(at.get("ref"))
        if spot and pt and r.get("kind") != "patrol" and \
                ((pt[0] - spot[0]) ** 2 + (pt[1] - spot[1]) ** 2) ** 0.5 > REACH + (at.get("radius") or 0):
            continue
        out |= {(r["start"] + i) % 24 for i in range(r["hours"])}
    return out


HEARD_WITHIN = 1000   # a hearing's first line waits for the player this near its speaker: played once, it is heard
#                       whole, never out of earshot (Helstrom walk, F069: it ran its lines 1,400 units away, unheard)
ZONE_HALF = 600   # the arrive box's half width (QuestForm.cs ZoneHalf): it reaches 600 units each way from `enter`


def way_in_faults(place: str, space: str, enter: str, root: Path = REPO) -> list[str]:
    """A first-entry hearing is heard by whoever comes in: every door of its room that leads out (a load door) has
    `enter`'s arrive box over it, so a player coming in by that door, walking or by the console's coc, arrives inside it."""
    f = root / "newworld/places" / place / "spaces" / space / "refs.jsonl"
    rows = [json.loads(ln) for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip()] if f.exists() else []
    at = next((r["pos"] for r in rows if r["id"] == enter), None)
    if at is None:
        return [f"enter {enter} is not in {space}"]
    return [f"the room's way in {r['id']} at [{r['pos'][0]:.0f}, {r['pos'][1]:.0f}] is outside the arrive box at enter "
            f"[{at[0]:.0f}, {at[1]:.0f}]: a player coming in there never sets it off (enter on that door)"
            for r in rows if isinstance(r.get("door"), dict) and r["door"].get("to_space")
            and (abs(r["pos"][0] - at[0]) > ZONE_HALF or abs(r["pos"][1] - at[1]) > ZONE_HALF)]


def ref_positions(place: str, space: str, root: Path = REPO) -> dict[str, list[float]]:
    """{ref id: [x, y]} of a place's space as drafted (empty when the place has no such space)."""
    f = root / "newworld/places" / place / "spaces" / space / "refs.jsonl"
    out = {}
    if f.exists():
        for ln in f.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                r = json.loads(ln)
                if r.get("pos"):
                    out[r["id"]] = r["pos"][:2]
    return out


def shared_hours(doc: dict, s: dict, root: Path = REPO) -> set[int] | None:
    """The hours both speakers are awake within reach of the scene's spot (outdoors, or in a hearing's room); None
    when a speaker has no routine."""
    f = root / "newworld/places" / doc["place"] / "people.jsonl"
    people = {}
    if f.exists():
        for ln in f.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                p = json.loads(ln)
                people[p["id"]] = p
    space = s.get("space") or "exterior"
    refs = ref_positions(doc["place"], space, root)
    spot = refs.get(str(s.get("near") or "").removeprefix("ref:"))
    sets = []
    for pid in dict.fromkeys(ln[0] for ln in s["lines"]):
        if not (people.get(pid) or {}).get("routine"):
            return None
        sets.append(routine_hours(people[pid], space, spot, refs))
    return set.intersection(*sets)


def runs(hours: set[int]) -> list[int] | None:
    """Every run of whole hours in a day as [from, to, from, to ...] (a hearing may start in any sitting of its elder,
    morning or afternoon); a run round midnight, or one alone, as `window` gives it."""
    if not hours or len(hours) == 24 or (0 in hours and 23 in hours):
        return window(hours)
    out = []
    for h in sorted(hours):
        if out and out[-1] == h:
            out[-1] = h + 1
        else:
            out += [h, h + 1]
    return out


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
    """Every scene of the place that could never play: its speakers are never both awake near its spot at one hour."""
    out = []
    for s in doc.get("scenes") or []:
        if s.get("kind") == "overheard":   # its quest holds its speakers at the spot: no routine need bring them
            continue
        if s.get("kind") == "hearing" and not s.get("while"):   # the court brings those whose day does not
            continue
        h = shared_hours(doc, s, root)
        if h is None:
            out.append(f"{doc['place']}/{s['id']}: a speaker has no routine (people.jsonl)")
        elif not h:
            where = f"in {s['space']}" if s.get("space") else "outdoors"
            out.append(f"{doc['place']}/{s['id']}: its speakers' routines never have them both {where}, awake and near its spot")
    return out


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "", s.title())


COURT_REST_HOURS = 48   # game hours between one hearing and the next becoming due (MS12's three days to MS12b, shorter)


def hearings(doc: dict) -> list[dict]:
    """A place's hearings in the order they become due: the first-entry one first, then as the file lists them."""
    hs = [s for s in doc.get("scenes") or [] if s.get("kind") == "hearing" and not s.get("while")]
    return sorted(hs, key=lambda s: s.get("start") != "first_entry")


# the plugins every scene's items may come from: the game's and ours that the scenes plugin loads after
SCENE_ITEM_PLUGINS = ("Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm",
                      "ArgoniaNewWorld.esm", "ArgoniaNWPlaces.esp")
GRUDGE = "grudge.{loser}.{winner}"   # a number a later quest reads: 1 once the loser holds the hearing against the winner


def short(pid: str) -> str:
    return pid.split(".")[-1]


def outcome_faults(s: dict, ids: dict) -> list[str]:
    """A hearing's outcome as the owner asked: something a player can touch, told by the hall's guard and each party."""
    o = s.get("outcome")
    if not isinstance(o, dict):
        return ["a hearing has an outcome (topic, decided, effects, parties)"]
    out = []
    if not str(o.get("topic") or "").strip() or not str(o.get("decided") or "").strip():
        out.append("its outcome names the thing it was about (topic) and says what was decided (decided)")
    fx = o.get("effects") or []
    touch = [e for e in fx if isinstance(e, dict) and ("put" in e or "take" in e or "stock" in e)]
    if not touch:
        out.append("its outcome changes something a player can touch (a put, a take or a trader's stock): never a number alone")
    for e in fx:
        if not isinstance(e, dict):
            out.append(f"effect {e!r} is a put, a take, a stock change or a grudge")
        elif "stock" in e:
            if not any(k.startswith(f"cont:{e['stock']}:") for k in ids):
                out.append(f"effect {e!r}: {e['stock']} has no merchant chest (a trader-* service of the place)")
            if e.get("now") not in ("on", "off") or not (isinstance(e.get("count"), int) and e["count"] >= 1):
                out.append(f"effect {e!r}: a stock change is `now: on` or `now: off` with a count of one or more")
            item = str(e.get("item") or "")
            if not (item == "item.gold" or item.split(":", 1)[-1] in SCENE_ITEM_PLUGINS):
                out.append(f"effect {e!r}: the item is of a plugin the scenes load after ({', '.join(SCENE_ITEM_PLUGINS)}), or item.gold")
        elif "put" in e or "take" in e:
            box = e.get("into") if "put" in e else e.get("from")
            if box not in ids:
                out.append(f"effect {e!r}: its container {box!r} is no placed ref of the place (formids.json)")
            if not (isinstance(e.get("count"), int) and e["count"] >= 1):
                out.append(f"effect {e!r}: a count of one or more")
            item = str(e.get("put") or e.get("take") or "")
            if not (item.startswith("item.") or item.split(":", 1)[-1] in SCENE_ITEM_PLUGINS):
                out.append(f"effect {e!r}: the item is of a plugin the scenes load after ({', '.join(SCENE_ITEM_PLUGINS)}), or a stock word (item.gold)")
        elif "grudge" in e:
            if not (isinstance(e["grudge"], list) and len(e["grudge"]) == 2):
                out.append(f"effect {e!r}: a grudge is [loser, winner]")
        else:
            out.append(f"effect {e!r} is a put, a take, a stock change or a grudge")
    parties = o.get("parties") or []
    if len(parties) != 2 or sum(bool(p.get("won")) for p in parties) != 1:
        out.append("its outcome has two parties, one of whom won")
    said = {ln[0] for ln in s.get("lines") or []}
    for p in parties:
        if p.get("person") not in said:
            out.append(f"party {p.get('person')} says no line of the hearing")
        if not str(p.get("told") or "").strip() or not str(p.get("own") or "").strip():
            out.append(f"party {p.get('person')} has how the town tells it (told) and their own telling (own)")
    return out


def lines_key(s: dict) -> str:
    """The key of a scene's lines as said (speaker and words), stamped as `heard` once a listener has passed them."""
    return hashlib.sha256(json.dumps(s.get("lines") or [], ensure_ascii=False).encode()).hexdigest()[:12]


def known(place: str, s: dict, root: Path = REPO) -> list[str]:
    """What a player is known to know when they overhear the scene: the place they stand in, and for a scene that
    follows a quest, that quest's journal up to the scene's last stage."""
    db = root / "newworld/story/data/db/place.jsonl"
    name = next((r.get("name") for r in (json.loads(x) for x in (db.read_text().splitlines() if db.exists() else []) if x.strip())
                 if r.get("id") == place), None)
    out = [f"The player is a newcomer standing in {name or place}; they know nothing of its people or their affairs."]
    if s.get("kind") == "hearing":
        out.append("They are in the hall where the town's elders sit, and see two people bring a quarrel to an elder.")
    w = s.get("while")
    if w:
        qid = w["quest"].split(".")[-1]
        f = next(iter(sorted((root / "newworld/story/quests").rglob(f"{qid}.yaml"))), None)
        if f:
            for st in yaml.safe_load(f.read_text()).get("stages") or []:
                if isinstance(st.get("id"), int) and st["id"] <= w["to"] and st.get("journalText"):
                    out.append(f"Their journal (stage {st['id']}): {st['journalText']}")
    return out


def listen_packet(doc: dict, s: dict, root: Path = REPO) -> str:
    """A scene as a listener meets it: what they know, then each line under the name the game shows its speaker."""
    place = doc["place"]
    people = {p["id"]: p for p in json.loads((root / "newworld/sources/people" / f"{place}.json").read_text())["people"]}
    rows = people_rows(place, root)
    def shown(pid: str) -> str:
        p = people.get(pid, {})
        if (rows.get(pid) or {}).get("role") == "guard" or p.get("name") in (None, "Guard"):
            return f"{place.split('-')[0].title()} Guard"
        return p.get("name") or pid
    out = [f"## {place}/{s['id']}", "", *[f"- {k}" for k in known(place, s, root)], ""]
    out += [f"{shown(pid)}: {text}" for pid, text in s.get("lines") or []]
    return "\n".join(out) + "\n"


def stamp_heard(text: str, sid: str, key: str) -> str:
    """The scene's `heard:` line set to key (added under its `id:` where it has none), the rest of the file as it stands."""
    lines = text.split("\n")
    at = next(i for i, ln in enumerate(lines) if re.fullmatch(rf"(- |  )id: {re.escape(sid)}", ln))
    top = next(i for i in range(at, -1, -1) if lines[i].startswith("- "))
    end = next((i for i in range(at + 1, len(lines)) if lines[i].startswith("- ") or (lines[i] and not lines[i].startswith(" "))), len(lines))
    for i in range(top, end):
        if re.match(r"(- |  )heard: ", lines[i]):
            lines[i] = lines[i][:2] + f"heard: '{key}'"
            return "\n".join(lines)
    lines.insert(at + 1, f"  heard: '{key}'")   # quoted: a key of digits alone would read as a number
    return "\n".join(lines)


def people_rows(place: str, root: Path = REPO) -> dict:
    f = root / "newworld/places" / place / "people.jsonl"
    return {p["id"]: p for p in (json.loads(x) for x in (f.read_text(encoding="utf-8").splitlines() if f.exists() else []) if x.strip())}


def brought(doc: dict, s: dict, root: Path = REPO) -> list[str]:
    """A hearing's speakers the court brings to the hall for their hearing alone: those whose own day never brings them
    there; for the first-entry hearing, heard at whatever hour the player first comes in, every speaker whose day does
    not keep them there at every hour (the elder who judges it among them)."""
    people = people_rows(doc["place"], root)
    refs = ref_positions(doc["place"], s["space"], root)
    spot = refs.get(str(s.get("near") or "").removeprefix("ref:"))
    need = 24 if s.get("start") == "first_entry" else 1
    return [pid for pid in dict.fromkeys(ln[0] for ln in s["lines"])
            if len(routine_hours(people.get(pid) or {}, s["space"], spot, refs)) < need]


def court_qid(place: str) -> str:
    return f"quest.scene.{place}.court"


def court_form(doc: dict, root: Path = REPO) -> dict | None:
    """The court of a place's hall: one hearing due at a time, in order, each once in a game. At stage 10(i+1) hearing i
    is due and its speakers whose own day never brings them there wait at its spot (the `waits` block); when it has
    played (its stage 20) the court rests COURT_REST_HOURS, then the next is due, as MS12 waits its days before MS12b.
    When all have played the court rests, and the elders simply sit."""
    hs = hearings(doc)
    if not hs:
        return None
    place = doc["place"]
    ids = formids(place, root)
    key = lambda k: f"{ids[k]:06X}:{PLACES_ESP}"   # noqa: E731
    refs, stages, triggers = [], [], []
    for i, s in enumerate(hs):
        due, rest = 10 * (i + 1), 10 * (i + 1) + 5
        spot = f"spot.court.{place}.{s['id']}"
        refs.append({"id": spot, "kind": "marker", "enabled": True,
                     "placement": {"base": {"kind": "existing_base", "id": SPOT_BASE},
                                   "anchor": {"near": key(s["near"]), "rule": "surface"}}})
        for pid in brought(doc, s, root):
            refs.append({"id": f"person.court.{place}.{pid.split('.')[-1]}", "kind": "person",
                         "placement": {"existing": key(f"actor:{pid}")}, "enabled": True,
                         "waits": {"from": due, "to": due, "at": spot}})
        stages += [{"number": due, "shown": False, "ending": "none", "results": [], "journal": None},
                   {"number": rest, "shown": False, "ending": "none", "results": [], "journal": None}]
        triggers.append({"id": f"quest_stage.court.{s['id']}", "kind": "quest_stage", "quest": f"quest.scene.{place}.{s['id']}",
                         "quest_stage": 20, "prerequisite": due, "sets": rest})
        if i < len(hs) - 1:
            triggers.append({"id": f"timer.court.{s['id']}", "kind": "timer", "hours": COURT_REST_HOURS,
                             "prerequisite": rest, "sets": rest + 5})
    return {"version": 1,
            "quest": {"id": court_qid(place), "editor_id": f"ARG_SC_{slug(place)}_Court"[:60], "name": f"{place} court",
                      "kind": "minor", "start": {"by": "game", "stage": 10}},
            "stages": stages, "objectives": [], "refs": refs, "lines": [], "triggers": triggers, "must_live": []}


STOCK_NAMES = {"item.gold": "Gold", "item.lockpick": "Lockpick"}   # the stock words' items, as the game names them
_built: dict | None = None


def built_places() -> dict:
    """What the scenes read of the built places' plugin (ARGONIA_PLACES_DIR, else the main tree's): its own containers
    (name, respawn flag, the forms they hold), refs (their base), globals and levelled lists (their chance-none global),
    each by its form id in the plugin; `esp` None when there is no built plugin."""
    global _built
    if _built is None:
        import os
        import struct
        from tools.navmesh.esm import records, subrecords
        places = Path(os.environ.get("ARGONIA_PLACES_DIR") or Path(os.environ.get("ARGONIA_MAIN", "/home/ubuntu/skyrim-argonia")) / "out/places/plugin")
        esp = places / PLACES_ESP if places.is_dir() else places
        _built = {"esp": esp if esp.exists() else None, "cont": {}, "refs": {}, "glob": set(), "lvli": {}}
        if esp.exists():
            data = esp.read_bytes()[:1 << 20]
            own = sum(1 for sig, _ in subrecords(data[24:24 + struct.unpack_from("<I", data, 4)[0]]) if sig == b"MAST")
            mine = lambda fid: fid & 0xFFFFFF if fid >> 24 == own else None   # noqa: E731
            for r in records(esp, {b"CONT", b"REFR", b"GLOB", b"LVLI"}, None):
                if (fid := mine(r.fid)) is None:
                    continue
                d = list(subrecords(r.data))
                one = {s: p for s, p in d}
                if r.sig == b"CONT":
                    _built["cont"][fid] = {
                        "name": one[b"FULL"].rstrip(b"\0").decode("cp1252", "replace") if b"FULL" in one else None,
                        "respawns": bool(one.get(b"DATA", b"\0")[0] & 0x02),
                        "holds": {mine(struct.unpack_from("<I", p)[0]) for s, p in d if s == b"CNTO"} - {None}}
                elif r.sig == b"REFR" and b"NAME" in one:
                    _built["refs"][fid] = mine(struct.unpack_from("<I", one[b"NAME"])[0])
                elif r.sig == b"GLOB":
                    _built["glob"].add(fid)
                elif r.sig == b"LVLI":
                    _built["lvli"][fid] = mine(struct.unpack_from("<I", one[b"LVLG"])[0]) if b"LVLG" in one else None
    return _built


def container_name(form_key: str) -> str | None:
    """The name the game shows for a container ref of the places' plugin (its base's FULL), read from the built plugin."""
    b = built_places()
    rid = int(form_key.split(":")[0], 16) if form_key.endswith(f":{PLACES_ESP}") else None
    return (b["cont"].get(b["refs"].get(rid)) or {}).get("name")


def built_faults(doc: dict, root: Path = REPO) -> list[str]:
    """A hearing's lasting outcome proven on the built places' plugin: each put or take is on a container that never
    respawns (a restock would undo it), and each stock change is a levelled list in its trader's merchant chest under
    the chance-none global the hearing sets, so it outlasts every restock."""
    from tools.places.stock import hearing_stock
    b, place = built_places(), doc["place"]
    if b["esp"] is None:
        return [f"{place}: no built places plugin to prove the hearings' outcomes on (build the places first)"]
    ids, out = formids(place, root), []
    for s in doc["scenes"]:
        for e in (s.get("outcome") or {}).get("effects") or []:
            where = f"{place}/{s['id']}: effect {e!r}"
            if "put" in e or "take" in e:
                base = b["refs"].get(ids.get(e.get("into") if "put" in e else e.get("from")))
                if base not in b["cont"]:
                    out.append(f"{where}: its container's base is no container of the built places plugin, so it cannot be "
                               "shown never to respawn")
                elif b["cont"][base]["respawns"]:
                    out.append(f"{where}: its container respawns, so the next restock undoes it: change the trader's stock "
                               "by a `stock` effect instead")
            elif "stock" in e:
                lk, gk = hearing_stock.keys(e["stock"], e["item"])
                chests = [v for k, v in ids.items() if k.startswith(f"cont:{e['stock']}:")]
                if ids.get(gk) not in b["glob"] or b["lvli"].get(ids.get(lk), -1) != ids.get(gk):
                    out.append(f"{where}: no levelled list under its chance-none global in the built places plugin (build the place)")
                elif not any(ids[lk] in (b["cont"].get(c) or {}).get("holds", ()) for c in chests):
                    out.append(f"{where}: the trader's merchant chest does not hold its levelled list (build the place)")
    return out


def outcome_rows(s: dict, key, place: str) -> tuple[list, list]:
    """A hearing's outcome as the form's refs (each container it changes) and its stage 20 results."""
    refs, res, seen = [], [], set()
    for e in (s.get("outcome") or {}).get("effects") or []:
        if "put" in e or "take" in e:
            box = e.get("into") if "put" in e else e.get("from")
            rid = f"box.scene.{place}.{re.sub(r'[^A-Za-z0-9]+', '-', box.split(':', 1)[-1]).strip('-').lower()}"
            if rid not in seen:
                seen.add(rid)
                ref = {"id": rid, "kind": "thing", "placement": {"existing": key(box)}, "enabled": True}
                if n := container_name(key(box)):
                    ref["name"] = n
                refs.append(ref)
            res.append({"do": "put_item", "item": e["put"], "count": e["count"], "into": rid} if "put" in e
                       else {"do": "take_from", "item": e["take"], "count": e["count"], "from": rid})
        elif "stock" in e:
            from tools.places.stock import hearing_stock
            res.append({"do": "set_number", "number": key(hearing_stock.keys(e["stock"], e["item"])[1]),
                        "value": hearing_stock.AFTER[e["now"]]})
        elif "grudge" in e:
            loser, winner = e["grudge"]
            res.append({"do": "set_number", "number": GRUDGE.format(loser=short(loser).lower(), winner=short(winner).lower()), "value": 1})
    return refs, res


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
    first = s.get("start") == "first_entry"
    played = 10 if first else 0
    lines = [{"id": f"{scene}.{i + 1}", "speaker": alias[pid], "kind": "scene", "prompt": None,
              "text": str(text).strip(), "written": True, "conditions": [],
              "results": [{"do": "set_stage", "stage": 20}] if i == len(s["lines"]) - 1 else [],
              "first_stage": played, "last_stage": played, "answers": [], "scene": scene}
             for i, (pid, text) in enumerate(s["lines"])]
    edid = f"ARG_SC_{slug(place)}_{slug(sid)}"[:60]
    w = s.get("while")
    if s.get("kind") == "overheard":
        # started at the quest's `from` stage; both speakers wait at the spot until `to` passes; the first line waits
        # for the player within `within`; the last line, or the quest moving past `to`, ends it (stage 20)
        for r in refs:
            if r["kind"] == "person":
                r["waits"] = {"from": 0, "to": 0, "at": spot}
        lines[0]["player_within"] = s["within"]
        return {"version": 1,
                "quest": {"id": qid, "editor_id": edid, "name": f"{place} {sid}", "kind": "minor",
                          "start": {"by": "quest_stage", "quest": w["quest"], "quest_stage": w["from"], "stage": 0}},
                "stages": [{"number": 0, "shown": False, "ending": "none",
                            "results": [{"do": "play_scene", "scene": scene}], "journal": None},
                           {"number": 20, "shown": False, "ending": "none", "results": [], "journal": None}],
                "objectives": [], "refs": refs, "lines": lines,
                "triggers": [{"id": f"quest_stage.{qid}.past", "kind": "quest_stage", "quest": w["quest"],
                              "quest_stage": w["to"] + 1, "prerequisite": 0, "sets": 20}],
                "must_live": []}
    if s.get("kind") == "hearing":
        # heard once in a game, so heard whole: its first line waits until the player is within HEARD_WITHIN of its
        # speaker, as an overheard scene's does
        lines[0]["player_within"] = HEARD_WITHIN
    if first:
        # heard once, the first time the player comes in (Understone Keep's court): hidden from the game's start, the
        # box over the room's way in (`enter`) sets 10, which plays the scene; its last line sets 20, and the scene's end
        # stops the quest (stops), so it holds its speakers no longer: its elder judges the later hearings
        box = f"zone.scene.{place}.{sid}"
        refs = [r for r in refs if r["id"] != spot]
        refs_o, res_o = outcome_rows(s, key, place)
        refs += refs_o
        refs.append({"id": box, "kind": "marker", "enabled": True,
                     "placement": {"base": {"kind": "existing_base", "id": ZONE_BASE},
                                   "anchor": {"near": key(s["enter"]), "rule": "surface"}}})
        names = {x["item"]: STOCK_NAMES[x["item"]] for x in res_o if x.get("item") in STOCK_NAMES}
        return {"version": 1, **({"names": names} if names else {}),
                "quest": {"id": qid, "editor_id": edid, "name": f"{place} {sid}", "kind": "minor",
                          "start": {"by": "game", "stage": 0}},
                "stages": [{"number": 0, "shown": False, "ending": "none", "results": [], "journal": None},
                           {"number": 10, "shown": False, "ending": "none",
                            "results": [{"do": "play_scene", "scene": scene, "stops": True}], "journal": None},
                           {"number": 20, "shown": False, "ending": "none", "results": res_o, "journal": None}],
                "objectives": [], "refs": refs, "lines": lines,
                "triggers": [{"id": f"arrive.{box}.0-10", "kind": "arrive", "ref": box, "prerequisite": 0, "sets": 10}],
                "must_live": []}
    if s.get("kind") == "hearing" and not w:
        # one hearing due at a time, once in a game (court_form): the court's stage says it is due, and its quest is Run
        # Once; the two the Actor Dialogue event meets are those the court brought, or the first two speakers
        hs = hearings(doc)
        due = 10 * (next(i for i, x in enumerate(hs) if x["id"] == sid) + 1)
        came = brought(doc, s, root)
        pair = (came + [p for p in speakers if p not in came])[:2]
        sitting = [p for p in speakers if p not in came]
        hrs = runs(set.intersection(*[routine_hours(people_rows(place, root).get(p) or {}, s["space"],
                                                                   ref_positions(place, s["space"], root).get(str(s["near"]).removeprefix("ref:")),
                                                                   ref_positions(place, s["space"], root)) for p in sitting])) if sitting else [0, 24]
        refs_o, res_o = outcome_rows(s, key, place)
        refs += refs_o
        names = {x["item"]: STOCK_NAMES[x["item"]] for x in res_o if x.get("item") in STOCK_NAMES}
        return {"version": 1, **({"names": names} if names else {}),
                "quest": {"id": qid, "editor_id": edid, "name": f"{place} {sid}", "kind": "minor",
                          "start": {"by": "actor_dialogue", "stage": 0, "speakers": [alias[p] for p in pair],
                                    "spot": spot, "reach": REACH, "hours": hrs or [0, 24], "reset_hours": HEARING_RESET_HOURS,
                                    "once": True,
                                    "when": [{"is": "stage_is", "quest": court_qid(place), "stage": due}]}},
                "stages": [{"number": 0, "shown": False, "ending": "none",
                            "results": [{"do": "play_scene", "scene": scene}], "journal": None},
                           {"number": 20, "shown": False, "ending": "none", "results": res_o, "journal": None}],
                "objectives": [], "refs": refs, "lines": lines, "triggers": [], "must_live": []}
    return {"version": 1,
            "quest": {"id": qid, "editor_id": edid,
                      "name": f"{place} {sid}", "kind": "minor",
                      "start": {"by": "actor_dialogue", "stage": 0, "speakers": [alias[p] for p in speakers],
                                "spot": spot, "reach": REACH, "hours": window(shared_hours(doc, s, root) or set()),
                                "reset_hours": HEARING_RESET_HOURS if s.get("kind") == "hearing" else RESET_HOURS,
                                **({"when": [{"is": "stage_at_least", "quest": w["quest"], "stage": w["from"]},
                                             {"is": "stage_at_least", "quest": w["quest"], "stage": w["to"] + 1, "not": True}]}
                                   if w else {})}},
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
    # --gated: the scenes that follow a quest, built with the quests (their plugin loads after the scenes')
    gated = "--gated" in rest
    rest = [a for a in rest if a != "--gated"]
    if "--out" in rest:
        i = rest.index("--out")
        out_dir, rest = Path(rest[i + 1]), rest[:i] + rest[i + 2:]
    if cmd == "held":
        h = held(Path(rest[0]))
        for x in h:
            print(f"SCENE held: {x}: a phase has completion conditions, so it waits on them after its line")
        print(f"held: {len(h)} scenes")
        return 1 if h else 0
    if cmd == "listen":
        # listen <place> [scene...]: each scene's packet for a listener with no brief; --pass stamps the scenes as heard
        stamp = "--pass" in rest
        rest = [a for a in rest if a != "--pass"]
        place, ids = rest[0], set(rest[1:])
        f = REPO / "newworld/story/scenes" / f"{place}.yaml"
        doc = load(place)
        for sc in doc["scenes"]:
            if ids and sc["id"] not in ids:
                continue
            if stamp:
                sc["heard"] = lines_key(sc)
            else:
                print(listen_packet(doc, sc))
        if stamp:
            text = f.read_text()
            for sc in doc["scenes"]:
                if ids and sc["id"] not in ids:
                    continue
                text = stamp_heard(text, sc["id"], sc["heard"])
            f.write_text(text)
            print(f"listen: {place}: {len(ids) or len(doc['scenes'])} scenes stamped as heard")
        return 0
    pl = rest or places()
    if cmd == "count":
        for p in pl:
            ss = load(p)["scenes"]
            print(f"{p}: {sum(s['kind'] == 'arrival' for s in ss)} arrival, {sum(s['kind'] == 'town' for s in ss)} town, "
                  f"{sum(s['kind'] == 'hearing' for s in ss)} hearing")
        return 0
    bad = hard = 0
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
                     and bool(s.get("while")) == gated and (s.get("kind") in ("overheard", "hearing") or shared_hours(doc, s))]
            for s in built:
                form = form_of(doc, s)
                (out_dir / f"{form['quest']['id']}.json").write_text(json.dumps(form, indent=1, ensure_ascii=False) + "\n")
            court = None if gated else court_form(doc)
            if court:
                (out_dir / f"{court['quest']['id']}.json").write_text(json.dumps(court, indent=1, ensure_ascii=False) + "\n")
            print(f"scenes {p}: {len(built)} forms in {out_dir}; {len(doc['scenes']) - len(built)} left out")
            if any(s.get("outcome") for s in built):
                for x in built_faults(doc):
                    print(f"SCENE {x}")
                    hard += 1
        elif cmd == "check":
            bad += len(nv)
            print(f"scenes {p}: {len(doc['scenes'])} scenes, {len(f)} faults, {len(nv)} never")
    return 1 if (bad and cmd == "check") or hard else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
