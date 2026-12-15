"""A loose thing a player meets in a place is what it looks: a thing to take or open shows its name and prompt under
the crosshair, and a thing that looks loose on a surface is either taken or fixed, never one that rolls when nudged and
gives no prompt (owner, #128, 2026-12-15: "Several loose items on the barge that I couldn't pick up, even though they
could be moved around by nudging them. And a chest that couldn't be opened - no prompt comes up when you look at it").

Two faults, read from the built game files (the place check `takeable`, tools/places/check.py):
  unnamed   a placed thing to take or open (a container or a carried item) whose base is a record of ours (the places'
            game file or the world file) with no name: the game shows it no prompt (a copy made from a localized
            plugin read without its strings carries an empty name; our stock names every container copy itself,
            tools/places/stock/plan.py)
  rolls     a moveable static (MSTT) made as clutter (its model under a clutter folder): it moves when nudged and can
            never be taken; a banner, lantern, torch, fire or pot hung on a spit made so is meant to sway or burn and is not judged
Each finding is `takeable: <ref id> | <what>`; the place's `takeable_owed.jsonl` lists the findings owed on the day the
check landed, each cured by the place's agent and its row deleted (OWED_LISTS).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

OWED = "takeable_owed.jsonl"
OURS = ("ArgoniaNWPlaces.esp", "ArgoniaNewWorld.esm", "ArgoniaQuests.esp", "ArgoniaScenes.esp", "Argonia.esp")
TAKE = {"CONT", "MISC", "ALCH", "INGR", "BOOK", "WEAP", "ARMO", "AMMO", "KEYM", "SCRL", "SLGM"}
CLUTTER = re.compile(r"(^|/)clutter/", re.I)
# of its file name and editor id; spitpotopen01 is the pot hung on a cook fire's spit, its model holding two
# bhkLimitedHingeConstraint blocks (meshes/clutter/woodfires/spitpotopen01.nif, Skyrim - Meshes0.bsa, read 2026-12-15):
# made to swing on its hook as a lantern does, where spitpotopenloose01, with no constraint, is the loose one
MEANT_TO_MOVE = re.compile(r"^fx|banner|lantern|torch|campfire|fxfire|flame|candle|chain|rope|cobweb|^spitpotopen01\.nif", re.I)


def findings(rows: dict[str, dict], refs: dict[str, dict]) -> list[str]:
    """The place's faults: `rows` its plan rows by form key, `refs` the read-back refs by form key (base, base_type,
    base_edid, base_name, model, space, pos)."""
    out = []
    for fk, got in sorted(refs.items(), key=lambda kv: (kv[1].get("space") or "", kv[0])):
        row = rows.get(fk) or {}
        rid = row.get("id") or fk
        base, sig = got.get("base") or "", got.get("base_type") or ""
        where = f"in {row.get('space') or got.get('space')} at {_pos(got.get('pos'))}"
        if sig in TAKE and base.split(":", 1)[0] in OURS and not (got.get("base_name") or "").strip():
            out.append(f"takeable: {rid} | {sig} {got.get('base_edid') or base} {where}: has no name, so the game "
                       f"shows no prompt to take or open it; give its record a name")
        model = (got.get("model") or "").replace("\\", "/")
        if sig == "MSTT" and CLUTTER.search(model) and not MEANT_TO_MOVE.search(model.rsplit("/", 1)[-1] + " " + (got.get("base_edid") or "")):
            out.append(f"takeable: {rid} | MSTT {got.get('base_edid') or base} {where}: a loose thing that rolls when "
                       f"nudged and can never be taken; swap it for the item of its model, a static of it, or take it out")
    return out


def _pos(p) -> str:
    return ",".join(str(round(v)) for v in (p or [])[:3])


def _ref_of(fault: str) -> str:
    return fault[len("takeable: "):].split(" | ", 1)[0] if fault.startswith("takeable: ") else ""   # an id may hold spaces


def owed_rows(pdir: Path) -> list[dict]:
    f = pdir / OWED
    if not f.is_file():
        return []
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()]


def apply_owed(found: list[str], rows: list[dict]) -> tuple[list[str], list[str]]:
    """(failures, owed): a finding whose ref an owed row names is owed, not failing; an owed row whose ref no longer
    fails is stale and fails, so the list is cured row by row and never rots."""
    ids = {r.get("id") for r in rows}
    fails = [f for f in found if _ref_of(f) not in ids]
    owed = [f for f in found if _ref_of(f) in ids]
    hit = {_ref_of(f) for f in owed}
    fails += [f"takeable: owed row {r.get('id')} in {OWED} no longer fails: delete the row" for r in rows
              if r.get("id") not in hit]
    return fails, owed
