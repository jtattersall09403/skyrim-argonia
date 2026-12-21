"""Adapt a workshop fixed STAT's measured support to the existing layout solver.

Only room-local metre coordinates, one explicitly selected support polygon per
loose item. The workshop's receipt and room atlas must be the same revision.
The imported static and each loose item's native record/NIF must be explicitly
resolved and measured before generation of any staged edits.

This module owns no geometry solver, asset discovery, plugin write or game
activation. It compiles a relation, reuses finish_items/layout and checks the
result on the chosen support. See docs/kit-surfaces.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import tempfile

import numpy as np

UNITS = 70.0
TOP_TOL = .0015
SEAT_TOL = .015
RESULT_TOL = .002
EDGE_MARGIN = .005


def _require(ok, msg):
    if not ok:
        raise ValueError(msg)


def _read(path):
    return json.loads(Path(path).read_text())


def _hash(*paths):
    # Same streaming, ordered byte digest as workshop roomcheck.digest.
    h = hashlib.sha256()
    for path in paths:
        with path.open("rb") as f:
            for data in iter(lambda: f.read(1 << 20), b""):
                h.update(data)
    return h.hexdigest()


def _array(value, shape, label):
    a = np.asarray(value, dtype=float)
    _require(a.shape == shape and np.isfinite(a).all(), label)
    return a


def _yaw(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def _hex(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value)


def _near(a, b, tol=1e-6):
    return np.allclose(a, b, rtol=0, atol=tol)


def _edges(q):
    return np.roll(q, -1, axis=0) - q


def _cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def _convex(q):
    e = _edges(q)
    turns = _cross(e, np.roll(e, -1, axis=0))
    return (turns > 1e-8).all() or (turns < -1e-8).all()


def _inside(q, points, margin=EDGE_MARGIN):
    e = _edges(q)
    d = _cross(e[:, None], points[None] - q[:, None]) / np.linalg.norm(e, axis=1)[:, None]
    return bool(np.all(d >= margin) or np.all(d <= -margin))


def inspect(room_dir, fixture, readback):
    """Inspect the actual built room and its measurement receipt, read-only.

    This intentionally cannot stage references. Stale atlas bytes, ambiguous
    fixture pose, invalid floor, unsupported top, incomplete native readback
    or nonmatching handoff all refuse before the ordinary layout check.
    """
    room_dir = Path(room_dir)
    atlas = room_dir / "atlas"
    paths = [atlas / name for name in ("city.json", "city0.bin", "city1.bin")]
    room, city = _read(room_dir / "room.json"), _read(paths[0])
    # layout_kit reads index.json, while the intake exposes room.json.
    # Both must describe exactly this current room.
    indexed = [r for r in _read(room_dir.parent / "index.json").values() if r["shell"] == room["shell"]]
    _require(indexed == [room], "room index stale or ambiguous")
    _require(room.get("revision") == _hash(*paths), "room revision changed; rebuild and remeasure")
    fixtures = [row for row in room.get("fixedFurnishings", []) if row["id"] == fixture["id"]]
    _require(fixtures == [fixture], "stale or ambiguous fixed furniture handoff")
    # sourceAtlas is the city.json *before* the fixture was added by the
    # physical trial, not a hash of the completed room. Preserve it as
    # provenance; current room/mesh bytes are verified independently above
    # and against the native export receipt below.
    _require(fixture["geometry"] == "STAT" and _hex(fixture["sourceAtlas"]), "unproved fixed support")
    pose = _array(fixture["pose"], (4,), "non-finite fixture pose")
    # Local origin is the actual seated stock origin; no centred bounds guess.
    rows = [r for r in city["layout"] if _near(r[1:5], pose)]
    _require(len(rows) == 1 and _near(rows[0][6:9], [1, 1, 1]), "fixture pose/scale differs from atlas")
    piece = rows[0][0]
    _require(piece in city["pieces"], "fixture missing from atlas")

    surface = fixture["surface"]
    _require(surface["signature"] == "STAT" and not surface["movingParts"]
             and surface["fixtureAnimation"] is None, "unsupported moving or interactive fixture")
    top = float(surface["supportZ"])
    clear = float(surface["clearHeightMetres"])
    _require(math.isfinite(top) and top > 0 and math.isfinite(clear) and clear >= .65,
             "unsupported surface height/headroom")
    _require(_near(surface["roomSupportZ"], pose[2] + top), "support height differs from fixture frame")
    R = _yaw(pose[3])
    local, world = [], []
    for p, room_p in zip(surface["polygons"], surface["roomPolygons"], strict=True):
        q = _array(p, (4, 3), "invalid local support polygon")
        rq = _array(room_p, (4, 3), "invalid room support polygon")
        _require(_convex(q[:, :2]) and _near(q[:, 2], top)
                 and _near(q @ R.T + pose[:3], rq), "nonplanar, invalid or stale support polygon")
        local.append(q[:, :2])
        world.append(rq[:, :2])
    _require(bool(local), "no support polygons")

    proof = fixture["measurements"]
    _require(proof["clearance"] == "clear", "fixture does not have clear access")
    for mode in ("0", "1", "collision"):
        f, m, above = proof["floors"][mode], proof["assembled"][mode], surface["overheadRayRanges"][mode]
        nums = _array([f["min"], f["max"], m["maxTopDelta"], m["maxPossibleFootGap"],
                       above["minClearHeight"]], (5,), "nonfinite support measurement")
        lo, hi, delta, gap, head = nums
        _require(f["samples"] >= 5 and m["footSamples"] >= 5 and m["topSamples"] >= 5
                 and above["samples"] >= 5 and lo <= hi and lo <= pose[2] + SEAT_TOL
                 and hi <= pose[2] + SEAT_TOL and pose[2] - lo <= .028
                 and 0 <= delta <= TOP_TOL and -.028 <= gap <= SEAT_TOL
                 and head >= clear - 1e-6, "invalid floor bearing, planar top or headroom")

    # Use the exact native export receipt; a near mesh must retain collision.
    atlas_hash, mesh_hash = _hash(paths[0]), _hash(paths[1])
    candidates = [r for r in readback["meshes"].values()
                  if r["atlas"] == atlas_hash and r["mesh"] == mesh_hash
                  and r.get("piece", piece) == piece
                  and r["collisionTriangles"] > 0]
    _require(len(candidates) == 1, "missing/ambiguous near SSE readback for built room")
    native = candidates[0]
    _require(_hex(native["sha256"]) and native["triangles"] == proof["assembled"]["0"]["triangles"]
             and native["collisionTriangles"] == proof["assembled"]["collision"]["triangles"]
             and math.isfinite(native["maxSupportDeltaMetres"])
             and 0 <= native["maxSupportDeltaMetres"] <= TOP_TOL, "changed native static/readback top")
    user = _array(fixture["user"], (4,), "invalid user station")
    facing = _array(fixture["userFacingRoomXYZ"], (3,), "invalid user direction")
    _require(_near(facing, R @ [0, 1, 0]), "stale use direction")
    # The exact check (rather than a rounded layout-plan datum) is authoritative.
    checks = [k for k, v in room["checks"].items() if _near(v[:3], user[:3])]
    _require(len(checks) == 1, "missing/ambiguous fixture access datum")
    _require(abs(user[2] - pose[2]) <= SEAT_TOL, "access is not seated at fixture level")
    return dict(room=room["shell"], revision=room["revision"], fixture=fixture,
                piece=piece, pose=pose, local=local, world=world, top=pose[2] + top,
                clear=clear, datum="check:" + checks[0], datum_xyz=user[:3],
                nif_sha256=native["sha256"])


def verify_native(support, binding, catalogue, refs):
    """Verify the explicitly resolved imported static, without changing its handoff."""
    choice = binding["choice"]
    ref = refs.get(binding["ref"])
    base = choice["base"]
    row = catalogue.get(base)
    _require(row and row.get("type") == "STAT", "fixture requires reviewed STAT")
    _require(choice["measured"]["nif_sha256"] == support["nif_sha256"],
             "imported static is not the measured workshop export")
    fid = support["fixture"]
    _require(fid.get("actualForm") in (None, base), "fixture's resolved form differs")
    _require(ref and not ref.get("removed") and ref.get("base") == base and ref.get("kind") == "static"
             and ref.get("kit", {}).get("room") == support["room"], "fixture absent or replaced in scene")
    pose = support["pose"]
    _require(_near(ref["pos"], pose[:3]*UNITS, .03) and _near(ref["rot"][:2], [0, 0], .0001)
             and abs((ref["rot"][2] + pose[3] + math.pi) % (2*math.pi) - math.pi) < .0001
             and abs(float(ref["scale"]) - 1) <= .0001, "fixture moved, turned or scaled in scene")


def _footprint(size, x, y, a):
    w, d = np.asarray(size[:2]) / 2
    local = np.array([[-w, -d, 0], [w, -d, 0], [w, d, 0], [-w, d, 0]])
    return (local @ _yaw(a).T)[:, :2] + [x, y]


def compile_room(support, request, locks):
    """Compile requested local polygon-relative locations to ordinary on-room relations.

    The conservative budget checks every rotated asset bounding-footprint
    corner and the whole height. The existing layout still judges actual
    triangles, collisions, access and routes for all things together.
    """
    _require(request["room"] == support["room"] and request["fixture"] == support["fixture"]["id"],
             "wrong room or fixture request")
    _require(request["surface"] == support["fixture"]["surface"]["id"], "unknown support")
    _require(request["things"] and set(locks) == set(request["assets"]), "missing or extra asset choices")
    pose, R = support["pose"], _yaw(support["pose"][3])
    items, audit = [], {}
    for row in request["things"]:
        _require(set(row) <= {"id", "asset", "owner", "why", "polygon", "where", "turn_own"},
                 "unsupported fields; specify polygon, relative fractions and turn")
        key = row["id"]
        _require(key not in audit and row["owner"] and row["why"], "duplicate item or unresolved purpose/custody")
        ix = row["polygon"]
        _require(type(ix) is int and 0 <= ix < len(support["local"]), "unknown polygon")
        spec = request["assets"][row["asset"]]
        _require(spec["use"] == "take", "loose objects only; native furniture/container belongs in native plan")
        size = _array(locks[row["asset"]]["measured"]["size_m"], (3,), "invalid measured loose mesh")
        _require((size > 0).all() and size[2] + EDGE_MARGIN <= support["clear"], "item won't fit over surface")
        uv = _array(row["where"], (2,), "invalid polygon fractions")
        _require((uv >= 0).all() and (uv <= 1).all(), "outside polygon fractions")
        q = support["local"][ix]
        # The four authored ordered corners are bilinearly interpolated.
        u, v = uv
        p = (1-v)*((1-u)*q[0] + u*q[1]) + v*((1-u)*q[3] + u*q[2])
        xy = (R @ [*p, 0])[:2] + pose[:2]
        a = pose[3] + math.radians(float(row.get("turn_own", 0)))
        _require(math.isfinite(a) and _inside(support["world"][ix], _footprint(size, *xy, a)),
                 "asset footprint crosses authored support edge")
        # Existing relation keeps the exact measured room floor datum. It
        # computes the bearing from real triangles, not from the supplied Z.
        d = xy - support["datum_xyz"][:2]
        items.append(dict(id=key, asset=row["asset"], owner=row["owner"], why=row["why"],
                          on="room", near=support["datum"], d=d.tolist(),
                          height=support["top"] - support["datum_xyz"][2],
                          support_z_m=support["top"], turn=math.degrees(a)))
        audit[key] = dict(polygon=ix, where=uv.tolist(), xy=xy.tolist(), angle=a, size=size.tolist())
    doc = dict(schema=1, place=request["place"], scope=request["scope"],
               assets=request["assets"], spaces={request["room"]: dict(things=items)})
    return doc, audit


def check_solved(support, audit, solved):
    """Require every resulting pose to stay on its exact authored polygon."""
    _require(solved["room"] == support["room"] and solved["verdict"] == "clear", "layout not clear")
    placed = solved["things"]
    _require(len(placed) == len(audit) and {r["id"] for r in placed} == set(audit), "layout missing/extra items")
    for r in placed:
        want = audit[r["id"]]
        x, y, z, a = _array(r["position"], (4,), "invalid solved pose")
        _require(r["result"] == "PLACED" and _near([x, y], want["xy"], RESULT_TOL)
                 and abs(z - (support["top"] + .003)) <= RESULT_TOL
                 and abs((a - want["angle"] + math.pi) % (2*math.pi) - math.pi) < .002
                 and z + want["size"][2] <= support["top"] + support["clear"]
                 and _inside(support["world"][want["polygon"]], _footprint(want["size"], x, y, a)),
                 f"{r['id']}: returned pose left reviewed support")


def stage(request, handoff, readback, locks, binding, output):
    # Heavy machine-specific imports are lazy so receipt inspection and unit
    # tests need no installed game assets, catalogue, or live studio.
    from tools.places import draft_bundle, kit_bindings, kit_intake, layout, use_space
    from tools.places.look.scene import Scene
    from tools.places.heavy_lock import heavy_lock
    from types import SimpleNamespace
    # Import the existing city-side stager; do not implement another one.
    sys.path.insert(0, str(kit_intake.KIT_REPO / "tools"))
    import finish_items
    target = Path(output)
    _require(target.parent.is_dir(), "output parent must exist")
    _require(not target.exists() and not target.is_symlink(), "choose a fresh output")
    with heavy_lock("places layout kit fixed surfaces"):
        roomdir = kit_intake.room_dir(request["place"], request["room"])
        _require(roomdir is not None, "kit room isn't staged")
        support = inspect(roomdir, handoff, readback)
        catalogue = draft_bundle.catalogue()
        kit_bindings.verify(locks, catalogue)
        kit_bindings.verify({"fixed-STAT": binding["choice"]}, catalogue)

        def verify_scene():
            sc = Scene(request["place"], layout.session_ops(request["place"]) or None, space=request["room"])
            refs = sc.refs if isinstance(sc.refs, dict) else {r["id"]: r for r in sc.refs}
            verify_native(support, binding, catalogue, refs)
        verify_scene()
        doc, audit = compile_room(support, request, locks)
        finish_items.validate(doc, request["place"], layout)
        session = SimpleNamespace(catalogue=draft_bundle.catalogue, markers=use_space.markers,
                                  verify=kit_bindings.verify)
        # The normal stager's review is provisional until the exact support
        # is checked. Publish only a complete directory; never write studio.
        with tempfile.TemporaryDirectory(dir=target.parent) as td:
            tmp = Path(td) / "complete"
            tmp.mkdir()
            finish_items.stage(doc, locks, layout, tmp, session, kit_intake.room_dir)
            check_solved(support, audit, _read(tmp / request["room"] / "solved.json"))
            inspect(roomdir, handoff, readback)
            verify_scene()
            # Verify the exact scene snapshot used by the standard stager.
            _require(finish_items.digest(layout.session_ops(request["place"])) ==
                     _read(tmp / "review.json")["session"], "studio changed after layout")
            kit_bindings.verify(locks, draft_bundle.catalogue())
            kit_bindings.verify({"fixed-STAT": binding["choice"]}, draft_bundle.catalogue())
            (tmp / "surface.json").write_text(json.dumps(dict(handoff=handoff, binding=binding,
                atlas_revision=support["revision"], audit=audit), indent=2, allow_nan=False)+"\n")
            _require(not target.exists() and not target.is_symlink(), "output appeared during solve")
            tmp.rename(target)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("request", type=Path)
    p.add_argument("handoff", type=Path, help="one unchanged fixedFurnishing record")
    p.add_argument("readback", type=Path)
    p.add_argument("bindings", type=Path, help="reviewed loose-item choices, measured by kit_bindings")
    p.add_argument("fixture_binding", type=Path, help="reviewed STAT choice and existing imported ref id")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    try:
        stage(_read(a.request), _read(a.handoff), _read(a.readback), _read(a.bindings),
              _read(a.fixture_binding), a.out)
    except (ValueError, OSError, TypeError, KeyError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
