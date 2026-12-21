"""Exact multi-board support compilation and actual-triangle regression.

Run geometry integration with ARGONIA_KIT=<workshop root> and RECAST=<pinned
checkout>. The synthetic native measurement receipt is an interface fixture,
never evidence of a live plugin, a native NIF or finished Thorn furniture.
"""
from copy import deepcopy
import hashlib
from itertools import product
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from tools.places import kit_surfaces as ks, layout
from tools.tests.test_places_kit_surfaces import synthetic_guard

MODES=("0","1","collision")
IDS=("ledger-low","ledger-middle","ledger-high")
HEIGHTS=(.34,.86,1.40)
ROOT=Path(__file__).resolve().parents[2]


def hull(centre, shape):
    return [*centre,*shape,*np.eye(3).ravel()]


def box_tri(h):
    cube=np.array(list(product([-.5,.5],repeat=3)))
    faces=np.array([[a,b,c] for a,b,c,d in
        [(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,4,5,1),(0,1,3,2),(4,6,7,5)]
        for a,b,c in [(a,b,c),(c,d,a)]])
    return ((cube*h[3:6]) @ np.reshape(h[6:],(3,3)).T+h[:3])[faces]


def boxes(hs):
    return np.concatenate([box_tri(h) for h in hs])


def jar(height=.38, radius=.095):
    """A closed lathed profile with a foot, shoulder and neck, not a box."""
    rings=[(0,.70),(.035,.85),(.16,1.),(.64,1.),(.84,.48),(.94,.34),(1.,.42)]
    n=16
    P=np.array([[[radius*r*math.cos(k*math.tau/n),
                  radius*r*math.sin(k*math.tau/n),height*z] for k in range(n)] for z,r in rings])
    return np.array([[P[i,k],P[i+1,k],P[i+1,(k+1)%n]] for i in range(len(P)-1) for k in range(n)]+
        [[P[i,k],P[i+1,(k+1)%n],P[i,(k+1)%n]] for i in range(len(P)-1) for k in range(n)]+
        [[[0,0,0],P[0,k],P[0,(k+1)%n]] for k in range(n)]+
        [[[0,0,height],P[-1,(k+1)%n],P[-1,k]] for k in range(n)],dtype=np.float32)


def size(tri):
    p=tri.reshape(-1,3)
    return (p.max(0)-p.min(0)).astype(float).tolist()


def measure(poly, tris, top):
    """Independent vertical intersection of actual triangle faces, both sides."""
    sample=np.array([(1-v)*((1-u)*poly[0]+u*poly[1])+v*((1-u)*poly[3]+u*poly[2])
                     for u,v in product(np.linspace(.01,.99,9),repeat=2)])
    a,b,c=tris[:,0].astype(float),tris[:,1].astype(float),tris[:,2].astype(float)
    e=b-a;f=c-a
    det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
    ok=np.abs(det)>1e-11;det=np.where(ok,det,1.)
    delta=[];head=[]
    for x,y,z in sample:
        u=((x-a[:,0])*f[:,1]-(y-a[:,1])*f[:,0])/det
        v=(e[:,0]*(y-a[:,1])-e[:,1]*(x-a[:,0]))/det
        hs=(a[:,2]+u*e[:,2]+v*f[:,2])[ok & (u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)]
        down=hs[hs<=top+.002];above=hs[hs>top+.002]
        if not len(down) or not len(above):
            raise AssertionError("synthetic test support/cover absent")
        delta.append(abs(float(down.max())-top))
        head.append(float(above.min())-top)
    return dict(topSamples=len(delta),maxTopDelta=max(delta)),dict(samples=len(head),minClearHeight=min(head))


def fixture(root, width=1.60, yaw=math.pi/6):
    sample_root=root/"atlas"/"rooms"
    roomdir=sample_root/"HomeLedgerTrial"
    atlas=roomdir/"atlas"
    atlas.mkdir(parents=True)
    pose=[0.0,1.15,0.0,yaw]; R=ks._yaw(yaw)
    boards=[hull([0,0,z-.055/2],[width,.46,.055]) for z in HEIGHTS]
    posts=[hull([x,y,1.015],[.09,.08,2.03])
           for x,y in product([-width/2+.045,width/2-.045],[-.19,.19])]
    surround=posts+[hull([0,.217,1.015],[width,.026,2.03]),hull([0,0,2.005],[width,.46,.05])]
    floor=hull([0,0,-.10],[9.,7.,.20])
    shapes={"folia":jar(.38),"vial":jar(.32,.078),
            "book":boxes([hull([0,0,.0225],[.20,.12,.045])]).astype("f")}
    origin=np.asarray(pose[:3])
    user=(origin+R@[0,-.88,0]).tolist()+[yaw]
    hf=dict(id="DresLedgerShelf-1",geometry="STAT",actualForm=None,ownerForm=None,additionalUseConfirmed=True,
            pose=pose,sourceAtlas="1"*64,user=user,userFacingRoomXYZ=(R@[0,1,0]).tolist(),
            surfaces=[])
    dim=width/2-.12
    stock=np.ascontiguousarray(boxes(boards+surround),dtype="f")
    world=stock@R.T+origin
    counts={m:len(stock) for m in MODES}
    floors={m:dict(min=0.,max=0.,samples=24) for m in MODES}
    delta={}
    for sid,z in zip(IDS,HEIGHTS):
        poly=np.array([[-dim,-.186,z],[dim,-.186,z],[dim,.174,z],[-dim,.174,z]])
        rp=poly@R.T+origin
        # Synthetic streams intentionally have equivalent triangle boxes;
        # share the synthetic measurement values. The actual kernel reads
        # separate atlas render/collision streams below. This does not certify
        # real Thorn stock.
        t,o=measure(rp,world,z)
        delta[sid]=t["maxTopDelta"]
        hf["surfaces"].append(dict(id=sid,signature="STAT",fixtureAnimation=None,movingParts=[],
            supportZ=z,roomSupportZ=z,polygons=[poly.tolist()],roomPolygons=[rp.tolist()],
            clearHeightMetres=o["minClearHeight"],topRayRanges={m:deepcopy(t) for m in MODES},
            overheadRayRanges={m:deepcopy(o) for m in MODES}))
    hf["measurements"]=dict(clearance="clear",floors=floors,assembled={
        m:dict(maxTopDelta=max(delta.values()),maxPossibleFootGap=0.,triangles=counts[m],
               footSamples=24,topSamples=3*81) for m in MODES})
    room=dict(shell=roomdir.name,arrival=[0,-2,0],reserves=[],routes={},
              fixedFurnishings=[hf],checks={"shelf access":user[:3],"side route":[-2,0,0]})
    city=dict(pieces={},layout=[["Floor",0,0,0,0,"trial",1,1,1],
                  ["DresLedgerShelf",*pose,"trial",1,1,1]])

    def write(fault=None):
        render=boards+surround;collision=boards+surround
        if fault=="missing-mid":
            render=[h for i,h in enumerate(render) if i!=1];collision=render
        if fault=="missing-collision":
            collision=[h for i,h in enumerate(collision) if i!=1]
        if fault=="raised-free":
            # The broad height-band picks this board .13m above the selected
            # middle board. A low book remains safe below it.
            beam=hull([0,0,.86+.13-.02],[width,.46,.04])
            render=render+[beam];collision=collision+[beam]
        if fault=="obstructed-high":
            beam=hull([0,0,1.70],[width,.46,.06])
            render=render+[beam];collision=collision+[beam]
        streams=[];offset=0
        for name,r,c in (("Floor",[floor],[floor]),("DresLedgerShelf",render,collision)):
            p=boxes(r).astype("f").reshape(-1,3)
            v=np.zeros((len(p),8),dtype="<f4");v[:,:3]=p
            streams.append(v)
            city["pieces"][name]={"0":[["wood",offset,len(v)]],"1":[["wood",offset,len(v)]],
                "hulls":c,"sockets":[]}
            offset+=v.nbytes
        (atlas/"city0.bin").write_bytes(np.concatenate(streams).tobytes())
        (atlas/"city1.bin").write_bytes(np.concatenate(streams).tobytes())
        city_json=atlas/"city.json"
        city_json.write_text(json.dumps(city))
        paths=[atlas/p for p in ("city.json","city0.bin","city1.bin")]
        room["revision"]=ks._hash(*paths)
        (roomdir/"room.json").write_text(json.dumps(room))
        (sample_root/"index.json").write_text(json.dumps({"ledger":room}))
        return {"meshes":{"synthetic-shelf.nif":{
            "atlas":ks._hash(paths[0]),"mesh":ks._hash(paths[1]),"piece":"DresLedgerShelf",
            "triangles":len(stock),"collisionTriangles":len(stock),"sha256":"2"*64,
            "maxSupportDeltaMetres":max(delta.values()),"supportDeltasMetres":delta}}}
    readback=write()
    guard=synthetic_guard(room,atlas,readback)
    types={"book":"BOOK","folia":"MISC","vial":"ALCH"}
    assets={a:dict(type=types[a],use="take",words=["synthetic"]) for a in shapes}
    locks={a:dict(measured=dict(size_m=size(s))) for a,s in shapes.items()}
    groups=[dict(fixture=hf["id"],surface=sid,things=[dict(id=f"trial-{a}",asset=a,owner="test only",
        why="test exact board",polygon=0,where=[.5,.5],turn_own=7.)]) for sid,a in zip(IDS,("vial","book","folia"))]
    request=dict(place="thorn",room=roomdir.name,scope="synthetic shelves",assets=assets,supports=groups)
    return dict(guard=guard,root=root,roomdir=roomdir,handoff=hf,handoffs={hf["id"]:hf},readback=readback,
                request=request,locks=locks,shapes=shapes,write=write,room=room,atlas=atlas,
                triangles=len(stock),pose=pose)


def compile(f):
    support=ks.inspect_batch(f["roomdir"],f["request"],f["handoffs"],f["readback"],guard=f["guard"])
    doc,audit=ks.compile_batch(support,f["request"],f["locks"])
    return support,doc,audit


def result_for(f,support,audit):
    return dict(room=f["request"]["room"],verdict="clear",things=[
        dict(id=i,result="PLACED",position=[*w["xy"],support[key]["top"]+.003,w["angle"]])
        for key,items in audit.items() for i,w in items.items()])


class Shelf(unittest.TestCase):
    def test_one_fixture_many_heights_and_one_binding(self):
        with tempfile.TemporaryDirectory() as td:
            f=fixture(Path(td))
            supports,doc,audit=compile(f)
            self.assertEqual(len(supports),3)
            self.assertEqual(len(f["handoffs"]),1)
            things=doc["spaces"][f["request"]["room"]]["things"]
            self.assertEqual([t["support_z_m"] for t in things],list(HEIGHTS))
            self.assertEqual(set(audit),{f["handoff"]["id"]+":"+sid for sid in IDS})
            base={"ref":"synthetic-ref","choice":{"base":"Synthetic.esp:000001","measured":{"nif_sha256":"2"*64}}}
            self.assertEqual(len(ks._binding_choices(ks._batch_groups(f["request"]),{f["handoff"]["id"]:base})),1)
            ks.check_batch(supports,audit,result_for(f,supports,audit))
            self.assertIsNone(f["handoff"]["actualForm"])
            wrong=result_for(f,supports,audit)
            wrong["things"][0]["position"][2]=HEIGHTS[1]+.003
            with self.assertRaisesRegex(ValueError,"left reviewed support"):
                ks.check_batch(supports,audit,wrong)
            self.assertEqual(layout.to_thing(dict(things[0],base="trial"))["support_z_m"],.34)

    def test_outdated_handoff_and_matching_room_metadata_fail_together(self):
        with tempfile.TemporaryDirectory() as td:
            f=fixture(Path(td),width=1.08,yaw=-math.pi/2)
            compile(f)
            revision=f["room"]["revision"]
            # Both room copies and the handoff name the wider polygon. All
            # other measurements and the three atlas streams still agree.
            h=f["handoff"]
            board=h["surfaces"][0]
            local=np.asarray(board["polygons"][0])
            local[:,0]+=np.sign(local[:,0])*.018
            board["polygons"]=[local.tolist()]
            board["roomPolygons"]=[(local@ks._yaw(h["pose"][3]).T+h["pose"][:3]).tolist()]
            f["write"]()
            self.assertEqual(f["room"]["revision"],revision)
            with self.assertRaisesRegex(ValueError,"stale guarded fixture"):
                compile(f)

    def test_guard_checks_both_cuts_and_all_measurements(self):
        for fault in ("schema","absent","near","mid","missingMid","collisionMid","swappedAtlas",
                      "revision","readback","overhead","pose","nonfinite"):
            with self.subTest(fault=fault),tempfile.TemporaryDirectory() as td:
                f=fixture(Path(td))
                g=f["guard"]
                entry=next(iter(g["fixtures"].values()))
                meshes=f["readback"]["meshes"]
                mid=meshes["mid-synthetic-shelf.nif"]
                if fault=="schema":g["schema"]=True
                if fault=="absent":f["guard"]=None
                if fault in ("near","mid","revision"):entry[fault]="9"*64
                if fault=="readback":g["readbackSHA256"]="0"*64
                if fault=="missingMid":del meshes["mid-synthetic-shelf.nif"]
                if fault=="collisionMid":mid["collisionTriangles"]=12
                if fault=="swappedAtlas":mid["mesh"]="8"*64
                if fault in ("missingMid","collisionMid","swappedAtlas"):
                    g["readbackSHA256"]=ks._record_hash(f["readback"])
                if fault in ("overhead","pose","nonfinite"):
                    h=f["handoff"]
                    if fault=="overhead":h["surfaces"][1]["clearHeightMetres"]-=.01
                    if fault=="pose":h["pose"][0]+=.0000001
                    if fault=="nonfinite":h["extra"]=float("nan")
                    f["write"]()
                with self.assertRaises(ValueError):
                    compile(f)

    def test_narrow_and_rotated_shelf(self):
        with tempfile.TemporaryDirectory() as td:
            f=fixture(Path(td),width=1.32,yaw=-math.pi/2)
            supports,doc,audit=compile(f)
            self.assertEqual(len(supports),3)
            ks.check_batch(supports,audit,result_for(f,supports,audit))

    def test_stage_one_solve_for_three_boards(self):
        from contextlib import nullcontext
        from types import SimpleNamespace as NS
        from unittest.mock import Mock,patch
        import tools.places as package
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            f=fixture(root)
            supports,doc,audit=compile(f)
            # The scene has exactly one inert fixture/native ref; the
            # wrapper verifies it before and after the single room solve.
            h=f["handoff"];native="Synthetic.esp:000001"
            b={h["id"]:dict(ref="synthetic-ref",choice=dict(base=native,measured=dict(nif_sha256="2"*64)))}
            refs={"synthetic-ref":dict(base=native,kind="static",kit=dict(room=f["request"]["room"]),
                pos=(np.array(h["pose"][:3])*ks.UNITS).tolist(),rot=[0,0,-h["pose"][3]],scale=1.)}
            digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
            def normal_stage(doc, locks, solver, output, session, room_file):
                room=f["request"]["room"]
                self.assertEqual(len(doc["spaces"]),1)
                self.assertEqual(len(doc["spaces"][room]["things"]),3)
                (output/room).mkdir()
                (output/room/"solved.json").write_text(json.dumps(result_for(f,supports,audit)))
                (output/"review.json").write_text(json.dumps(dict(session=digest([]),spaces=[
                    dict(space=room,ops=[{"op":"ref.add"}])])))
            stager=NS(stage=Mock(side_effect=normal_stage),validate=Mock(),digest=digest)
            cat=lambda:{native:{"type":"STAT"}}
            scene=Mock(return_value=NS(refs=refs))
            modules={
                "draft_bundle":NS(catalogue=cat),
                "kit_intake":NS(KIT_REPO=root,room_dir=lambda p,r:f["roomdir"]),
                "kit_bindings":NS(verify=Mock()),"layout":NS(session_ops=lambda p:[]),
                "use_space":NS(markers=Mock())}
            args=(f["request"],f["handoffs"],f["readback"],f["locks"],b,root/"out")
            with patch.multiple(package,create=True,**modules),patch.dict(sys.modules,{
                "tools.places.look.scene":NS(Scene=scene),
                "tools.places.heavy_lock":NS(heavy_lock=lambda name:nullcontext()),
                "finish_items":stager}),patch.object(sys,"path",list(sys.path)),                patch.object(ks,"verify_native",wraps=ks.verify_native) as verify_native:
                ks.stage(*args,guard=f["guard"])
                verify_native.assert_called()
                self.assertEqual(verify_native.call_count,2)
                stager.stage.assert_called_once()
            result=ks._read(root/"out"/"surface.json")
            self.assertEqual(len(result["handoffs"]),1)
            self.assertEqual(len(result["bindings"]),1)
            self.assertEqual(len(result["audit"]),3)

    def test_bad_authoring_and_measurement_are_refused(self):
        for fault in ("headroom","unknown","duplicate","missingTopProof","missingReadback",
                      "badReadback","upsideFacing","changedRoom","differentSurface","edge"):
            with self.subTest(fault=fault),tempfile.TemporaryDirectory() as td:
                f=fixture(Path(td))
                h=f["handoff"];req=f["request"]
                if fault=="headroom":
                    f["locks"]["vial"]["measured"]["size_m"][2]=.475
                elif fault=="unknown":req["supports"][0]["surface"]="unknown"
                elif fault=="duplicate":req["supports"][1]["surface"]=IDS[0]
                elif fault=="missingTopProof":
                    del h["surfaces"][0]["topRayRanges"]["collision"]
                elif fault=="missingReadback":
                    del f["readback"]["meshes"]["synthetic-shelf.nif"]["supportDeltasMetres"][IDS[1]]
                elif fault=="badReadback":
                    f["readback"]["meshes"]["synthetic-shelf.nif"]["supportDeltasMetres"][IDS[1]]=.02
                elif fault=="upsideFacing":
                    h["userFacingRoomXYZ"]=[-v for v in h["userFacingRoomXYZ"]]
                elif fault=="differentSurface":
                    h["surfaces"][0]["roomPolygons"][0][0][2]+=.01
                elif fault=="edge":req["supports"][0]["things"][0]["where"]=[.99,.5]
                if fault in ("missingTopProof","upsideFacing","differentSurface"):
                    # Keep declared receipt consistent with room index, to
                    # exercise the specific measurement/pose gate.
                    f["write"]()
                if fault=="changedRoom":(f["atlas"]/"city1.bin").write_bytes(b"changed")
                with self.assertRaises((ValueError,KeyError)):
                    compile(f)


def geometry_proof(root,kit,rc):
    """Compute placements with the actual solver and a real render/collision atlas."""
    (root/"src").symlink_to(kit/"work"/"Thorn"/"src",target_is_directory=True)
    f=fixture(root)
    supports,doc,audit=compile(f)
    requests=doc["spaces"][f["request"]["room"]]["things"]
    driver=root/"driver";driver.mkdir()
    env=dict(os.environ,RECAST=str(rc),OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
    proof={}
    for fault in ("clear","raised-free","raised-legacy","missing-mid","missing-collision","obstructed-high","overlap"):
        fault_geo="raised-free" if fault=="raised-legacy" else fault if fault not in ("clear","overlap") else None
        f["write"](fault_geo)
        # Gate already checked the baseline immutable room. Subsequent
        # deliberately changed atlas geometry exercises the kernel itself;
        # actual staging of such stale bytes would fail before solving.
        req=deepcopy(f["request"]);a=audit
        if fault=="overlap":
            group=req["supports"][1]
            group["things"].append(dict(group["things"][0],id="trial-second-book"))
        if fault=="overlap":
            altered,a=ks.compile_batch(supports,req,f["locks"])
            requests=altered["spaces"][f["request"]["room"]]["things"]
        else:requests=doc["spaces"][f["request"]["room"]]["things"]
        entries=[layout.to_thing(dict(t,base="synthetic")) for t in requests]
        if fault=="raised-legacy":
            for t in entries:t.pop("support_z_m")
        triangles={t["id"]:f["shapes"][next(q["asset"] for q in requests if q["id"]==t["id"])] for t in entries}
        np.savez(root/"shapes.npz",**triangles)
        path=root/"out.json"
        job=dict(shell=f["request"]["room"],shapes=str(root/"shapes.npz"),keep_free=[],
                 things=entries,work=str(driver),out=str(path),plan=str(root/"plan.png"))
        run=subprocess.run([sys.executable,str(ROOT/"tools/places/layout_kit.py")],cwd=root,
            env=env,input=json.dumps(job),capture_output=True,text=True,timeout=120)
        if run.returncode:raise AssertionError(run.stdout+"\n"+run.stderr)
        result=ks._read(path)
        result.update(room=f["request"]["room"],verdict="clear" if all(t["result"]=="PLACED" for t in result["things"])
            and not result["pairs"] and not result["blocked_users"] and result["walking"]["status"]=="every station reached" else "to mend")
        r=proof[fault]={k:result[k] for k in ("things","pairs","blocked_users","walking","verdict")}
        r["triAtlasDigest"]=f["room"]["revision"]
        if fault in ("clear","raised-free"):
            ks.check_batch(supports,a,result)
        else:
            try:ks.check_batch(supports,a,result)
            except ValueError as e:r["adapterRefusal"]=str(e)
            else:raise AssertionError(f"fault {fault} accepted")
        if fault in ("missing-mid","missing-collision"):
            row=next(t for t in result["things"] if t["id"]=="trial-book")
            assert any(q["code"]=="WRONG_SUPPORT" for q in row["reasons"]), (fault,row)
        if fault=="obstructed-high":
            row=next(t for t in result["things"] if t["id"]=="trial-folia")
            assert any(q["code"]=="CUTS_ROOM" for q in row["reasons"]), row
        if fault=="raised-legacy":
            row=next(t for t in result["things"] if t["id"]=="trial-book")
            assert abs(row["position"][2]-(HEIGHTS[1]+.13+.003))<.002,row
    return dict(scope="synthetic triangle geometry, no native forms or NIF export",cases=proof,
        room=f["room"]["shell"],surfaces=f["handoff"]["surfaces"],shapeBounds={k:size(v) for k,v in f["shapes"].items()},
        kernelSha256=ks._hash(ROOT/"tools/places/layout_kit.py"))


class ShelfGeometry(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("ARGONIA_KIT") and os.environ.get("RECAST"),"set workshop root and Recast checkout")
    def test_actual_layout_kernel(self):
        with tempfile.TemporaryDirectory() as root:
            proof=geometry_proof(Path(root),Path(os.environ["ARGONIA_KIT"]),Path(os.environ["RECAST"]))
            self.assertEqual(set(proof["cases"]),{"clear","raised-free","raised-legacy","missing-mid","missing-collision","obstructed-high","overlap"})
            if os.environ.get("KIT_SHELF_PROOF"):
                Path(os.environ["KIT_SHELF_PROOF"]).write_text(json.dumps(proof,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    unittest.main()
