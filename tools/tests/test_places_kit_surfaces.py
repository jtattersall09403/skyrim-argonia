"""Receipt/pose boundary tests; no installed game assets or native IDs."""
from copy import deepcopy
import hashlib
import json
import math

import numpy as np
import tempfile
import unittest
from pathlib import Path

from tools.places import kit_surfaces as ks


def synthetic_guard(room, atlas, readback):
    """Simulate the workshop producer using only synthetic test inputs."""
    def digest(value):
        encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
        return hashlib.sha256(encoded.encode()).hexdigest()

    fixtures = {}
    near = {}
    pieces = ks._read(atlas/"city.json")["layout"]
    for key, row in list(readback["meshes"].items()):
        if not row["collisionTriangles"]:
            continue
        piece = row.setdefault("piece", pieces[-1][0])
        row.update(room=room["shell"], roomRevision=room["revision"])
        near[piece] = row
        item = next(h for h in room["fixedFurnishings"]
                    if any(p[0] == piece and p[1:5] == h["pose"] for p in pieces))
        readback["meshes"]["mid-"+key] = dict(row, collisionTriangles=0, sha256="5"*64,
            mesh=ks._hash(atlas/"city1.bin"), triangles=item["measurements"]["assembled"]["1"]["triangles"])
    for h in room["fixedFurnishings"]:
        piece, = (p[0] for p in pieces if p[1:5] == h["pose"])
        fixtures[room["shell"]+"/"+h["id"]] = dict(piece=piece, revision=room["revision"],
            fixtureSHA256=digest(h), near=near[piece]["sha256"], mid="5"*64)
    return dict(schema=1, fixtures=fixtures, readbackSHA256=digest(readback))


def fixture(tmp_path):
    roomdir = tmp_path / "HomeTrial"
    atlas = roomdir / "atlas"
    atlas.mkdir(parents=True)
    pose = [7.12, -3.2, 3.4012680053710938, -math.pi/2]
    # The measured alternate Ulvarys ledger envelope, 1.24 × .70 × .99.
    # Narrow support patch excludes both board grooves and edge mouldings.
    q = np.array([[-.595, -.103333333333333, .99], [.595, -.103333333333333, .99],
                  [.595, .103333333333333, .99], [-.595, .103333333333333, .99]])
    user = [6.266, -3.2, pose[2], math.pi/2]
    modes = ("0", "1", "collision")
    handoff = dict(id="DresLedgerCounter-1", geometry="STAT", actualForm=None, additionalUseConfirmed=True,
                   sourceAtlas="1"*64, pose=pose, user=user, userFacingRoomXYZ=[1, 0, 0],
                   surface=dict(id="writing-top", signature="STAT", fixtureAnimation=None,
                                movingParts=[], supportZ=.99, roomSupportZ=pose[2]+.99,
                                polygons=[q.tolist()],
                                roomPolygons=[(q @ ks._yaw(pose[3]).T+pose[:3]).tolist()],
                                clearHeightMetres=2.1,
                                overheadRayRanges={m:dict(minClearHeight=2.1,samples=165) for m in modes}),
                   measurements=dict(clearance="clear",
                       floors={m:dict(min=3.396,max=3.401268,samples=84) for m in modes},
                       assembled={m:dict(maxTopDelta=2.4e-7,maxPossibleFootGap=-.005,
                           triangles=n,footSamples=84,topSamples=165)
                           for m,n in zip(modes,[7783,700,264])}))
    # Proof protocol uses the same ordered hash as the real room. Synthetic
    # binary data test staleness, not the rendering/collision implementation.
    (atlas/"city.json").write_text(json.dumps(dict(
        layout=[["DresLedgerCounter",*pose,"trial",1,1,1]],
        pieces={"DresLedgerCounter":{}})))
    (atlas/"city0.bin").write_bytes(b"near")
    (atlas/"city1.bin").write_bytes(b"mid")
    paths=[atlas/p for p in ("city.json","city0.bin","city1.bin")]
    room = dict(shell=roomdir.name,revision=ks._hash(*paths),fixedFurnishings=[handoff],
                checks={"counter ledger access":user[:3]})

    def write():
        (roomdir/"room.json").write_text(json.dumps(room))
        (tmp_path/"index.json").write_text(json.dumps({"trial":room}))
    write()
    readback = {"meshes":{"trial.nif":dict(atlas=ks._hash(paths[0]),mesh=ks._hash(paths[1]),
                collisionTriangles=264,sha256="2"*64,triangles=7783,maxSupportDeltaMetres=2.4e-7)}}
    request = dict(place="thorn",scope="synthetic proof only",room=roomdir.name,
        fixture=handoff["id"],surface="writing-top",
        assets={"book":dict(type="BOOK",use="take",words=["book"])},
        things=[dict(id="book",asset="book",owner="test custody",why="review",
                     polygon=0,where=[.25,.5],turn_own=0)])
    locks={"book":{"measured":{"size_m":[.20,.12,.045]}}}
    guard=synthetic_guard(room,atlas,readback)
    def inspect():
        return ks.inspect(roomdir,handoff,readback,guard=guard)
    return dict(guard=guard,roomdir=roomdir,atlas=atlas,handoff=handoff,room=room,write=write,
                readback=readback,request=request,locks=locks,inspect=inspect)


class KitSurfaces(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.f=self.make(Path(tmp.name))

    @staticmethod
    def make(path):
        return fixture(path)

    def test_rotated_support_compiles_existing_relation_and_accepts_solved_pose(self):
        fixture=self.f
        s=fixture["inspect"]()
        doc,audit=ks.compile_room(s,fixture["request"],fixture["locks"])
        row=doc["spaces"][s["room"]]["things"][0]
        assert row["near"] == "check:counter ledger access"
        assert row["on"] == "room"
        self.assertAlmostEqual(row["height"], .99)
        self.assertAlmostEqual(row["turn"], -90)
        np.testing.assert_allclose(row["d"],[.854,.2975],atol=1e-8)
        self.assertAlmostEqual(row["support_z_m"],s["top"])
        assert s["fixture"]["actualForm"] is None
        # This is exactly the game layout solver's centred-underside output shape.
        solved=dict(room=s["room"],verdict="clear",things=[dict(id="book",result="PLACED",
                    position=[*audit["book"]["xy"],s["top"]+.003,audit["book"]["angle"]])])
        ks.check_solved(s,audit,solved)
        shifted = deepcopy(solved)
        shifted["things"][0]["position"][2]-=.01
        with self.assertRaisesRegex(ValueError,"left reviewed support"):
            ks.check_solved(s,audit,shifted)
        shifted = deepcopy(solved)
        # A different point on a horizontal board at the same Z is also
        # refused, even with a clear room verdict.
        shifted["things"][0]["position"][0]+=.25
        with self.assertRaisesRegex(ValueError,"left reviewed support"):
            ks.check_solved(s,audit,shifted)


    def test_refuse_before_solver_when_footprint_cannot_fit(self):
        for failure in ("edge","height","polygon","turn","nan"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as tmp:
                fixture=self.make(Path(tmp))
                s=fixture["inspect"]()
                if failure=="edge":
                    fixture["request"]["things"][0]["where"]=[.99,.5]
                if failure=="height":
                    fixture["locks"]["book"]["measured"]["size_m"][2]=2.2
                if failure=="polygon":
                    fixture["request"]["things"][0]["polygon"]=1
                if failure=="turn":
                    fixture["request"]["things"][0]["turn_own"]=90
                    fixture["locks"]["book"]["measured"]["size_m"][0]=.24
                if failure=="nan":
                    fixture["request"]["things"][0]["where"]=[float("nan"),0]
                with self.assertRaises(ValueError):
                    ks.compile_room(s,fixture["request"],fixture["locks"])


    def test_refuse_invalid_or_stale_receipts(self):
        for failure in ("atlas","index","handoff","floor","support","native","datum"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as tmp:
                fixture=self.make(Path(tmp))
                if failure=="atlas":
                    (fixture["atlas"]/"city0.bin").write_bytes(b"changed")
                elif failure=="index":
                    (fixture["roomdir"].parent/"index.json").write_text("{}")
                elif failure=="handoff":
                    fixture["handoff"]=deepcopy(fixture["handoff"])
                    fixture["handoff"]["geometry"]="FURN"
                    with self.assertRaisesRegex(ValueError,"handoff"):
                        ks.inspect(fixture["roomdir"],fixture["handoff"],fixture["readback"])
                    continue
                elif failure=="floor":
                    fixture["handoff"]["measurements"]["assembled"]["collision"]["maxPossibleFootGap"]=.4
                    fixture["write"]()
                elif failure=="support":
                    fixture["handoff"]["surface"]["roomPolygons"][0][0][2]+=.2
                    fixture["write"]()
                elif failure=="native":
                    fixture["readback"]["meshes"]["trial.nif"]["maxSupportDeltaMetres"]=.01
                elif failure=="datum":
                    fixture["room"]["checks"]={}
                    fixture["write"]()
                with self.assertRaises(ValueError):
                    fixture["inspect"]()


    def test_native_fixture_binding_is_separate_and_must_match_live_scene(self):
        fixture=self.f
        s=fixture["inspect"]()
        row={"id":"synthetic-ref","base":"Synthetic.esp:000001","kind":"static",
             "kit":{"room":s["room"]},"pos":(s["pose"][:3]*ks.UNITS).tolist(),
             "rot":[0,0,-s["pose"][3]],"scale":1.}
        binding={"ref":row["id"],"choice":{"base":row["base"],
                 "measured":{"nif_sha256":s["nif_sha256"]}}}
        catalogue={row["base"]:{"type":"STAT"}}
        refs={row["id"]:row}
        ks.verify_native(s,binding,catalogue,refs)
        assert s["fixture"]["actualForm"] is None
        for mutation in ("move","remove","scale","nif","base","type"):
            r,b,c=deepcopy(row),deepcopy(binding),deepcopy(catalogue)
            if mutation=="move":r["pos"][0]+=.5
            if mutation=="remove":r["removed"]=True
            if mutation=="scale":r["scale"]=1.1
            if mutation=="nif":b["choice"]["measured"]["nif_sha256"]="3"*64
            if mutation=="base":r["base"]="Something.esp:000002"
            if mutation=="type":c[row["base"]]["type"]="CONT"
            with self.assertRaises(ValueError):
                ks.verify_native(s,b,c,{r["id"]:r})

    def test_actual_stage_refuses_moved_wrong_and_stale_native_at_boundary(self):
        """Call the real stage wrapper; only the game machine collaborators are mocked."""
        from contextlib import nullcontext
        import sys
        from types import SimpleNamespace as NS
        from unittest.mock import Mock, patch
        import tools.places as package

        for fault in ("moved", "wrongForm", "digest", "atlas", "existing", "parent"):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as td:
                temp=Path(td)
                f=self.make(temp)
                s=f["inspect"]()
                row={"id":"synthetic-ref","base":"Synthetic.esp:000001","kind":"static",
                     "kit":{"room":s["room"]},"pos":(s["pose"][:3]*ks.UNITS).tolist(),
                     "rot":[0,0,-s["pose"][3]],"scale":1.}
                binding={"ref":row["id"],"choice":{"base":row["base"],
                         "measured":{"nif_sha256":s["nif_sha256"]}}}
                catalogue={row["base"]:{"type":"STAT"}}
                out=temp/"new"
                if fault=="moved":
                    row["pos"][0]+=1
                elif fault=="wrongForm":
                    row["base"]="Other.esp:000001"
                elif fault=="digest":
                    binding["choice"]["measured"]["nif_sha256"]="3"*64
                elif fault=="atlas":
                    (f["atlas"]/"city1.bin").write_bytes(b"changed")
                elif fault=="existing":
                    out.mkdir()
                    (out/"keep").write_text("untouched")
                elif fault=="parent":
                    out=temp/"missing"/"new"
                # Executable boundary: stage must fail before finish_items is
                # called, and must not publish a fresh output or touch an old one.
                modules={
                    "draft_bundle":NS(catalogue=lambda:catalogue),
                    "kit_intake":NS(KIT_REPO=temp,room_dir=lambda p,r:f["roomdir"]),
                    "kit_bindings":NS(verify=Mock()), # digest/record verification tested separately
                    "layout":NS(session_ops=lambda p:[]),
                    "use_space":NS(markers=Mock()),
                }
                stager=NS(stage=Mock(),validate=Mock(),digest=lambda _: "test snapshot")
                with patch.multiple(package,create=True,**modules), patch.dict(sys.modules,{
                    "tools.places.look.scene":NS(Scene=lambda *a,**k:NS(refs={row["id"]:row})),
                    "tools.places.heavy_lock":NS(heavy_lock=lambda name:nullcontext()),
                    "finish_items":stager,
                }), patch.object(sys,"path",list(sys.path)):
                    with self.assertRaises(ValueError):
                        ks.stage(f["request"],f["handoff"],f["readback"],f["locks"],binding,out,guard=f["guard"])
                stager.stage.assert_not_called()
                if fault=="existing":
                    self.assertEqual((out/"keep").read_text(),"untouched")
                    self.assertEqual(list(out.iterdir()),[out/"keep"])
                else:
                    self.assertFalse(out.exists())

