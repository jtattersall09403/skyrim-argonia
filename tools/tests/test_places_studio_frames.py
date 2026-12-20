"""Studio work made in an older frame of the world lands where the same work applied before the origin's move and then
relabelled would (tools/places/studio/frames.py; docs/design/place-studio.md, "The frame of the owner's work")."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from tools.newworld import origin
from tools.places.studio import frames

MOVE = (-8, 166)   # the move of issue #111
U = origin.CELL


def place_dir(root: Path, shift) -> Path:
    """Helstrom's two boats as committed files, in the frame of `shift`."""
    d = root / "places" / "helstrom"
    (d / "spaces" / "exterior").mkdir(parents=True, exist_ok=True)
    rows = [{"id": "helstrom.LOOK002PLACE", "pos": [-29929 + shift[0] * U, -633002 + shift[1] * U, 10]},
            {"id": "helstrom.LOOK003PLACE", "pos": [-30545 + shift[0] * U, -632669 + shift[1] * U, 10]}]
    (d / "spaces" / "exterior" / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return root / "places"


def world(root: Path, shift) -> Path:
    s = root / "sources"
    s.mkdir(parents=True, exist_ok=True)
    (s / "world_origin.json").write_text(json.dumps({"shift_cells": list(shift)}))
    return s


def tablet_batch() -> dict:
    """An autosave as the tablet keeps it, shaped as a real one (out/places/autosave/jal-veesa.json): a boat moved,
    an interior op, and a note with a thing and a camera."""
    op = {"n": 1, "at": "2026-11-28T08:50:00Z", "op": "ref.move", "space": "exterior", "call": "fault",
          "id": "helstrom.LOOK002PLACE",
          "before": {"pos": [-29929, -633002, 10], "rot": [0, 0, 0.5236], "scale": 1, "seat": {"mode": "free", "dz": 0}},
          "after": {"pos": [-30180.5, -633400.25, 10], "rot": [0, 0, 0.5236], "scale": 1, "seat": {"mode": "free", "dz": 0}}}
    inner = {"n": 2, "op": "ref.move", "space": "helstrom-hall", "id": "x", "before": {"pos": [10, 20, 0]},
             "after": {"pos": [30, 40, 0]}}
    return {"save_id": "autosave", "name": "autosave", "rev": 28, "base": "draft", "ops": [op, inner],
            "notes": [{"id": "g1", "text": "the boats overlap", "at": "2026-11-28T08:51:00Z"}]}


def relabelled(obj, by, store=frames.SAVES):
    return frames.move(obj, by, store)


def test_unstamped_old_batch_after_the_move_lands_as_before_then_relabelled(tmp_path):
    batch = tablet_batch()
    expect = relabelled(copy.deepcopy(batch) | {"frame": frames.stamp((0, 0))}, MOVE)   # applied, then the move ran
    out = tmp_path / "out"
    frames.known(out, world(tmp_path / "w0", (0, 0)))                                     # the server saw (0, 0)
    got, said = frames.to_current(batch, pid="helstrom", kind="save", out=out,
                                  places=place_dir(tmp_path, MOVE), sources=world(tmp_path, MOVE))
    assert "unstamped" in said
    exp_ops = [o | ({} if "frame" in o else {}) for o in expect["ops"]]
    assert got["ops"][0]["after"]["pos"] == exp_ops[0]["after"]["pos"] == [-30180.5 - 8 * U, -633400.25 + 166 * U, 10]
    assert got["ops"][0]["before"]["pos"] == exp_ops[0]["before"]["pos"]
    assert got["ops"][1]["after"]["pos"] == [30, 40, 0]                                  # a room's own frame stays
    assert got["frame"]["pos"] == [MOVE[0] * U, MOVE[1] * U]


def test_stamped_old_batch_converts_by_the_difference(tmp_path):
    batch = tablet_batch() | {"frame": frames.stamp((0, 0))}
    got, said = frames.to_current(batch, pid="helstrom", kind="save", out=tmp_path / "out",
                                  places=place_dir(tmp_path, MOVE), sources=world(tmp_path, MOVE))
    assert got["ops"][0]["after"]["pos"][:2] == [-30180.5 - 8 * U, -633400.25 + 166 * U]
    assert "moved from shift (0, 0)" in said


def test_unstamped_current_batch_is_left_where_it_is(tmp_path):
    batch = relabelled(tablet_batch() | {"frame": frames.stamp((0, 0))}, MOVE)
    batch.pop("frame")
    for op in batch["ops"]:
        op.pop("frame", None)
    out = tmp_path / "out"
    frames.known(out, world(tmp_path / "w0", (0, 0)))
    got, _ = frames.to_current(batch, pid="helstrom", kind="save", out=out,
                               places=place_dir(tmp_path, MOVE), sources=world(tmp_path, MOVE))
    assert got["ops"][0]["after"]["pos"] == batch["ops"][0]["after"]["pos"]


def test_unstamped_batch_that_fits_no_frame_is_kept_in_quarantine(tmp_path):
    batch = tablet_batch()
    batch["ops"][0]["after"]["pos"] = [900000, 900000, 0]
    out = tmp_path / "out"
    with pytest.raises(frames.Refused) as r:
        frames.to_current(batch, pid="helstrom", kind="save", out=out,
                          places=place_dir(tmp_path, MOVE), sources=world(tmp_path, MOVE))
    kept = json.loads(r.value.path.read_text())
    assert kept["body"] == batch and r.value.path.is_relative_to(out / "quarantine" / "helstrom")


def test_unstamped_batch_that_fits_two_frames_is_kept_in_quarantine(tmp_path):
    out = tmp_path / "out"
    frames.known(out, world(tmp_path / "w0", (2, 0)))   # a small earlier move: both frames fit the place
    with pytest.raises(frames.Refused, match="2 frames"):
        frames.to_current(tablet_batch(), pid="helstrom", kind="save", out=out,
                          places=place_dir(tmp_path, (0, 0)), sources=world(tmp_path, (0, 0)))


def test_a_note_converts_its_things_and_camera(tmp_path):
    note = {"text": "the boat", "things": [{"id": "helstrom.LOOK002PLACE", "space": "exterior", "pos": [-29929, -633002, 10]}],
            "view": {"space": "exterior", "at": [-29900, -633000, 400]}, "frame": frames.stamp((0, 0))}
    got, _ = frames.to_current(note, pid="helstrom", kind="note", out=tmp_path / "out",
                               places=place_dir(tmp_path, MOVE), sources=world(tmp_path, MOVE))
    assert got["things"][0]["pos"] == [-29929 - 8 * U, -633002 + 166 * U, 10]
    assert got["view"]["at"] == [-29900 - 8 * U, -633000 + 166 * U, 400]


def test_the_origin_tool_moves_a_stored_stamp_with_its_positions():
    """A stored save stays self-consistent through the origin tool's move: its stamp moves as its positions do."""
    save = frames.move(tablet_batch() | {"frame": frames.stamp((0, 0))}, (0, 0))
    moved = relabelled(save, MOVE)
    assert frames.shift_of(moved["frame"]) == MOVE
    assert frames.shift_of(moved["ops"][0].get("frame") or moved["frame"]) == MOVE


def _bundle(root: Path, kind: str, shift) -> Path:
    b = root / "bundles" / f"{kind}.helstrom"
    (b / "spaces" / "exterior").mkdir(parents=True, exist_ok=True)
    (b / "bundle.json").write_text(json.dumps({"bundle_id": b.name, "kind": kind,
                                               "anchor": [-30000 + shift[0] * U, -633000 + shift[1] * U, 0]}))
    (b / "spaces" / "exterior" / "refs.jsonl").write_text(
        json.dumps({"id": "helstrom.LOOK002PLACE", "pos": [-29929 + shift[0] * U, -633002 + shift[1] * U, 10]}) + "\n")
    return b


def test_a_bundle_says_the_frame_it_was_built_in(tmp_path):
    out, sources = tmp_path / "out", world(tmp_path, MOVE)
    frames.known(out, world(tmp_path / "w0", (0, 0)))
    places = place_dir(tmp_path, MOVE)
    assert frames.bundle_shift(_bundle(tmp_path / "stale", "ground", (0, 0)), places / "helstrom", out, sources) == (0, 0)
    assert frames.bundle_shift(_bundle(tmp_path / "now", "ground", MOVE), places / "helstrom", out, sources) == MOVE
    # a draft copies its ground's anchor: only its own refs speak for it
    d = _bundle(tmp_path / "mixed", "draft", MOVE)
    meta = json.loads((d / "bundle.json").read_text()) | {"anchor": [-30000, -633000, 0]}
    (d / "bundle.json").write_text(json.dumps(meta))
    assert frames.bundle_shift(d, places / "helstrom", out, sources) == MOVE


def test_a_ground_bundle_is_told_by_its_anchor_not_the_worlds_refs_round_it(tmp_path):
    """Helstrom's ground: its anchor at the place, its refs the world's over 949 cells reaching far past the place."""
    out, sources = tmp_path / "out", world(tmp_path, MOVE)
    frames.known(out, world(tmp_path / "w0", (0, 0)))
    places = place_dir(tmp_path, MOVE)
    b = _bundle(tmp_path / "g", "ground", MOVE)
    far = [{"id": f"w{i}", "pos": [-29929 + MOVE[0] * U + (i % 31 - 15) * 4096, -633002 + MOVE[1] * U + (i // 31 - 15) * 4096, 0]}
           for i in range(961)]
    (b / "spaces" / "exterior" / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in far))
    assert frames.bundle_shift(b, places / "helstrom", out, sources) == MOVE
    meta = frames.stamp_bundle(json.loads((b / "bundle.json").read_text()), b, places / "helstrom", out, sources)
    assert frames.shift_of(meta["frame"]) == MOVE
    old = _bundle(tmp_path / "old", "ground", (0, 0))   # read from a world file built before the move
    assert frames.bundle_shift(old, places / "helstrom", out, sources) == (0, 0)


def test_work_made_on_a_stale_bundle_is_converted_by_the_bundles_frame(tmp_path):
    """An old cached page that opened a stale bundle stamps its work with that bundle's frame: it lands in the place."""
    batch = tablet_batch() | {"frame": frames.stamp((0, 0))}
    batch["ops"][0]["frame"] = frames.stamp((0, 0))
    got, _ = frames.to_current(batch, pid="helstrom", kind="save", out=tmp_path / "out",
                               places=place_dir(tmp_path, MOVE), sources=world(tmp_path, MOVE))
    assert got["ops"][0]["after"]["pos"][:2] == [-30180.5 - 8 * U, -633400.25 + 166 * U]


def test_the_server_converts_a_tablet_batch_and_records_what_a_browser_holds(tmp_path, monkeypatch):
    import asyncio

    pytest.importorskip("aiohttp")
    from aiohttp.test_utils import TestClient, TestServer

    out, web = tmp_path / "out", tmp_path / "web"
    web.mkdir()
    (web / "index.html").write_text("<!doctype html><title>Place studio</title>")
    places = place_dir(tmp_path, MOVE)
    (places / "helstrom" / "place.json").write_text(json.dumps({"place_id": "helstrom", "source_id": "x"}))
    frames.known(out, world(tmp_path / "w0", (0, 0)))
    for k, v in {"PLACES_OUT": out, "PLACES_DIR": places, "STUDIO_WEB": web, "STUDIO_COMMIT": "0",
                 "NEWWORLD_SOURCES": world(tmp_path, MOVE), "STUDIO_BUCKET_SYNC": "0", "STUDIO_AWAKE": "0",
                 "STUDIO_ZCACHE": tmp_path / "z", "JOBS_DIR": tmp_path / "jobs"}.items():
        monkeypatch.setenv(k, str(v))
    from tools.places.studio.server import make_app

    async def go():
        async with TestClient(TestServer(make_app())) as c:
            body = tablet_batch() | {"rev": 0, "client_token": "tok1"}
            r = await c.put("/api/place/helstrom/saves/autosave", json=body)
            assert r.status == 200, await r.text()
            again = await c.put("/api/place/helstrom/saves/autosave", json=body)   # a retry stores nothing twice
            assert (await again.json())["kept"] == "repeat"
            stored = json.loads((out / "autosave" / "helstrom.json").read_text())
            assert stored["rev"] == 1
            assert stored["ops"][0]["after"]["pos"][:2] == [-30180.5 - 8 * U, -633400.25 + 166 * U]
            far = tablet_batch() | {"rev": 1}
            far["ops"][0]["after"]["pos"] = [5_000_000, 0, 0]
            r = await c.put("/api/place/helstrom/saves/autosave", json=far)
            assert r.status == 409 and (await r.json()).get("quarantined")
            # a save at a revision the server has moved on from (a tab that opened another place first, 28 November):
            # refused, kept whole with its reason, and logged
            stale = tablet_batch() | {"rev": 23, "frame": frames.stamp(MOVE)}
            r = await c.put("/api/place/helstrom/saves/autosave", json=stale)
            j = await r.json()
            assert r.status == 409 and j["kept"].endswith(".json")
            kept = json.loads((out / "quarantine" / "helstrom" / j["kept"]).read_text())
            assert [o["id"] for o in kept["body"]["ops"]] == [o["id"] for o in stale["ops"]] and "another tab" in kept["why"]
            r = await c.post("/api/held", json={"browser": "tablet-1", "places": {
                "outpost-m11-m63": {"saves": 1, "ops": 23, "since": "2026-11-24T10:00:00Z"}}})
            assert r.status == 200
            assert (await (await c.get("/api/status")).json())["frame"]["pos"] == [MOVE[0] * U, MOVE[1] * U]
            _bundle(out, "ground", (0, 0))   # built before the move: the page is told, and will not edit on it
            meta = await (await c.get("/api/bundle/ground.helstrom/bundle.json")).json()
            assert meta["frame"]["pos"] == [0, 0] and meta["frame_now"]["pos"] == [MOVE[0] * U, MOVE[1] * U]
            _bundle(out, "ground", MOVE)
            meta = await (await c.get("/api/bundle/ground.helstrom/bundle.json")).json()
            assert meta["frame"] == meta["frame_now"]
    asyncio.run(go())
    from tools.places.studio import held
    said = held.lines(out, "outpost-m11-m63")
    assert len(said) == 1 and "23 ops" in said[0] and "since 2026-11-24" in said[0]
    log = [json.loads(x) for x in (out / "studio-writes.log").read_text().splitlines()]
    assert [(r["kind"], r["status"]) for r in log if r["place"] == "helstrom"] == [
        ("autosave", 200), ("autosave", 200), ("autosave", 409), ("autosave", 409)]
    assert all(r["bytes"] > 0 for r in log) and "another tab" in log[3]["reason"]
    from tools.places import held as held_cli
    monkeypatch.setattr(held_cli, "OUT", out)
    assert any("autosave refused" in x and "another tab" in x for x in held_cli.refused_writes("helstrom"))


def test_a_view_only_spot_of_bare_ground_tells_its_frame_by_its_ring(tmp_path):
    """look --world on ground with no laid piece (route 335's start, 2026-12-20): no refs, so the extent is the ring,
    and the spot's ground bundle is told the world's frame now, so its page opens."""
    import json as _j
    from tools.places.studio import frames as Fr
    pd = tmp_path / "world.212800_170400"
    (pd / "spaces" / "exterior").mkdir(parents=True)
    (pd / "spaces" / "exterior" / "refs.jsonl").write_text("")
    (pd / "place.json").write_text(_j.dumps({"view_only": True, "look_ring": {"centre": [212800.0, 170450.0], "radius_m": 120.0}}))
    assert Fr.extent(pd) == (212800.0 - 8400, 170450.0 - 8400, 212800.0 + 8400, 170450.0 + 8400)
    (pd / "place.json").write_text(_j.dumps({"view_only": True}))
    assert Fr.extent(pd) is None
