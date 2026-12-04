"""A place's in-game walk faults: one row per fault, and a re-check is one still from the spot it was seen from.

    python3 -m tools.ingame.faults add <place> --still N [--tile r1c2] --what "..." [--owner-item 118.36] [--check ID]
    python3 -m tools.ingame.faults list <place> [--state open|cured|seen|not-a-fault]
    python3 -m tools.ingame.faults state <place> <id> cured --note "..."         (the place agent, after its change)
    python3 -m tools.ingame.faults state <place> <id> seen --still N            (the walk agent, from the spot again)
    python3 -m tools.ingame.faults state <place> <id> reopen --still N --what "..."
    python3 -m tools.ingame.faults state <place> <id> not-a-fault --why "..."
    python3 -m tools.ingame.faults retakes <place> [--sh FILE]                   (every cured row's spot, as hand.sh calls)
    python3 -m tools.ingame.faults tally [<place>]

The ledger is `newworld/places/<place>/walk-faults.jsonl`, committed with the place; no build or map reads it. A row
keeps every event (`log`); its state is the last event's. The spot (position, heading, pitch, cell, hour) is read from
the still's json beside it in ~/.argonia/state/ingame-check/ (tools/ingame/hand.sh writes it), never typed. A walk
session is the day the still was taken.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PLACES = REPO / "newworld" / "places"
STILLS = Path(os.environ.get("ARGONIA_INGAME_CHECK", Path.home() / ".argonia" / "state" / "ingame-check"))
NAME = "walk-faults.jsonl"
STATES = ("open", "cured", "seen", "not-a-fault")
OVER = 160.0   # the seat ray starts this far over the recorded feet (as tools/ingame/look.py)


def ledger(place: str, places: Path = PLACES) -> Path:
    return places / place / NAME


def read(place: str, places: Path = PLACES) -> list[dict]:
    p = ledger(place, places)
    return [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()] if p.exists() else []


def write(place: str, rows: list[dict], places: Path = PLACES) -> None:
    p = ledger(place, places)
    if not p.parent.is_dir():
        raise SystemExit(f"faults: no place {place!r} under {places}")
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def still(n, stills: Path = STILLS) -> tuple[str, dict]:
    """The still numbered n, or named by its name's start (`424-B9` where two share 424): its file name without .json,
    and its spot. The settled one when several match."""
    k = str(n)
    hits = sorted(stills.glob(f"{int(k):03d}-*.json")) if k.isdigit() else sorted(stills.glob(f"{k}*.json"))
    if not hits:
        raise SystemExit(f"faults: no still {n} in {stills}")
    hits.sort(key=lambda p: ("unsettled" in p.name, p.name))
    d = json.loads(hits[0].read_text())
    st = d.get("state") or {}
    f = st.get("facing") or {}
    spot = {"pos": st.get("pos"), "heading": f.get("z"), "pitch": f.get("x"), "cell": st.get("cell"),
            "worldspace": st.get("worldspace") or "", "hour": st.get("hour"), "taken": d.get("taken"), "session": (d.get("taken") or "")[:10] or None}
    return hits[0].stem, spot


def today() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def add(place: str, n: int, what: str, tile: str | None = None, item: str | None = None, check: str | None = None,
        places: Path = PLACES, stills: Path = STILLS) -> dict:
    rows = read(place, places)
    name, spot = still(n, stills)
    row = {"id": f"F{len(rows) + 1:03d}", "state": "open", "what": what, "still": int(name.split("-")[0]), "name": name, "tile": tile,
           "spot": spot, "owner_item": item, "check": check, "log": [{"at": today(), "state": "open", "still": int(name.split("-")[0])}]}
    write(place, rows + [row], places)
    return row


def move(place: str, fid: str, to: str, note: str | None = None, n: int | None = None, what: str | None = None,
         places: Path = PLACES, stills: Path = STILLS) -> dict:
    rows = read(place, places)
    row = next((r for r in rows if r["id"] == fid), None)
    if row is None:
        raise SystemExit(f"faults: no row {fid} in {place}")
    ev: dict = {"at": today(), "state": "open" if to == "reopen" else to}
    if to in ("seen", "reopen"):
        if n is None:
            raise SystemExit(f"faults: {to} needs --still")
        name, spot = still(n, stills)
        ev.update(still=int(name.split("-")[0]), name=name, session=spot["session"])
    if to == "reopen":
        if not what:
            raise SystemExit("faults: reopen needs --what (what the new still shows)")
        ev["what"] = what
    if to in ("cured", "not-a-fault"):
        if not note:
            raise SystemExit(f"faults: {to} needs {'--note' if to == 'cured' else '--why'}")
        ev["note"] = note
    if to == "seen" and row["state"] != "cured":
        raise SystemExit(f"faults: {fid} is {row['state']}; only a cured row is seen")
    row["state"] = ev["state"]
    row["log"].append(ev)
    write(place, rows, places)
    return row


def table(rows: list[dict]) -> str:
    out = []
    for r in rows:
        tile = f" {r['tile']}" if r.get("tile") else ""
        out.append(f"{r['id']}  {r['state']:<11} {r['still']}{tile:<6}  {r['what'][:100]}")
    return "\n".join(out) or "(none)"


def outside(spot: dict) -> bool:
    return bool(spot.get("worldspace"))   # a room has no worldspace


def order(rows: list[dict]) -> list[dict]:
    """Nearest neighbour from the first row: the walk that is short enough."""
    left, out = list(rows), []
    while left:
        here = out[-1]["spot"]["pos"] if out else left[0]["spot"]["pos"]
        nxt = min(left, key=lambda r: math.dist(here[:2], r["spot"]["pos"][:2]))
        left.remove(nxt)
        out.append(nxt)
    return out


def retakes(place: str, places: Path = PLACES) -> list[str]:
    """Every cured row's spot as the hand.sh calls that stand there and take one still: outside in walking order;
    then each room by its cell (a coc to it once), its spots in walking order."""
    rows = [r for r in read(place, places) if r["state"] == "cured" and (r.get("spot") or {}).get("pos")]
    out_rows = [r for r in rows if outside(r["spot"])]
    rooms: dict[str, list[dict]] = {}
    for r in rows:
        if r not in out_rows:
            rooms.setdefault(r["spot"]["cell"], []).append(r)
    lines = []

    def shot(r: dict) -> str:
        s = r["spot"]
        x, y, z = s["pos"]
        cmd = f"pos={x:.1f},{y:.1f},{z + OVER:.1f}|drop=1|angle={s['pitch']},{s['heading']}|view=first|hour=12"   # at midday, as a look is taken
        return f"tools/ingame/hand.sh retake-{place}-{r['id']} -Cmd '{cmd}' -Wait   # {r['what'][:60]}"
    for r in order(out_rows):
        lines.append(shot(r))
    for cell, rs in sorted(rooms.items()):
        lines.append(f"tools/ingame/hand.sh coc-{place}-{cell.split()[0]} -Console 'coc {cell.split()[0]}' -Wait   # room {cell}")
        lines += [shot(r) for r in order(rs)]
    return lines


def tally(places: Path = PLACES, place: str | None = None) -> str:
    names = [place] if place else sorted(p.parent.name for p in places.glob(f"*/{NAME}"))
    out = []
    for p in names:
        rows = read(p, places)
        by = {s: sum(r["state"] == s for r in rows) for s in STATES}
        out.append(f"{p}: {len(rows)} rows; " + ", ".join(f"{k} {v}" for k, v in by.items()))
        sess: dict[str, dict[str, int]] = {}
        for r in rows:
            for ev in r["log"]:
                day = ev.get("session") or (r["spot"].get("session") if ev["state"] == "open" and ev.get("still") == r["still"] else None)
                if day:
                    c = sess.setdefault(day, {})
                    c[ev["state"]] = c.get(ev["state"], 0) + 1
        for day, c in sorted(sess.items()):
            out.append(f"  walk {day}: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
    return "\n".join(out) or "(no ledgers)"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.ingame.faults", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="verb", required=True)
    a = sub.add_parser("add")
    a.add_argument("place"); a.add_argument("--still", required=True, help="the still's number, or its name's start"); a.add_argument("--tile")
    a.add_argument("--what", required=True); a.add_argument("--owner-item"); a.add_argument("--check")
    li = sub.add_parser("list")
    li.add_argument("place"); li.add_argument("--state", choices=STATES)
    s = sub.add_parser("state")
    s.add_argument("place"); s.add_argument("id"); s.add_argument("to", choices=("cured", "seen", "reopen", "not-a-fault"))
    s.add_argument("--note"); s.add_argument("--why"); s.add_argument("--still"); s.add_argument("--what")
    r = sub.add_parser("retakes")
    r.add_argument("place"); r.add_argument("--sh", help="also write the calls to this file, to run with bash")
    t = sub.add_parser("tally")
    t.add_argument("place", nargs="?")
    o = ap.parse_args(argv)
    if o.verb == "add":
        row = add(o.place, o.still, o.what, o.tile, o.owner_item, o.check)
        print(f"{row['id']} open: {row['name']}")
    elif o.verb == "list":
        print(table([x for x in read(o.place) if not o.state or x["state"] == o.state]))
    elif o.verb == "state":
        row = move(o.place, o.id, o.to, o.note or o.why, o.still, o.what)
        print(f"{row['id']} {row['state']}")
    elif o.verb == "retakes":
        lines = retakes(o.place)
        text = "\n".join(lines)
        if o.sh:
            Path(o.sh).write_text("#!/usr/bin/env bash\nset -e\ncd " + str(REPO) + "\n" + text + "\n")
        print(text or "(nothing cured)")
    else:
        print(tally(place=o.place))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
