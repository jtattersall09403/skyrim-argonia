"""A carried room given another carried plan: where more than three buildings of a place share one source interior
(skill place-rooms, Each household its own room), one of them is re-housed in a different room we hold that fits the
building outside. The room keeps its space id, its name and the door outside (and so its household, services and the
studio's rows naming it); its contents become the copy of the other source's cell, exactly as an added room is copied
(`draft add`: the way out paired with our door, every further way out taken out, Nordic pieces out, the place's
swaps applied), and each sleeper of the household is put in one of the new room's beds (two to a double bed) with
their sleep stop following.

  python -m tools.places rehouse <place_id> <space> <source_id>/<cell> [--door <the cell's way out>] [--refit] --why "<why>"
  python -m tools.places rehouse <place_id> <space> --show      the room's plan, beds and sleepers as they stand

A room with things placed by hand in it is refused (re-house before furnishing); `--refit` takes an agent's own
furnishing out with the old plan, never an owner's. Run `interiors <place> alike` after, and furnish each re-housed room for its household by hand.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from tools.places.draft import adds, io

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld" / "places"
BED_WORDS = ("bed", "hammock", "mat", "pallet", "bunk")
DOUBLE_WORDS = ("double",)


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def _write_jsonl(p: Path, rows: list[dict]) -> None:
    from tools.places import hands
    hands.write_rows(p, rows)   # in the place files' canonical order


def beds_of(refs: list[dict], bases: dict) -> list[tuple[str, int]]:
    """The beds a room's copy holds, as (source ref, sleepers): a double bed sleeps two; bedrolls and mats count."""
    out = []
    for r in refs:
        b = bases.get(r.get("base")) or {}
        words = f"{b.get('edid') or ''} {b.get('model') or ''}".lower()
        if r.get("kind") != "furniture" or not any(w in words for w in BED_WORDS) or "craft" in words:
            continue
        out.append((r["id"], 2 if any(w in words for w in DOUBLE_WORDS) else 1))
    return sorted(out)


def assign(sleepers: list[str], beds: list[tuple[str, int]]) -> dict[str, str]:
    """Each sleeper's bed, in order; a double bed takes two. Sleepers past the beds are left out of the result."""
    slots = [ref for ref, n in beds for _ in range(n)]
    return {who: ref for who, ref in zip(sleepers, slots)}


def agents_hand(row: dict) -> bool:
    """A row an agent's hand made in the room: placed or swapped in by `look` (its id says so), or laid by an agent's
    draft row (its tier an agent's, `AGENT_...`), and never one carrying the owner's own words (`why_tier`)."""
    if "OWNER" in str(row.get("why_tier") or "") or "OWNER" in str(row.get("tier") or ""):
        return False
    return ".LOOK" in str(row.get("id") or "") or str(row.get("tier") or "").startswith("AGENT")


def rehouse(place_id: str, space: str, copy_of: str, why: str, door_src: str | None = None,
            places: Path = PLACES, bundles: Path = io.BUNDLES, refit: bool = False, cut: list | None = None) -> dict:
    pdir = places / place_id
    sdir = pdir / "spaces" / space
    info_old = json.loads((sdir / "space.json").read_text())
    old_refs = _jsonl(sdir / "refs.jsonl")
    placed = [r for r in old_refs if r.get("kind") != "door" and not r.get("removed")
              and (not r.get("src") or r.get("why"))]
    hands = {r["id"] for r in placed if agents_hand(r)}
    # a light the lights stage laid for an agent's fixture (its id the fixture's with "L") goes with the fixture
    hands |= {r["id"] for r in placed if r.get("kind") == "light" and str(r["id"])[:-1] in hands
              and str(r["id"]).endswith("L")}
    if placed and not (refit and all(r["id"] in hands for r in placed)):
        raise ValueError(f"{space} holds things placed by hand ({len(placed)}): re-house a room before furnishing it"
                         + ("" if refit else ", or give --refit to take an agent's own furnishing out with the old plan"))
    if refit and placed:
        _write_jsonl(sdir / "refs.jsonl", [r for r in old_refs if r not in placed])
    place = json.loads((pdir / "place.json").read_text())
    if info_old.get("added") and any((a.get("room") or {}).get("space") == space
                                     for a in (place.get("draft") or {}).get("add") or []):
        return rehouse_added(place_id, space, copy_of, why, door_src, places, bundles, cut)
    # a carried room, or a room added by hand (no draft.add row leads into it): re-housed behind its door outside
    ext_p = pdir / "spaces" / "exterior" / "refs.jsonl"
    ext = _jsonl(ext_p)
    outside = [r for r in ext if (r.get("door") or {}).get("to_space") == space]
    if not outside and info_old.get("door_from"):
        raise ValueError(f"{space}: its door {info_old['door_from']} is not laid yet: lay the door, then re-house")
    if len(outside) != 1:
        raise ValueError(f"{space} has {len(outside)} doors outside: re-house a room with one way in")
    door = outside[0]
    source_id = copy_of.split("/", 1)[0]
    src = io.load(f"src.{source_id}", bundles)
    cell = copy_of.split("/", 1)[1]
    keys = {x["base"] for x in (src.spaces[cell].refs if cell in src.spaces else [])}
    bases = io.catalogue_bases(keys)
    nordic = adds.room_nordic(keys, bases, io.nordic_review())
    replace = io.replacements(place.get("draft") or {}, {**bases})
    arrival = (door.get("door") or {}).get("arrival")
    spec = {"copy_of": copy_of, "space": space, **({"door": door_src} if door_src else {}),
            **({"cut": {"box": list(cut)}} if cut else {})}
    sid, info, refs = adds.room(place_id, door, spec, src, replace, nordic, None, arrival)
    refs = carry_arrival_kept(old_refs, refs, door["id"])
    if not info_old.get("added"):
        info.pop("added", None)     # a room added by hand stays marked added: no stage takes it out
    info.update(name=info_old.get("name") or info.get("name"), rehoused={"from": info_old.get("copy_of"), "why": why})
    (sdir / "space.json").write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n")
    _write_jsonl(sdir / "refs.jsonl", refs)
    _write_jsonl(ext_p, [door if r["id"] == door["id"] else r for r in ext])
    return dict(sleep(pdir, space, beds_of(list(src.spaces[cell].refs), bases)),
                space=space, was=info_old.get("copy_of"), now=copy_of)


def carry_arrival_kept(old_refs: list[dict], refs: list[dict], outer: str) -> list[dict]:
    """The new way out keeps the old one's `arrival_kept`: the spot it lands on outside is the same, and so is the
    reason the maker's own spot was not taken there."""
    kept = next((r["arrival_kept"] for r in old_refs if r.get("arrival_kept")
                 and (r.get("door") or {}).get("to_ref") == outer), None)
    if not kept:
        return refs
    return [{**r, "arrival_kept": kept} if (r.get("door") or {}).get("to_ref") == outer else r for r in refs]


def rehouse_added(place_id: str, space: str, copy_of: str, why: str, door_src: str | None,
                  places: Path, bundles: Path, cut: list | None = None) -> dict:
    """An added room (a `draft.add` door's `room`): its row's room takes the other plan (its way out and drops,
    which named the old cell's refs, go), the add stage copies it again, and the household sleeps in its beds."""
    pdir = places / place_id
    pj = pdir / "place.json"
    place = json.loads(pj.read_text())
    rows = [a for a in (place.get("draft") or {}).get("add") or [] if (a.get("room") or {}).get("space") == space]
    if len(rows) != 1:
        raise ValueError(f"{space}: {len(rows)} draft.add rows lead into it; re-house a room with one way in")
    was = rows[0]["room"].get("copy_of")
    rows[0]["room"] = {k: v for k, v in rows[0]["room"].items() if k not in ("door", "drop", "strip", "cut", "whole")}
    rows[0]["room"].update(copy_of=copy_of, **({"door": door_src} if door_src else {}),
                           **({"cut": {"box": list(cut)}} if cut else {}))
    rows[0]["room"]["rehoused"] = {"from": was, "why": why}
    pj.write_text(json.dumps(place, indent=1, ensure_ascii=False) + "\n")
    from tools.places.draft import stages
    before = stages.snapshot(pdir)
    try:      # the add stage copies this room again (its row names another cell)
        stages.run("add", place_id, places, bundles, log=lambda *_: None)
    except (ValueError, stages.StageError) as e:
        raise ValueError(f"draft add {place_id} failed: {e}") from e
    keep_others(pdir, space, before)
    source_id, cell = copy_of.split("/", 1)
    src = io.load(f"src.{source_id}", bundles)
    keys = {x["base"] for x in src.spaces[cell].refs}
    return dict(sleep(pdir, space, beds_of(list(src.spaces[cell].refs), io.catalogue_bases(keys))),
                space=space, was=was, now=copy_of)


def keep_others(pdir: Path, space: str, before: dict[str, str]) -> list[str]:
    """Every place file outside the re-housed room's own folder put back exactly as it was before the add stage ran:
    the stage runs over every added row, and once re-placed other rooms' rows and outdoor adds over an agent's hand
    moves (2026-12-15). Returns the files put back."""
    from tools.places.draft import stages
    own = f"spaces/{space}/"
    after = stages.snapshot(pdir)
    books = ("ledger", "timelog", "formids")   # the run's own record and ids, never a room's rows
    back = sorted(rel for rel in set(before) | set(after)
                  if not rel.startswith(own) and not rel.rsplit("/", 1)[-1].startswith(books)
                  and before.get(rel) != after.get(rel))
    for rel in back:
        p = pdir / rel
        if rel in before:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(door_into(before[rel], after.get(rel), space), encoding="utf-8")
        else:
            p.unlink()
    return back


def door_into(before: str, after: str | None, space: str) -> str:
    """A row file put back as it was, but for the pointing (`door`) of each door into the re-housed room, which the
    add stage set to the new plan's way out: the outer door then lands the player in the new room and is paired with
    its door back out, while its own place and turn stay as the hand left them."""
    if not after or not before.lstrip().startswith("{"):
        return before
    new = {}
    for ln in after.splitlines():
        r = json.loads(ln) if ln.strip() else {}
        if (r.get("door") or {}).get("to_space") == space:
            new[r["id"]] = r["door"]
    if not new:
        return before
    out = []
    for ln in before.splitlines():
        r = json.loads(ln) if ln.strip() else None
        if r and r.get("id") in new:
            ln = json.dumps({**r, "door": new[r["id"]]}, separators=(",", ":"), ensure_ascii=False)
        out.append(ln)
    return "\n".join(out) + ("\n" if before.endswith("\n") else "")


def sleep(pdir: Path, space: str, beds: list[tuple[str, int]]) -> dict:
    """The household of a room put in its beds, each sleeper's sleep stop following its bed."""
    pp = pdir / "people.jsonl"
    folk = _jsonl(pp)
    order = {"head": 0, "partner": 1}   # the couple first: they take the first double bed together
    home = sorted((p for p in folk if (p.get("bed") or {}).get("space") == space),
                  key=lambda p: order.get((p.get("household") or {}).get("relation"), 2))
    sleepers = [p["id"] for p in home]
    got = assign(sleepers, beds)
    for p in folk:
        if p["id"] in sleepers and p["id"] not in got:   # no bed here yet: never a ref to the old plan's bed
            p["bed"] = {k: v for k, v in p["bed"].items() if k != "ref"}
            continue
        if p["id"] not in got:
            continue
        old = (p.get("bed") or {}).get("ref")
        p["bed"] = {**p["bed"], "ref": got[p["id"]]}
        for st in p.get("routine") or []:
            at = st.get("at") or {}
            if at.get("space") == space and at.get("ref") == old:
                st["at"] = {**at, "ref": got[p["id"]]}
    _write_jsonl(pp, folk)
    return {"beds": len(beds), "places_to_sleep": sum(n for _, n in beds), "sleepers": len(sleepers),
            "without_a_bed": [s for s in sleepers if s not in got]}


def show(place_id: str, space: str, places: Path = PLACES) -> dict:
    pdir = places / place_id
    info = json.loads((pdir / "spaces" / space / "space.json").read_text())
    folk = [p for p in _jsonl(pdir / "people.jsonl") if (p.get("bed") or {}).get("space") == space or p.get("home") == space]
    return {"space": space, "copy_of": info.get("copy_of"), "name": info.get("name"),
            "household": [{"name": p.get("name"), "bed": (p.get("bed") or {}).get("ref")} for p in folk]}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places rehouse", description=__doc__.split("\n\n")[0])
    ap.add_argument("place")
    ap.add_argument("space")
    ap.add_argument("copy_of", nargs="?")
    ap.add_argument("--door")
    ap.add_argument("--why", default="")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--refit", action="store_true", help="take an agent's own furnishing of the room out with its old plan")
    ap.add_argument("--cut", help="x1,y1,x2,y2: only the part of the new plan's cell inside this box (place-kit-rooms, Grown)")
    a = ap.parse_args(argv)
    if a.show or not a.copy_of:
        print(json.dumps(show(a.place, a.space), indent=1, ensure_ascii=False))
        return 0
    if len(a.why.split()) < 6:
        ap.error("--why takes a sentence: why this plan fits the building and its household")
    cut = [float(v) for v in a.cut.split(",")] if a.cut else None
    got = rehouse(a.place, a.space, a.copy_of, a.why, a.door, refit=a.refit, cut=cut)
    # the room's doors seated again in the plan they now stand in, by the code restoredoor uses (place-doors)
    from tools.places.draft import doors
    rows = _jsonl(PLACES / a.place / "spaces" / a.space / "refs.jsonl")
    got["doors"] = doors.reseat(a.place, {r.get("id") for r in rows} | {r.get("src") for r in rows if r.get("src")},
                                f"the room re-housed: {a.why}")
    print(json.dumps(got, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
