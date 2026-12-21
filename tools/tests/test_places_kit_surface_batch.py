"""One compiler/staging call for two synthetic supports; no actual native forms."""
from contextlib import nullcontext
from copy import deepcopy
import json
import math
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock, patch

import numpy as np

from tools.places import kit_surfaces as ks
from tools.tests.test_places_kit_surfaces import fixture, synthetic_guard


def two_supports(path, repeated_piece=False):
    f = fixture(path)
    first = f["handoff"]
    second = deepcopy(first)
    second["id"] = "DresReadingCounter-2"
    pose = second["pose"] = [0., -3.2, 3.4012680053710938, math.pi]
    second["user"] = [0., -2.346, pose[2], 0.]
    second["userFacingRoomXYZ"] = [0., -1., 0.]
    second["surface"]["roomPolygons"] = [(np.array(q) @ ks._yaw(pose[3]).T + pose[:3]).tolist()
                                         for q in second["surface"]["polygons"]]
    f["room"]["fixedFurnishings"].append(second)
    f["room"]["checks"]["second counter access"] = second["user"][:3]
    path_index = f["atlas"] / "city.json"
    city = ks._read(path_index)
    other_piece = "DresLedgerCounter" if repeated_piece else "DresReadingCounter"
    city["layout"].append([other_piece, *pose, "trial", 1, 1, 1])
    city["pieces"][other_piece] = {}
    path_index.write_text(json.dumps(city))
    f["room"]["revision"] = ks._hash(path_index, f["atlas"]/"city0.bin", f["atlas"]/"city1.bin")
    f["write"]()
    r = f["readback"]["meshes"]["trial.nif"]
    r["atlas"] = ks._hash(path_index)
    r["piece"] = "DresLedgerCounter"
    if not repeated_piece:
        f["readback"]["meshes"]["trial-other.nif"] = dict(r, piece=other_piece, sha256="3"*64)
    f["guard"]=synthetic_guard(f["room"], f["atlas"], f["readback"])
    request = {k: f["request"][k] for k in ("room", "place", "scope", "assets")}
    group = {k: f["request"][k] for k in ("fixture", "surface", "things")}
    second_group = deepcopy(group)
    second_group["fixture"] = second["id"]
    second_group["things"][0]["id"] = "another-book"
    request["supports"] = [group, second_group]
    handoffs = {first["id"]: first, second["id"]: second}
    bindings, refs, catalogue = {}, {}, {}
    for n, (name, h) in enumerate(handoffs.items()):
        base = "Synthetic.esp:000001" if repeated_piece else f"Synthetic.esp:00000{n+1}"
        ref = f"synthetic-ref-{n}"
        choice = {"base": base, "measured": {"nif_sha256": "2"*64 if n==0 or repeated_piece else "3"*64}}
        p = h["pose"]
        refs[ref] = dict(id=ref, base=base, kind="static", kit={"room":request["room"]},
                         pos=(np.array(p[:3])*ks.UNITS).tolist(), rot=[0, 0, -p[3]], scale=1.)
        catalogue[base] = {"type": "STAT"}
        bindings[name] = dict(ref=ref, choice=choice)
    return dict(f, request=request, handoffs=handoffs, bindings=bindings, refs=refs, catalogue=catalogue)


def compile_trial(f):
    supports = ks.inspect_batch(f["roomdir"], f["request"], f["handoffs"], f["readback"], guard=f["guard"])
    doc, audit = ks.compile_batch(supports, f["request"], f["locks"])
    return supports, doc, audit


def solved_trial(f):
    supports, doc, audit = compile_trial(f)
    rows = []
    for key, checks in audit.items():
        for item, a in checks.items():
            rows.append(dict(id=item, result="PLACED", position=[*a["xy"], supports[key]["top"]+.003,a["angle"]]))
    return dict(room=f["request"]["room"], verdict="clear", things=rows)


class KitSurfaceBatch(unittest.TestCase):
    def test_two_exact_supports_share_asset_and_produce_one_manifest(self):
        for same_piece in (False, True):
            with self.subTest(same_piece=same_piece), tempfile.TemporaryDirectory() as td:
                f=two_supports(Path(td), same_piece)
                with patch.object(ks, "_room_context", wraps=ks._room_context) as shared:
                    supports, doc, audit = compile_trial(f)
                    shared.assert_called_once()
                self.assertEqual(set(doc["spaces"]), {f["request"]["room"]})
                rows=doc["spaces"][f["request"]["room"]]["things"]
                self.assertEqual([t["near"] for t in rows], ["check:counter ledger access", "check:second counter access"])
                self.assertEqual(set(t["id"] for t in rows), {"book","another-book"})
                solved=solved_trial(f)
                ks.check_batch(supports,audit,solved)
                self.assertTrue(all(h["actualForm"] is None for h in f["handoffs"].values()))
                # Swapping two poses at the same height across authored supports
                # fails even when both are physically within the room.
                solved["things"][0]["position"], solved["things"][1]["position"] = (
                    solved["things"][1]["position"], solved["things"][0]["position"])
                with self.assertRaisesRegex(ValueError, "left reviewed support"):
                    ks.check_batch(supports,audit,solved)

    def test_distinct_pieces_require_labelled_native_readback(self):
        with tempfile.TemporaryDirectory() as td:
            f=two_supports(Path(td))
            del f["readback"]["meshes"]["trial-other.nif"]["piece"]
            # Isolate piece identification from the earlier receipt digest gate.
            f["guard"]["readbackSHA256"] = ks._record_hash(f["readback"])
            with self.assertRaisesRegex(ValueError,"near SSE readback"):
                compile_trial(f)

    def test_guard_distinguishes_repeated_piece_instances(self):
        with tempfile.TemporaryDirectory() as td:
            f=two_supports(Path(td), repeated_piece=True)
            entries=f["guard"]["fixtures"]
            first, second=entries
            entries[first],entries[second]=entries[second],entries[first]
            with self.assertRaisesRegex(ValueError,"stale guarded fixture"):
                compile_trial(f)

    def test_older_city_keeps_unlabelled_single_cut_receipt(self):
        with tempfile.TemporaryDirectory() as td:
            f=two_supports(Path(td), repeated_piece=True)
            first=f["readback"]["meshes"]["trial.nif"]
            for field in ("piece","room","roomRevision"):
                del first[field]
            legacy={"meshes":{"trial.nif":first}}
            with self.assertRaisesRegex(ValueError,"guard"):
                ks.inspect_batch(f["roomdir"],f["request"],f["handoffs"],legacy)
            req=dict(f["request"],place="gideon")
            supports=ks.inspect_batch(f["roomdir"],req,f["handoffs"],legacy)
            ks.compile_batch(supports,req,f["locks"])
            with self.assertRaisesRegex(ValueError,"unguarded"):
                ks.compile_batch(supports,f["request"],f["locks"])

    def test_thorn_stage_disallows_trial_or_missing_approval(self):
        with tempfile.TemporaryDirectory() as td:
            f=two_supports(Path(td))
            first=f["handoff"]
            for value in (False, 1, None):
                if value is None:
                    del first["additionalUseConfirmed"]
                else:
                    first["additionalUseConfirmed"]=value
                with self.assertRaisesRegex(ValueError,"trial fixtures"):
                    ks.stage(f["request"],f["handoffs"],f["readback"],f["locks"],f["bindings"],
                             Path(td)/"out",guard=f["guard"])

    def test_invalid_or_empty_whole_room_inputs_are_refused(self):
        for bad in ("empty","emptyGroup","duplicateFixture","duplicateItem","missingHandoff","extraHandoff",
                    "unusedAsset","missingAssetChoice","wrongHandoff","duplicatePose"):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as td:
                f=two_supports(Path(td))
                groups=f["request"]["supports"]
                if bad=="empty":f["request"]["supports"]=[]
                elif bad=="emptyGroup":groups[1]["things"]=[]
                elif bad=="duplicateFixture":groups[1]["fixture"]=groups[0]["fixture"]
                elif bad=="duplicateItem":groups[1]["things"][0]["id"]="book"
                elif bad=="missingHandoff":del f["handoffs"][groups[1]["fixture"]]
                elif bad=="extraHandoff":f["handoffs"]["extra"]=f["handoff"]
                elif bad=="unusedAsset":f["request"]["assets"]["unused"]={"type":"BOOK","use":"take"}
                elif bad=="missingAssetChoice":del f["locks"]["book"]
                elif bad=="wrongHandoff":f["handoffs"][groups[1]["fixture"]]=f["handoff"]
                elif bad=="duplicatePose":f["handoffs"][groups[1]["fixture"]]["pose"]=f["handoff"]["pose"]
                with self.assertRaises(ValueError):
                    compile_trial(f)

    def test_batch_checks_coverage(self):
        with tempfile.TemporaryDirectory() as td:
            f=two_supports(Path(td))
            supports,_,audit=compile_trial(f)
            for mutation in ("missing","extra","duplicate","notClear"):
                with self.subTest(mutation=mutation):
                    solved=solved_trial(f)
                    if mutation=="missing":solved["things"].pop()
                    elif mutation=="extra":solved["things"].append(dict(solved["things"][0],id="extra"))
                    elif mutation=="duplicate":solved["things"][1]["id"]=solved["things"][0]["id"]
                    elif mutation=="notClear":solved["verdict"]="to mend"
                    with self.assertRaisesRegex(ValueError,"missing/extra|not clear"):
                        ks.check_batch(supports,audit,solved)

    def test_stage_one_solve_and_fail_closed(self):
        """Real wrapper and compiler; mock only the absent game machine."""
        import tools.places as package
        import hashlib
        def digest(x):
            return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()

        for fault in ("clear","missingBinding","extraBinding","duplicateRef","unresolved","moved","digest",
                      "noOp","badAfter","changedAtlas","movedAfter","changedSession"):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as td:
                f=two_supports(Path(td))
                group=f["request"]["supports"][1]["fixture"]
                native=f["bindings"][group]
                out=Path(td)/"published"
                ops=[]
                if fault=="missingBinding":del f["bindings"][group]
                elif fault=="extraBinding":f["bindings"]["extra"]=native
                elif fault=="duplicateRef":native["ref"]=next(iter(f["bindings"].values()))["ref"]
                elif fault=="unresolved":native["choice"]["base"]=None
                elif fault=="digest":native["choice"]["measured"]["nif_sha256"]="4"*64
                elif fault=="moved":f["refs"][native["ref"]]["pos"][0]+=1

                def normal_stage(doc, locks, solver, output, session, room_file):
                    # The normal stager receives the entire authored room,
                    # once. Its layout solver is mocked for the staging gate.
                    room=f["request"]["room"]
                    actual=doc["spaces"][room]["things"]
                    self.assertEqual({r["id"] for r in actual},{"book","another-book"})
                    (output/room).mkdir()
                    solved=solved_trial(f)
                    if fault=="badAfter":
                        solved["things"][1]["position"][2]+=.01
                    (output/room/"solved.json").write_text(json.dumps(solved))
                    review=dict(session=digest(ops),spaces=[dict(space=room,
                            ops=[] if fault=="noOp" else [{"op":"ref.add"}])])
                    (output/"review.json").write_text(json.dumps(review))
                    if fault=="changedAtlas":(f["atlas"]/"city0.bin").write_bytes(b"changed")
                    elif fault=="movedAfter":f["refs"][native["ref"]]["pos"][0]+=1
                    elif fault=="changedSession":ops.append({"op":"foreign edit"})

                stager=NS(stage=Mock(side_effect=normal_stage),validate=Mock(),digest=digest)
                verifier=Mock()
                scene=Mock(side_effect=lambda *a,**kw: NS(refs=f["refs"]))
                modules={
                    "draft_bundle":NS(catalogue=lambda:f["catalogue"]),
                    "kit_intake":NS(KIT_REPO=Path(td), room_dir=lambda p,r:f["roomdir"]),
                    "kit_bindings":NS(verify=verifier), "layout":NS(session_ops=lambda p:list(ops)),
                    "use_space":NS(markers=Mock()),
                }
                with patch.multiple(package,create=True,**modules), patch.dict(sys.modules,{
                    "tools.places.look.scene":NS(Scene=scene),
                    "tools.places.heavy_lock":NS(heavy_lock=lambda name:nullcontext()),
                    "finish_items":stager,
                }), patch.object(sys,"path",list(sys.path)):
                    args=(f["request"], f["handoffs"], f["readback"], f["locks"], f["bindings"], out)
                    if fault=="clear":
                        ks.stage(*args, guard=f["guard"])
                    else:
                        with self.assertRaises(ValueError):
                            ks.stage(*args, guard=f["guard"])
                if fault=="clear":
                    stager.stage.assert_called_once()
                    self.assertEqual(scene.call_count,2)
                    result=ks._read(out/"surface.json")
                    self.assertEqual(result["fixtureGuardSHA256"],ks._record_hash(f["guard"]))
                    self.assertEqual(result["handoffs"], f["handoffs"])
                    self.assertEqual(result["bindings"], f["bindings"])
                    self.assertEqual(set(result["audit"]),set(f["handoffs"]))
                elif fault in ("noOp","badAfter","changedAtlas","movedAfter","changedSession"):
                    stager.stage.assert_called_once()
                    self.assertFalse(out.exists())
                else:
                    stager.stage.assert_not_called()
                    self.assertFalse(out.exists())
