#!/usr/bin/env python3
"""The play machine's walk queue: who walks next, what walk, which game files it needs, and about how long.

One file (~/.argonia/state/walk-queue.json), read and written only by this tool, shared by the lead and every lane.
The machine is never idle while a walk is owed: when a walker finishes it runs `done`, which marks its walk done and
names who is next and the game files that walk needs, so no walker waits on the lead's turn to be told.

  walk_queue.py add --who LANE --walk "what is walked" --build KEY|"proof plugin X"|any --minutes N [--source S]
                    [--places P ...]   # places on the route whose owed in-game checks ride along
  walk_queue.py next          # the walk at the head starts: marked walking, printed
  walk_queue.py done [ID]     # the walking walk (or ID) is done; prints who is next and which game files it needs
  walk_queue.py list          # the queue, in order, with the minutes owed
  walk_queue.py drop ID       # a walk no longer owed
  walk_queue.py need          # the commit of main the walk now due needs on the play machine (its game files), if any

The game files a walk needs is "any", "proof plugin X", or a commit of main ("main at or after <commit>"): the update
of the play machine copies a ready version holding that commit, or says it is not ready. `add --first` puts a walk
at the head (the proving-ground stations a builder change sends back to a walk).

The minutes are measured from the places' time logs (median of a place's walk passes), never guessed; the source
says where each number came from. A seal is made when a walk that needs new game files reaches the head of the queue,
not after each landing (docs/design/process-history.md).
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import sys
import time
from contextlib import contextmanager
from pathlib import Path

QUEUE = Path(os.environ.get("WALK_QUEUE", Path.home() / ".argonia" / "state" / "walk-queue.json"))
# every walk's start and end, appended, so the play machine's walking time and its idle gaps are measured
LOG = QUEUE.with_name(QUEUE.stem + "-log.jsonl")


def _log(event: str, w: dict) -> None:
    with LOG.open("a") as fh:
        fh.write(json.dumps({"at": round(time.time()), "event": event, "id": w["id"], "who": w["who"],
                             "build": w["build"]}) + "\n")


@contextmanager
def _held():
    QUEUE.parent.mkdir(parents=True, exist_ok=True)
    with open(QUEUE.with_suffix(".lock"), "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        q = json.loads(QUEUE.read_text()) if QUEUE.exists() and QUEUE.read_text().strip() else {"next_id": 1, "walks": []}
        yield q
        tmp = QUEUE.with_suffix(".tmp")
        tmp.write_text(json.dumps(q, indent=1) + "\n")
        tmp.replace(QUEUE)


def _line(w: dict) -> str:
    return (f"#{w['id']} [{w['state']}] {w['who']}: {w['walk']} (game files: {w['build']}; about {w['minutes']} min"
            f"{', ' + w['source'] if w.get('source') else ''})"
            + (f"; place checks on the way: {', '.join(w['places'])}" if w.get("places") else ""))


def _owed(q: dict) -> list[dict]:
    return [w for w in q["walks"] if w["state"] in ("walking", "queued")]


def _next_line(q: dict) -> str:
    owed = [w for w in q["walks"] if w["state"] == "queued"]
    if not owed:
        return "next: nobody; the queue is empty (stop the play machine when idle)"
    w = owed[0]
    return f"next: {_line(w)}"


def wake(line: str) -> None:
    """The next walker is woken directly (the session reads state/agent-wake-pending), not told by the lead."""
    with QUEUE.with_name("agent-wake-pending").open("a") as fh:
        fh.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} job walk-queue: {line}\n")


def add(q, who, walk, build, minutes, source="", first=False, places=()) -> dict:
    w = {"id": q["next_id"], "who": who, "walk": walk, "build": build, "minutes": int(minutes), "source": source, "places": list(places),
         "state": "queued", "added": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    q["next_id"] += 1
    if first:
        q["walks"].insert(0, w)
    else:
        q["walks"].append(w)
    return w


def start_next(q) -> dict | None:
    if any(w["state"] == "walking" for w in q["walks"]):
        return next(w for w in q["walks"] if w["state"] == "walking")
    for w in q["walks"]:
        if w["state"] == "queued":
            w["state"], w["started"] = "walking", time.time()
            _log("start", w)
            return w
    return None


def finish(q, wid: int | None = None) -> dict | None:
    for w in q["walks"]:
        if (wid is None and w["state"] == "walking") or w["id"] == wid:
            w["state"] = "done"
            if w.get("started"):
                w["took"] = round((time.time() - w["started"]) / 60)
            _log("done", w)
            return w
    return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--who", required=True)
    a.add_argument("--walk", required=True)
    a.add_argument("--build", required=True, help='a key of checked game files, "proof plugin X", or "any"')
    a.add_argument("--minutes", required=True, type=int)
    a.add_argument("--source", default="", help="where the minutes were measured")
    a.add_argument("--first", action="store_true", help="at the head of the queue")
    a.add_argument("--places", nargs="*", default=[], help="places on the route whose owed in-game checks ride along")
    sub.add_parser("need")
    sub.add_parser("next")
    d = sub.add_parser("done")
    d.add_argument("id", nargs="?", type=int)
    sub.add_parser("list")
    r = sub.add_parser("drop")
    r.add_argument("id", type=int)
    o = ap.parse_args(argv)
    with _held() as q:
        if o.cmd == "add":
            print("queued", _line(add(q, o.who, o.walk, o.build, o.minutes, o.source, o.first, o.places)))
        elif o.cmd == "need":
            due = [w for w in q["walks"] if w["state"] == "walking"] or [w for w in q["walks"] if w["state"] == "queued"]
            b = due[0]["build"] if due else ""
            print(b.split()[-1] if b.startswith("main at") else "")
        elif o.cmd == "next":
            w = start_next(q)
            print(f"walking: {_line(w)}" if w else _next_line(q))
            if w and not w["build"].startswith(("proof plugin", "any")):
                print("first update the play machine with main's newest ready work: tooling/update_play_machine.sh")
        elif o.cmd == "done":
            w = finish(q, o.id)
            if not w:
                print("nothing walking to mark done", file=sys.stderr)
                return 1
            print(f"done: #{w['id']} {w['who']}" + (f" in {w['took']} min" if "took" in w else ""))
            print(_next_line(q))
            nxt = [x for x in q["walks"] if x["state"] == "queued"]
            if nxt:
                wake(f"{nxt[0]['who']} walks next: {nxt[0]['walk']} (start with tooling/walk_queue.py next)")
        elif o.cmd == "drop":
            q["walks"] = [w for w in q["walks"] if w["id"] != o.id]
        else:
            owed = _owed(q)
            for w in owed:
                print(_line(w))
            print(f"{len(owed)} walk(s) owed, about {sum(w['minutes'] for w in owed)} min")
    if o.cmd in ("add", "next", "done", "drop"):     # the dashboard's board shows the machine's turn and what is next
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import board_refresh
        board_refresh.poke_quietly(f"walk queue {o.cmd}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
