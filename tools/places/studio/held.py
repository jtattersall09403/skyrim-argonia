"""What each browser last said it holds for the studio and the server has not stored (docs/design/place-studio.md,
"Sending"): the page reports at every start and after every send; `python -m tools.places held` reads it, so an
agent sees work held on the owner's tablet before calling a place's notes done.

out/places/held/<browser>.json: {browser, at, agent, places: {<place_id>: {saves, ops, notes, changes, since,
quarantined}}}. A report with no places says the browser holds nothing."""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

BROWSER = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
PLACE = re.compile(r"^[a-z0-9][a-z0-9._@-]{0,95}$")
KINDS = ("saves", "ops", "notes", "changes", "quarantined")


def _n(v) -> int:
    return int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v < 10**7 else 0


def record(out: Path, body: dict, agent: str = "") -> dict:
    b = body.get("browser")
    if not (isinstance(b, str) and BROWSER.fullmatch(b)):
        raise ValueError("browser: letters, digits, dot, dash, underscore")
    places = {}
    for pid, row in (body.get("places") or {}).items():
        if not (isinstance(pid, str) and PLACE.fullmatch(pid) and isinstance(row, dict)):
            continue
        r = {k: _n(row.get(k)) for k in KINDS}
        if isinstance(row.get("since"), str):
            r["since"] = row["since"][:32]
        if any(r[k] for k in KINDS):
            places[pid] = r
    rec = {"browser": b, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "agent": agent[:200],
           "places": places}
    p = out / "held" / f"{b}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, indent=1) + "\n")
    tmp.replace(p)
    return rec


def read(out: Path) -> list[dict]:
    rows = []
    for p in sorted((out / "held").glob("*.json")):
        try:
            rows.append(json.loads(p.read_text()))
        except (OSError, ValueError):
            continue
    return sorted(rows, key=lambda r: r.get("at", ""), reverse=True)


def held_for(out: Path, pid: str) -> list[dict]:
    """Every browser that last said it holds unsent work for the place, with its counts."""
    return [{"browser": r["browser"], "at": r["at"], "agent": r.get("agent", ""), **r["places"][pid]}
            for r in read(out) if pid in r.get("places", {})]


def lines(out: Path, pid: str | None = None) -> list[str]:
    said = []
    for r in read(out):
        for p, c in sorted(r.get("places", {}).items()):
            if pid and p != pid:
                continue
            what = ", ".join(f"{c[k]} {k}" for k in KINDS if c.get(k))
            said.append(f"{p}: browser {r['browser']} ({r.get('agent', '')[:40]}) holds {what} not yet on the server, "
                        f"since {c.get('since', '?')}; last reported {r['at']}")
    return said


def _when(at: str) -> str:
    return at[:16].replace("T", " ") + " UTC"


def unfinalised(pid: str, places: Path, out: Path) -> str | None:
    """A plain line for a page drawn from the committed files (the Atlas place map): the owner's studio work on the
    place that the committed files do not hold, as sent to the server (an autosave or a named save not finalised),
    held in a browser and not sent, or kept aside in quarantine. None when there is none."""
    saves = []
    for p in [out / "autosave" / f"{pid}.json", *sorted((places / pid / "edits").glob("*.json"))]:
        try:
            s = json.loads(p.read_text())
        except (OSError, ValueError):
            continue
        if s.get("final") or not s.get("ops") or not isinstance(s.get("at"), str):
            continue
        saves.append(s)   # not finalised: its edits are in no committed file, however old
    bits = []
    if saves:
        newest = max(saves, key=lambda s: s["at"])
        bits.append(f"studio work on the build machine that is not finalised "
                    f"({len(saves)} save{'s' if len(saves) != 1 else ''}, the latest {_when(newest['at'])})")
    for h in held_for(out, pid):
        bits.append(f"{h.get('ops', 0)} change{'s' if h.get('ops') != 1 else ''} and {h.get('notes', 0)} "
                    f"note{'s' if h.get('notes') != 1 else ''} held in a browser and not yet sent (since "
                    f"{_when(h.get('since') or h['at'])})")
    q = list((out / "quarantine" / pid).glob("*.json"))
    if q:
        bits.append(f"{len(q)} batch{'es' if len(q) != 1 else ''} kept aside for an agent to place by hand")
    return ("The owner has " + "; ".join(bits) + ": the map does not show it yet.") if bits else None
