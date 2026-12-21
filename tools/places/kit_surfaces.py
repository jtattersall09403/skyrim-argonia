"""Adapt a workshop fixed STAT's measured support to the existing layout solver.

Only room-local metre coordinates, one explicitly selected support polygon per
loose item. The workshop's receipt and room atlas must be the same revision.
The imported static and each loose item's native record/NIF must be explicitly
resolved and measured before generation of any staged edits.

This module owns no geometry solver, asset discovery, plugin write or game
activation. It compiles a relation, reuses finish_items/layout and checks the
result on the chosen support. See docs/design/kit-surfaces.md.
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


def _room_context(room_dir):
    """Read both room records and hash each actual atlas stream once per gate."""
    room_dir = Path(room_dir)
    atlas = room_dir / "atlas"
    paths = [atlas / name for name in ("city.json", "city0.bin", "city1.bin")]
    room = _read(room_dir / "room.json")
    city_bytes = paths[0].read_bytes()
    city = json.loads(city_bytes)
    # layout_kit reads index.json, while the intake exposes room.json.
    indexed = [r for r in _read(room_dir.parent / "index.json").values() if r["shell"] == room["shell"]]
    _require(indexed == [room], "room index stale or ambiguous")
    combined = hashlib.sha256(city_bytes)
    hashes = [hashlib.sha256(city_bytes).hexdigest()]
    for path in paths[1:]:
        digest = hashlib.sha256()
        with path.open("rb") as f:
            for data in iter(lambda: f.read(1 << 20), b""):
                combined.update(data)
                digest.update(data)
        hashes.append(digest.hexdigest())
    _require(room.get("revision") == combined.hexdigest(), "room revision changed; rebuild and remeasure")
    return room, city, hashes


def _piece_at(city, fixture):
    pose = _array(fixture["pose"], (4,), "non-finite fixture pose")
    rows = [r for r in city["layout"] if _near(r[1:5], pose)]
    _require(len(rows) == 1 and _near(rows[0][6:9], [1, 1, 1]), "fixture pose/scale differs from atlas")
    piece = rows[0][0]
    _require(piece in city["pieces"], "fixture missing from atlas")
    return piece, pose


def _surface_rows(fixture):
    """One legacy top or several individually identified board surfaces."""
    _require(("surface" in fixture) != ("surfaces" in fixture), "ambiguous fixture surfaces")
    rows = fixture["surfaces"] if "surfaces" in fixture else [fixture["surface"]]
    _require(isinstance(rows, list) and rows, "fixture has no named surfaces")
    names = [r["id"] for r in rows]
    _require(all(isinstance(n, str) and re.fullmatch(r"[A-Za-z0-9_-]+", n) for n in names)
             and len(names) == len(set(names)), "invalid or duplicate surface IDs")
    return dict(zip(names, rows))


def _thorn_room(shell):
    return shell.casefold().startswith(("homethorn_", "thorn_"))


def _record_hash(record):
    data = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def _check_guard(context, fixture, piece, native, readback, guard):
    """Verify the workshop's independently archived fixture and both exported cuts."""
    room, _, hashes = context
    _require(isinstance(guard, dict) and type(guard.get("schema")) is int and guard["schema"] == 1
             and isinstance(guard.get("fixtures"), dict), "missing or invalid workshop fixture guard")
    _require(guard.get("readbackSHA256") == _record_hash(readback), "stale guarded native readback")
    shell, revision = room["shell"], room["revision"]
    mid = [r for r in readback["meshes"].values()
           if r.get("room") == shell and r.get("roomRevision") == revision and r.get("piece") == piece
           and r["atlas"] == hashes[0] and r["mesh"] == hashes[2] and r["collisionTriangles"] == 0]
    _require(native.get("room") == shell and native.get("roomRevision") == revision
             and native.get("piece") == piece and len(mid) == 1 and _hex(mid[0]["sha256"])
             and mid[0]["triangles"] == fixture["measurements"]["assembled"]["1"]["triangles"],
             "missing or mismatched guarded near/mid pair")
    digest = _record_hash(fixture)
    entry = guard["fixtures"].get(shell + "/" + fixture["id"])
    _require(entry == dict(piece=piece, revision=revision, fixtureSHA256=digest,
                           near=native["sha256"], mid=mid[0]["sha256"]), "stale guarded fixture or export")
    return digest


def inspect(room_dir, fixture, readback, surface_id=None, *, guard=None):
    """Inspect the actual built room and selected measurement receipt, read-only."""
    return _inspect(_room_context(room_dir), fixture, readback, surface_id=surface_id, guard=guard)


def _inspect(context, fixture, readback, *, require_piece=False, surface_id=None, guard=None):
    """Validate a fixture using the shared, hashed room context."""
    room, city, hashes = context
    fixtures = [row for row in room.get("fixedFurnishings", []) if row["id"] == fixture["id"]]
    _require(fixtures == [fixture], "stale or ambiguous fixed furniture handoff")
    # sourceAtlas is the city.json *before* the fixture was added by the
    # physical trial, not a hash of the completed room. Preserve it as
    # provenance; current room/mesh bytes are verified independently above
    # and against the native export receipt below.
    _require(fixture["geometry"] == "STAT" and _hex(fixture["sourceAtlas"]), "unproved fixed support")
    # Local origin is the actual seated stock origin; no centred bounds guess.
    piece, pose = _piece_at(city, fixture)

    surfaces = _surface_rows(fixture)
    multiple = "surfaces" in fixture
    if surface_id is None:
        _require(len(surfaces) == 1, "select a named support surface")
        surface_id = next(iter(surfaces))
    _require(surface_id in surfaces, "unknown support")
    surface = surfaces[surface_id]
    _require(surface["signature"] == "STAT" and not surface["movingParts"]
             and surface["fixtureAnimation"] is None, "unsupported moving or interactive fixture")
    top = float(surface["supportZ"])
    clear = float(surface["clearHeightMetres"])
    _require(math.isfinite(top) and top > 0 and math.isfinite(clear) and clear >= (.02 if multiple else .65),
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
        t = surface["topRayRanges"][mode] if multiple else m
        nums = _array([f["min"], f["max"], t["maxTopDelta"], m["maxPossibleFootGap"],
                       above["minClearHeight"], m["maxTopDelta"]], (6,), "nonfinite support measurement")
        lo, hi, delta, gap, head, worst = nums
        _require(f["samples"] >= 5 and m["footSamples"] >= 5 and t["topSamples"] >= 5
                 and above["samples"] >= 5 and lo <= hi and lo <= pose[2] + SEAT_TOL
                 and hi <= pose[2] + SEAT_TOL and pose[2] - lo <= .028
                 and 0 <= delta <= worst + 1e-9 and 0 <= worst <= TOP_TOL and -.028 <= gap <= SEAT_TOL
                 and head >= clear - 1e-6, "invalid floor bearing, planar top or headroom")

    # Use the exact native export receipt; a near mesh must retain collision.
    atlas_hash, mesh_hash = hashes[:2]
    candidates = [r for r in readback["meshes"].values()
                  if r["atlas"] == atlas_hash and r["mesh"] == mesh_hash
                  and (guard is None or r.get("room") == room["shell"])
                  and r.get("piece", None if require_piece else piece) == piece
                  and r["collisionTriangles"] > 0]
    _require(len(candidates) == 1, "missing/ambiguous near SSE readback for built room")
    native = candidates[0]
    _require(_hex(native["sha256"]) and native["triangles"] == proof["assembled"]["0"]["triangles"]
             and native["collisionTriangles"] == proof["assembled"]["collision"]["triangles"]
             and math.isfinite(native["maxSupportDeltaMetres"])
             and 0 <= native["maxSupportDeltaMetres"] <= TOP_TOL, "changed native static/readback top")
    if multiple:
        deltas = native.get("supportDeltasMetres")
        _require(isinstance(deltas, dict) and set(deltas) == set(surfaces)
                 and all(math.isfinite(v) and 0 <= v <= native["maxSupportDeltaMetres"] + 1e-9
                         for v in deltas.values()), "missing/invalid per-board native readback")
    user = _array(fixture["user"], (4,), "invalid user station")
    facing = _array(fixture["userFacingRoomXYZ"], (3,), "invalid user direction")
    _require(_near(facing, R @ [0, 1, 0]), "stale use direction")
    # The exact check (rather than a rounded layout-plan datum) is authoritative.
    checks = [k for k, v in room["checks"].items() if _near(v[:3], user[:3])]
    _require(len(checks) == 1, "missing/ambiguous fixture access datum")
    _require(abs(user[2] - pose[2]) <= SEAT_TOL, "access is not seated at fixture level")
    fixture_hash = None
    if guard is not None or _thorn_room(room["shell"]):
        fixture_hash = _check_guard(context, fixture, piece, native, readback, guard)
        _require(fixture_hash == _record_hash(fixtures[0]), "guarded room fixture differs from handoff")
    return dict(room=room["shell"], revision=room["revision"], fixture=fixture, surface=surface_id,
                fixture_sha256=fixture_hash,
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
    if request["place"].casefold() == "thorn" or support.get("fixture_sha256") is not None:
        _require(support.get("fixture_sha256") == _record_hash(support["fixture"]), "unguarded or stale fixture")
    _require(request["surface"] == support["surface"], "unknown support")
    _require(request["things"] and set(locks) == set(request["assets"])
             == {r["asset"] for r in request["things"]}, "missing or extra asset choices")
    pose, R = support["pose"], _yaw(support["pose"][3])
    items, audit = [], {}
    for row in request["things"]:
        _require(set(row) <= {"id", "asset", "owner", "why", "polygon", "where", "turn_own"},
                 "unsupported fields; specify polygon, relative fractions and turn")
        key = row["id"]
        _require(isinstance(key, str) and re.fullmatch(r"[A-Za-z0-9_-]+", key)
                 and key not in audit and row["owner"] and row["why"], "duplicate/invalid item or unresolved purpose/custody")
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


def _batch_groups(request):
    """Check shape of the whole-room authoring request before compiling it."""
    _require(set(request) == {"place", "room", "scope", "assets", "supports"},
             "invalid room batch fields")
    for k in ("place", "room"):
        _require(isinstance(request[k], str) and re.fullmatch(r"[A-Za-z0-9_-]+", request[k]),
                 f"invalid {k}")
    _require(isinstance(request["scope"], str) and request["scope"].strip(), "missing authored scope")
    _require(isinstance(request["assets"], dict) and request["assets"]
             and isinstance(request["supports"], list) and request["supports"], "empty room batch")
    pairs, ids, aliases = {}, set(), set()
    for g in request["supports"]:
        _require(isinstance(g, dict) and set(g) == {"fixture", "surface", "things"},
                 "invalid support group")
        f = g["fixture"]
        surface = g["surface"]
        _require(isinstance(f, str) and re.fullmatch(r"[A-Za-z0-9_-]+", f)
                 and isinstance(surface, str) and re.fullmatch(r"[A-Za-z0-9_-]+", surface)
                 and (f, surface) not in pairs and isinstance(g["things"], list)
                 and g["things"], "empty/duplicate support group")
        for row in g["things"]:
            key = row["id"]
            _require(isinstance(key, str) and re.fullmatch(r"[A-Za-z0-9_-]+", key)
                     and key not in ids, "duplicate/invalid item id across supports")
            ids.add(key)
            aliases.add(row["asset"])
        pairs[(f, surface)] = g
    _require(aliases == set(request["assets"]), "missing or unused asset in room batch")
    from collections import Counter
    counts = Counter(f for f, _ in pairs)
    return {f if counts[f] == 1 else f + ":" + surface: g for (f, surface), g in pairs.items()}


def inspect_batch(room_dir, request, handoffs, readback, *, guard=None):
    """One room context, exact selected fixture set, many independently proved supports."""
    groups = _batch_groups(request)
    _require(request["place"].casefold() != "thorn" or guard is not None, "Thorn requires a workshop fixture guard")
    fixtures = {g["fixture"] for g in groups.values()}
    _require(isinstance(handoffs, dict) and set(handoffs) == fixtures, "missing or extra fixture handoffs")
    _require(all(handoffs[f]["id"] == f for f in fixtures), "mismatched handoff id")
    context = _room_context(room_dir)
    _require(context[0]["shell"] == request["room"], "wrong room for support batch")
    # Multiple distinct pieces in a single atlas share atlas/mesh hashes;
    # expect explicit piece-labelled native rows to disambiguate them.
    instances = [_piece_at(context[1], h) for h in handoffs.values()]
    for n, (_, pose) in enumerate(instances):
        _require(not any(_near(pose, earlier) for _, earlier in instances[:n]), "duplicate fixture pose")
    labelled = len({piece for piece, _ in instances}) > 1
    return {key: _inspect(context, handoffs[g["fixture"]], readback, require_piece=labelled,
                          surface_id=g["surface"], guard=guard) for key, g in groups.items()}


def compile_batch(supports, request, locks):
    """Reuse the per-support compiler; one complete standard room manifest."""
    groups = _batch_groups(request)
    _require(set(supports) == set(groups) and set(locks) == set(request["assets"]),
             "missing or extra support/asset choices")
    items, audit = [], {}
    for f, group in groups.items():
        assets = sorted({t["asset"] for t in group["things"]})
        local_req = {**group, **{k: request[k] for k in ("place", "room", "scope")},
                     "assets": {a: request["assets"][a] for a in assets}}
        doc, check = compile_room(supports[f], local_req, {a: locks[a] for a in assets})
        items.extend(doc["spaces"][request["room"]]["things"])
        audit[f] = check
    return dict(schema=1, place=request["place"], scope=request["scope"], assets=request["assets"],
                spaces={request["room"]: dict(things=items)}), audit


def check_batch(supports, audit, solved):
    """Every item must be present exactly once, on its own named support."""
    expected = {i for a in audit.values() for i in a}
    _require(set(supports) == set(audit) and expected and sum(map(len, audit.values())) == len(expected),
             "invalid support audit")
    rows = solved["things"]
    _require(solved["verdict"] == "clear" and len(rows) == len(expected)
             and {r["id"] for r in rows} == expected, "layout not clear or missing/extra items")
    by_id = {r["id"]: r for r in rows}
    for f, check in audit.items():
        check_solved(supports[f], check, dict(solved, things=[by_id[i] for i in check]))


def _binding_choices(groups, bindings):
    _require(isinstance(bindings, dict) and set(bindings) == {g["fixture"] for g in groups.values()},
             "missing or extra fixed STAT bindings")
    refs = []
    for f, b in bindings.items():
        _require(isinstance(b, dict) and isinstance(b.get("ref"), str) and b["ref"].strip()
                 and isinstance(b.get("choice"), dict) and b["choice"].get("base")
                 and isinstance(b["choice"].get("measured"), dict)
                 and _hex(b["choice"]["measured"].get("nif_sha256")), f"{f}: unresolved fixed STAT binding")
        refs.append(b["ref"])
    _require(len(set(refs)) == len(refs), "two fixture bindings use the same native reference")
    return {f: b["choice"] for f, b in bindings.items()}


def stage_room(request, handoffs, readback, locks, bindings, output, *, legacy=False, guard=None):
    """Stage the whole room once; no fixture-specific session or partial batch."""
    groups = _batch_groups(request)
    if request["place"].casefold() == "thorn" or _thorn_room(request["room"]):
        _require(guard is not None, "Thorn requires a workshop fixture guard")
        _require(isinstance(handoffs, dict) and handoffs
                 and all(isinstance(h, dict) and h.get("additionalUseConfirmed") is True for h in handoffs.values()),
                 "Thorn trial fixtures may be measured but cannot stage placements")
    fixed_choices = _binding_choices(groups, bindings)
    target = Path(output)
    _require(target.parent.is_dir(), "output parent must exist")
    _require(not target.exists() and not target.is_symlink(), "choose a fresh output")
    # Heavy machine-specific imports are lazy so receipt inspection and unit
    # tests need no installed game assets, catalogue, or live studio.
    from tools.places import draft_bundle, kit_bindings, kit_intake, layout, use_space
    from tools.places.look.scene import Scene
    from tools.places.heavy_lock import heavy_lock
    from types import SimpleNamespace
    # Import the existing city-side stager; do not implement another one.
    sys.path.insert(0, str(kit_intake.KIT_REPO / "tools"))
    import finish_items
    with heavy_lock("places layout kit fixed surfaces"):
        roomdir = kit_intake.room_dir(request["place"], request["room"])
        _require(roomdir is not None, "kit room isn't staged")
        supports = inspect_batch(roomdir, request, handoffs, readback, guard=guard)
        catalogue = draft_bundle.catalogue()
        kit_bindings.verify(fixed_choices, catalogue)
        place, room = request["place"], request["room"]

        def verify_scene(proof, cat, ops):
            sc = Scene(place, ops or None, space=room)
            refs = sc.refs if isinstance(sc.refs, dict) else {r["id"]: r for r in sc.refs}
            seen = set()
            for support in proof.values():
                f = support["fixture"]["id"]
                if f not in seen:
                    verify_native(support, bindings[f], cat, refs)
                    seen.add(f)

        before = layout.session_ops(place)
        snapshot = finish_items.digest(before)
        verify_scene(supports, catalogue, before)
        # finish_items.stage verifies measured loose choices against the
        # catalogue before invoking layout.check. Compile budgets only.
        doc, audit = compile_batch(supports, request, locks)
        finish_items.validate(doc, place, layout)
        session = SimpleNamespace(catalogue=draft_bundle.catalogue, markers=use_space.markers,
                                  verify=kit_bindings.verify)
        # The normal stager's review is provisional until every exact
        # support is checked. Publish only one complete, nonempty directory.
        with tempfile.TemporaryDirectory(dir=target.parent) as td:
            tmp = Path(td) / "complete"
            tmp.mkdir()
            finish_items.stage(doc, locks, layout, tmp, session, kit_intake.room_dir)
            check_batch(supports, audit, _read(tmp / room / "solved.json"))
            review = _read(tmp / "review.json")
            _require(len(review["spaces"]) == 1 and review["spaces"][0]["space"] == room
                     and any(op["op"] == "ref.add" for op in review["spaces"][0]["ops"]),
                     "no new room edits; no stage published")
            after = inspect_batch(roomdir, request, handoffs, readback, guard=guard)
            _require(all(after[f]["revision"] == supports[f]["revision"] for f in groups),
                     "room atlas changed during layout")
            fresh = draft_bundle.catalogue()
            kit_bindings.verify(locks, fresh)
            kit_bindings.verify(fixed_choices, fresh)
            ops = layout.session_ops(place)
            verify_scene(after, fresh, ops)
            _require(finish_items.digest(ops) == review["session"] == snapshot, "studio changed during layout")
            revisions = {s["revision"] for s in supports.values()}
            receipt = dict(handoffs=handoffs, bindings=bindings, atlas_revision=revisions.pop(), audit=audit)
            if legacy:
                f, = groups
                receipt = dict(handoff=handoffs[f], binding=bindings[f],
                               atlas_revision=supports[f]["revision"], audit=audit[f])
            if guard is not None:
                receipt["fixtureGuardSHA256"] = _record_hash(guard)
            (tmp / "surface.json").write_text(json.dumps(receipt, indent=2, allow_nan=False)+"\n")
            _require(not target.exists() and not target.is_symlink(), "output appeared during solve")
            tmp.rename(target)


def stage(request, handoff, readback, locks, binding, output, *, guard=None):
    """Compatibility wrapper for a single fixture; multi-fixture maps use supports."""
    if "supports" in request:
        stage_room(request, handoff, readback, locks, binding, output, guard=guard)
    else:
        _require(set(request) == {"place", "room", "scope", "assets", "fixture", "surface", "things"},
                 "invalid single support request")
        group = {k: request[k] for k in ("fixture", "surface", "things")}
        batch = {k: request[k] for k in ("place", "room", "scope", "assets")}
        batch["supports"] = [group]
        f = group["fixture"]
        stage_room(batch, {f: handoff}, readback, locks, {f: binding}, output, legacy=True, guard=guard)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("request", type=Path)
    p.add_argument("handoff", type=Path, help="one unchanged fixedFurnishing record, or object keyed by fixture id")
    p.add_argument("readback", type=Path)
    p.add_argument("bindings", type=Path, help="reviewed loose-item choices, measured by kit_bindings")
    p.add_argument("fixture_binding", type=Path, help="reviewed STAT choice and existing imported ref id, or object keyed by fixture id")
    p.add_argument("--guard", type=Path, help="independent workshop fixture guard JSON, required for Thorn")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    try:
        stage(_read(a.request), _read(a.handoff), _read(a.readback), _read(a.bindings),
              _read(a.fixture_binding), a.out, guard=_read(a.guard) if a.guard else None)
    except (ValueError, OSError, TypeError, KeyError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()

