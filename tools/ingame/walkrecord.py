"""The live record of a walk session: what is checked, in what order, how far it got, and how to carry on.

The record is one file on the build VM (~/.argonia/state/walk-session/record.json), rewritten whole after every step
(written to a temporary file, flushed to disk, renamed over the old one, the folder flushed), so a crash of anything
(the game, the play machine, the stream, the walker's session, the build VM) leaves the last step's record whole. It
holds the session's steps in order (each card of the one list; each quest as its stages, in stage order), each step's
state (todo, in hand, seen, reopened, not judgeable), its stills and the walker's words, where the walker last stood,
the game saves made and the film's part in hand. A step is recorded done only after its stills are on the build VM
and its verdict is written in its own ledger; a verdict written twice is written once (judging is idempotent), so a
step cut off between its ledger and the record is simply judged again on resume.

`next_text` says in plain words what to do next, so a new walker, or the same one after a compaction, carries on from
the record alone. Nothing judged is done again; no run is required to go through the whole list at once.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
HOME = Path(os.environ.get("WALK_SESSION_DIR", STATE / "walk-session"))
OPEN = ("todo", "in hand")
DONE = ("seen", "reopened", "not judgeable")


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def crash(point: str) -> None:
    """Tests kill the tool at a named point (WALK_CRASH_AT), as a crash would."""
    if os.environ.get("WALK_CRASH_AT") == point:
        os._exit(9)


def path(home: Path | None = None) -> Path:
    return (home or HOME) / "record.json"


def write(rec: dict, home: Path | None = None) -> None:
    """The whole record, atomically and on disk before this returns."""
    p = path(home)
    p.parent.mkdir(parents=True, exist_ok=True)
    rec["updated"] = now()
    tmp = p.with_suffix(".tmp")
    with tmp.open("w") as f:
        f.write(json.dumps(rec, indent=1))
        f.flush()
        os.fsync(f.fileno())
    crash("after-tmp")
    os.replace(tmp, p)
    fd = os.open(p.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def read(home: Path | None = None) -> dict | None:
    p = path(home)
    return json.loads(p.read_text()) if p.exists() else None


# --- the steps ------------------------------------------------------------------------------------------------------

def quest_stages(code: str, forms: Path) -> tuple[str | None, list[dict]]:
    """A quest's editor id and its stages in order ({number, journal}), from its built form."""
    f = next((p for p in sorted(forms.glob("*.json")) if p.stem.lower().endswith(f".{code.lower()}")), None)
    if f is None:
        return None, []
    d = json.loads(f.read_text())
    return d["quest"].get("editor_id"), [{"number": s["number"], "journal": (s.get("journal") or "")[:200]}
                                         for s in sorted(d.get("stages") or [], key=lambda s: s["number"])]


def steps_of(cards: list[dict], forms: Path) -> list[dict]:
    """The session's steps: each card one step, each quest one step a stage, in stage order, from its start state."""
    out = []
    for c in cards:
        base = {k: c.get(k) for k in ("card", "kind", "place", "quest", "title", "look", "stand", "fresh")}
        if c.get("kind") == "quest" and c.get("quest"):
            edid, stages = quest_stages(c["quest"], forms)
            for n, s in enumerate(stages):
                reach = [f"python3 -m tools.questform.startstate {c['quest']}   # on a new game: the console lines that start it"]
                if n and edid:
                    reach.append(f"setstage {edid} {stages[n - 1]['number']}   # the stage before this one, then play on")
                out.append({**base, "stage": s["number"], "last_stage": n == len(stages) - 1,
                            "look": f"stage {s['number']}: {s['journal']}", "reach": reach})
            if not stages:
                out.append({**base, "stage": None, "last_stage": True, "reach": base["stand"] or []})
        else:
            out.append({**base, "stage": None, "reach": base["stand"] or []})
    for n, s in enumerate(out, 1):
        s.update(n=n, state="todo", stills=[], words="", at=None)
    return out


def new(session: str, cards: list[dict], forms: Path, machine: str | None, home: Path | None = None) -> dict:
    """A session's record, frozen from the one list at its start; refused while another is open."""
    old = read(home)
    if old and any(s["state"] in OPEN for s in old["steps"]):
        raise SystemExit(f"walk record: session {old['session']} is still open ({count(old)}); "
                         f"carry it on with `python3 -m tools.ingame.walklist resume`")
    rec = {"session": session, "started": now(), "machine": machine, "steps": steps_of(cards, forms),
           "where": {}, "saves": [], "film": {}, "events": []}
    write(rec, home)
    return rec


def live(rec: dict | None) -> bool:
    """A session is live while its record has a step not yet judged: the walk is not over (it may be paused)."""
    return bool(rec) and any(s["state"] in OPEN for s in rec.get("steps") or [])


def card_states(rec: dict | None, alias: dict[str, str] | None = None) -> dict[str, str]:
    """Each card of a live session as the record has it now, the one truth the board reads while the walk runs:
    `in hand` (being checked), `todo`, `seen` (every step of it seen), `reopened` (any step reopened), `not judgeable`.
    A quest's stages make one card: reopened if any stage was, in hand if any is, seen only when all are. `alias`: a
    walk row that is a check of another card counts as that card (projection.row_parent)."""
    out: dict[str, list[str]] = {}
    for s in (rec or {}).get("steps") or []:
        out.setdefault((alias or {}).get(s["card"], s["card"]), []).append(s["state"])
    def one(states: list[str]) -> str:
        for k in ("reopened", "in hand"):
            if k in states:
                return k
        if all(x == "seen" for x in states):
            return "seen"
        if "not judgeable" in states and all(x in DONE for x in states):
            return "not judgeable"
        return "todo"
    return {c: one(v) for c, v in out.items()}


def count(rec: dict) -> str:
    done = sum(s["state"] in DONE for s in rec["steps"])
    return f"{done} of {len(rec['steps'])} steps judged"


def step_of(rec: dict, card: str, stage=None) -> dict:
    hits = [s for s in rec["steps"] if s["card"] == card and (stage is None or s["stage"] == stage)]
    if not hits:
        raise SystemExit(f"walk record: no step {card}{'' if stage is None else ' stage ' + str(stage)} in the session")
    open_ = [s for s in hits if s["state"] in OPEN]
    return (open_ or hits)[0]


def first_open(rec: dict) -> dict | None:
    """The first step not judged: the step in hand first, else the first not reached; a quest's stages in order."""
    hand = [s for s in rec["steps"] if s["state"] == "in hand"]
    return hand[0] if hand else next((s for s in rec["steps"] if s["state"] == "todo"), None)


def quest_order_ok(rec: dict, step: dict) -> str | None:
    """Why a quest stage cannot be judged yet: an earlier stage of its quest is not judged."""
    if step.get("stage") is None:
        return None
    before = [s for s in rec["steps"] if s["card"] == step["card"] and s["stage"] is not None
              and s["stage"] < step["stage"] and s["state"] in OPEN]
    return f"stage {before[0]['stage']} of {step['card']} is not judged yet: a quest is checked in its stage order" \
        if before else None


def mark(rec: dict, step: dict, state: str, home: Path | None = None, **extra) -> dict:
    step["state"] = state
    step["at"] = now()
    for k, v in extra.items():
        if k == "stills":
            step["stills"] = list(dict.fromkeys([*step["stills"], *v]))
        elif v is not None:
            step[k] = v
    rec["events"] = (rec.get("events") or [])[-200:] + [{"at": step["at"], "n": step["n"], "card": step["card"],
                                                          "stage": step.get("stage"), "state": state}]
    write(rec, home)
    return step


def stand_at(rec: dict, where: dict, home: Path | None = None) -> None:
    rec["where"] = {**where, "at": now()}
    write(rec, home)


def saved(rec: dict, name: str, after: dict | None, home: Path | None = None) -> None:
    rec["saves"].append({"name": name, "at": now(), "after_step": after and after["n"],
                         "place": after and after.get("place"), "quest": after and after.get("quest"),
                         "stage": after and after.get("stage")})
    write(rec, home)


def next_text(rec: dict) -> str:
    """What to do next, in plain words, from the record alone."""
    s = first_open(rec)
    head = f"Session {rec['session']}: {count(rec)}."
    if s is None:
        return head + " Every step is judged: stop the film (walkfilm stop) and hand back."
    lines = [head, f"Next: step {s['n']}, {s['card']}" + (f", stage {s['stage']}" if s.get("stage") is not None else "")
             + f" ({'in hand: it was begun and not judged; look again' if s['state'] == 'in hand' else 'not reached'}).",
             f"Look for: {(s.get('look') or '')[:300]}"]
    w = rec.get("where") or {}
    if w:
        lines.append(f"Last stood: {w.get('place') or '?'}, cell {w.get('cell') or '?'}, still {w.get('still') or '?'}.")
    if s.get("reach"):
        lines.append("Get there by console (then walk the last steps):")
        lines += [f"  {r}" for r in s["reach"]]
    sv = [x for x in rec.get("saves") or [] if (x.get("after_step") or 0) <= s["n"] and
          ((x.get("quest") and x["quest"] == s.get("quest")) or (not s.get("quest") and x.get("place") == s.get("place")))]
    if sv:
        lines.append(f"Or, faster, load the save {sv[-1]['name']} (console: load {sv[-1]['name']}), made on arriving at "
                     f"step {sv[-1]['after_step']}; a save loaded may refuse later saves, so the console way is the sure one.")
    lines.append(f"Then: walklist begin {s['card']}" + (f" --stage {s['stage']}" if s.get("stage") is not None else "")
                 + ", look, and judge it (walklist seen|reopen ... --still N).")
    return "\n".join(lines)
