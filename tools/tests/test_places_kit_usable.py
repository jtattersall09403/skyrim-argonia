"""Native plan/access boundary tests; all forms are explicitly synthetic."""
from copy import deepcopy
import math
import struct
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock,patch

import numpy as np

from tools.argonia_world import esm
from tools.places import kit_usable as ku, layout, use_space
from tools.places.stock.records import Records, place_key


class Trial:
    def __init__(self):
        self.room="SyntheticRoom"
        src="Example.esm:"; own="ExamplePlaces.esp:"
        self.src, self.own=src,own
        self.owner=src+"000001"; self.book=src+"000002"; self.gold=src+"000003"; self.key=own+"000015"
        donor1, donor2, seat= (src+k for k in ("000004","000005","000006"))
        self.donors=(donor1,donor2,seat)
        self.record=Records()
        p=esm.Plugin("Example.esm",[],[]); q=esm.Plugin("ExamplePlaces.esp",["Example.esm"],[])
        def record(pl, sig, number, subs=()):
            r=esm.Record(sig,0,number,list(subs));r.plugin=pl;self.record.raw[place_key(r.key)]=r
        def model(name):return [("MODL",name.encode()+b"\0")]
        record(p,"FACT",1);record(p,"BOOK",2);record(p,"MISC",3)
        record(p,"CONT",4,model("letter.nif")+[("DATA",b"\x02")])
        record(p,"CONT",5,model("gold.nif")+[("DATA",b"\x00")]);record(p,"FURN",6,model("bench.nif"))
        record(q,"CONT",0x01000010,model("letter.nif")+[("DATA",b"\x00"),("FULL",b"Letter chest\0"),("CNTO",struct.pack("<Ii",2,1))])
        record(q,"CONT",0x01000011,model("gold.nif")+[("DATA",b"\x00"),("FULL",b"Strongbox\0"),("CNTO",struct.pack("<Ii",3,400))])
        record(q,"KEYM",0x01000015)
        self.manifest=dict(place="thorn",assets={"letters":dict(type="CONT",use="open"),"cash":dict(type="CONT",use="open"),
                 "bench":dict(type="FURN",use="sit",places=2)},spaces={self.room:{"things":[
            dict(id="letters",asset="letters",front="-y",users=["front"]), dict(id="gold",asset="cash",front="-y",users=["front"]),
            dict(id="bench",asset="bench")]}})
        self.contract={"letters":dict(ownerForm=self.owner,persistent=False,contents={self.book:1},lock=None,reset="never",motion="lid",front="-y"),
                       "gold":dict(ownerForm=self.owner,persistent=True,contents={self.gold:400},lock={"level":75,"key":self.key},reset="never",motion="lid",front="-y"),
                       "bench":dict(ownerForm=self.owner,persistent=True,markers=[0,2])}
        self.plan=dict(place_id="thorn",refs=[],stock=dict(containers=[],keys=[]))
        self.review=dict(place="thorn",source=ku.digest(self.manifest),status="geometry only, review before use",spaces=[dict(space=self.room,bindings=[],ops=[])],assets={})
        self.solved=dict(room=self.room,verdict="clear",left_out=[],overlaps=[],users_blocked=[],unread=[],walking=dict(status="every station reached",stations=7,issues=[]),things=[])
        self.catalogue={};self.scene=NS(refs={},by_id={},pieces=[]);self.use=NS(SIT=1,SLEEP=2,container_faults=Mock(return_value=[]),kit_marker_faults=Mock(return_value=[]))
        for n,(t,base) in enumerate(zip(self.manifest["spaces"][self.room]["things"],self.donors)):
            rid=layout.ref_id(f"{self.room}#kit-thorn-{self.room}",t["id"])
            kind="container" if n<2 else "furniture"
            cat=self.catalogue[base]=dict(type="CONT" if n<2 else "FURN",plugin="Example.esm",model=("letter.nif","gold.nif","bench.nif")[n])
            measures=dict(lo_m=[-.4,-.25,0.],hi_m=[.4,.25,.6])
            self.review["assets"][t["asset"]]=dict(base=base,model=cat["model"],measured=measures)
            self.review["spaces"][0]["bindings"].append(dict(t,ref=rid))
            solved=dict(id=t["id"],result="PLACED",position=[n*2.,0.,0.,0.])
            self.solved["things"].append(solved)
            r=layout.ref_of(dict(base=base,kind=kind),solved,{"lo":np.array(measures["lo_m"])*layout.UNITS,"hi":np.array(measures["hi_m"])*layout.UNITS})
            r.update(id=rid);self.scene.refs[rid]=r
            piece=dict(id=rid,model=cat["model"],resolved=True,kind=kind);self.scene.by_id[rid]=piece;self.scene.pieces.append(piece)
            ref=dict(r,fk=own+f"00002{n}",space=self.room,owner=self.owner,persistent=self.contract[t["id"]]["persistent"])
            self.plan["refs"].append(ref)
            if n<2:
                ref.update(base=own+f"00001{n}",stock_base_from=base,name=("Letter chest","Strongbox")[n],lock=self.contract[t["id"]]["lock"])
                self.plan["stock"]["containers"].append(dict(fk=ref["base"],name=ref["name"],ref=ref["fk"],row=True,**{"from":base},items=[dict(item=k,count=v) for k,v in self.contract[t["id"]]["contents"].items()]))
        self.plan["stock"]["keys"].append(dict(fk=self.key,opens=self.plan["refs"][1]["fk"]))
        self.verify=Mock()

    def run(self):
        self.record.cont.cache_clear();self.record.item.cache_clear()
        return ku.audit(self.manifest,self.review,self.solved,self.room,self.contract,self.plan,self.catalogue,self.record,self.scene,layout,self.use,self.verify)


class KitNative(unittest.TestCase):
    def test_native_records_and_plan(self):
        t=Trial(); report=t.run(); t.verify.assert_called_once()
        self.assertEqual(report["fixtures"]["gold"]["contents"], {t.gold:400})
        self.assertTrue(report["fixtures"]["letters"]["nativeBaseRead"])
        self.assertEqual(report["fixtures"]["bench"]["markers"],[0,2])
        for e in report["fixtures"].values():
            self.assertEqual(e["runtime"],"outstanding")
            self.assertEqual(e["nativeRefReadback"],"outstanding")
        t.use.container_faults.assert_called_with(t.scene.pieces[1],t.scene.pieces,front="-y",lid=True)
        t.use.kit_marker_faults.assert_called_once()

    def test_reject_stale_unresolved_and_unsafe(self):
        for fault in ("manifest","missingPolicy","unresolvedOwner","wrongOwner","wrongLock","keyOtherRef","unknownKey","wrongCount","extraItem","reusedCopy","sourceScript","builtScript","builtRespawn","builtCount","builtName","missingData","missingBuilt","movedScene","movedPlan","disabled","persistence","wrongFront","blockedFront","blockedMarker","wrongMarkerCount","wrongFurnBase","missingFurnRecord","failedWalking","failedMeasurement","winningPlugin","winningModel"):
            with self.subTest(fault=fault):
                t=Trial();a,b,chair=t.plan["refs"];stock=t.plan["stock"]["containers"]
                if fault=="manifest": t.review["source"]="stale"
                elif fault=="missingPolicy": del t.contract["letters"]["lock"]
                elif fault=="unresolvedOwner": t.contract["letters"]["ownerForm"]=None
                elif fault=="wrongOwner": a["owner"]=t.book
                elif fault=="wrongLock": b["lock"]=75
                elif fault=="keyOtherRef": t.plan["stock"]["keys"][0]["opens"]=a["fk"]
                elif fault=="unknownKey": del t.record.raw[t.key]
                elif fault=="wrongCount": stock[1]["items"][0]["count"]=399
                elif fault=="extraItem": stock[1]["items"].append(dict(item=t.book,count=1))
                elif fault=="reusedCopy": b["base"]=a["base"]
                elif fault=="sourceScript": t.record.raw[t.donors[0]].subs.append(("VMAD",b"script"))
                elif fault=="builtScript": t.record.raw[a["base"]].subs.append(("VMAD",b"script"))
                elif fault=="builtRespawn": t.record.raw[a["base"]].subs=[(k,b"\x02" if k=="DATA" else v) for k,v in t.record.raw[a["base"]].subs]
                elif fault=="builtCount": t.record.raw[b["base"]].subs.append(("CNTO",struct.pack("<Ii",3,1)))
                elif fault=="builtName": t.record.raw[b["base"]].subs=[(k,b"Different\0" if k=="FULL" else v) for k,v in t.record.raw[b["base"]].subs]
                elif fault=="missingData": t.record.raw[a["base"]].subs=[(k,v) for k,v in t.record.raw[a["base"]].subs if k!="DATA"]
                elif fault=="missingBuilt": del t.record.raw[b["base"]]
                elif fault=="movedScene": t.scene.refs[a["id"]]["pos"]=[0,1,0]
                elif fault=="movedPlan": b["rot"]=[0,0,.8]
                elif fault=="disabled": a["disabled"]=True
                elif fault=="persistence": b["persistent"]=False
                elif fault=="wrongFront": t.contract["letters"]["front"]="+y"
                elif fault=="blockedFront": t.use.container_faults.return_value=["front blocked"]
                elif fault=="blockedMarker": t.use.kit_marker_faults.return_value=["marker blocked"]
                elif fault=="wrongMarkerCount": t.contract["bench"]["markers"]=[0]
                elif fault=="wrongFurnBase": chair["base"]=t.donors[0]
                elif fault=="missingFurnRecord": del t.record.raw[t.donors[2]]
                elif fault=="failedWalking": t.solved["walking"]["issues"]=["blocked"]
                elif fault=="failedMeasurement": t.verify.side_effect=ValueError("changed NIF")
                elif fault=="winningPlugin": t.catalogue[t.donors[0]]["plugin"]="Other.esm"
                elif fault=="winningModel": t.record.raw[t.donors[0]].subs=[(k,b"changed.nif\0" if k=="MODL" else v) for k,v in t.record.raw[t.donors[0]].subs]
                with self.assertRaises((ValueError,KeyError)):t.run()

    def test_strict_marker_and_front_geometry_screen(self):
        import tools.places as package
        # Point samples model the existing point-space screening code.  The
        # test deliberately places a solid panel only at marker 1's side and
        # another panel in the container's front/opening envelope.
        def grid(x,y,z):return np.array([(a,b,c)for a in x for b in y for c in z],float)
        P=grid([-50,50],[-25,25],[0,30])
        shape=NS(model=lambda m:NS(mesh=True,P=P))
        interiors=NS(soft=lambda p:False)
        p=dict(id="trial",model="trial.nif",kind="furniture",m=np.eye(4))
        panel=NS(P=grid([22,25,28], [38,40,44], [25,30,40]))
        with patch.multiple(package,create=True,shape=shape,interiors=interiors),patch.object(use_space,"_others",return_value=[(dict(id="panel"),panel)]),patch.object(use_space,"held",return_value=1.),patch.object(use_space,"markers",return_value=[(-25,0,20,0,1,1),(25,0,20,0,1,1)]):
            self.assertEqual(use_space.kit_marker_faults(p,[],1,[0]),[])
            self.assertTrue(use_space.faults(p,[])==[]) # existing any-entry behavior
            self.assertIn("marker 1",use_space.kit_marker_faults(p,[],1,[0,1])[0])
            self.assertTrue(use_space.kit_marker_faults(p,[],2,[0]))
            self.assertTrue(use_space.kit_marker_faults(p,[],1,[]))
        panel=NS(P=grid([-4,0,4],[-43,-40,-38],[25,30,40]));p.update(kind="container")
        with patch.multiple(package,create=True,shape=shape,interiors=interiors),patch.object(use_space,"_others",return_value=[(dict(id="panel"),panel)]):
            self.assertEqual(use_space.container_faults(p,[]),[])
            self.assertIn("authored front -y",use_space.container_faults(p,[],front="-y",lid=True)[0])
            self.assertEqual(use_space.container_faults(p,[],front="+y",lid=True),[])
            self.assertTrue(use_space.container_faults(p,[],front="-x",lid=True))
        overhead=NS(P=grid([-5,0,5],[-5,0,5],[35,40,45]))
        with patch.multiple(package,create=True,shape=shape,interiors=interiors),patch.object(use_space,"_others",return_value=[(dict(id="shelf"),overhead)]):
            self.assertIn("lid cannot open",use_space.container_faults(p,[],front="-y",lid=True)[0])

    def test_strict_geometry_real_registered_triangles(self):
        from tools.places import shape, xform
        def reg(name, boxes, kind="static"):
            tri=np.concatenate([np.asarray(shape.box_tris(lo,hi),float).reshape(-1,3,3) for lo,hi in boxes])
            shape.register(name,tri.reshape(-1,3),np.arange(len(tri)*3).reshape(-1,3))
            P=shape.model(name).P
            return dict(id=name,model=name,kind=kind,m=xform.matrix([0,0,0],[0,0,0],1.),lo=P.min(0).tolist(),hi=P.max(0).tolist())
        floor=([-400,-400,-10],[400,400,0])
        bench=reg("test/kitnative/bench.nif",[([-50,-25,0],[50,25,30])],"furniture")
        use_space.register(bench["model"],[(-25,0,30,0,use_space.SIT,1),(25,0,30,0,use_space.SIT,1)])
        room=reg("test/kitnative/room1.nif",[floor,([20,34,0],[30,48,130])])
        self.assertEqual(use_space.faults(bench,[room]),[])
        self.assertIn("marker 1",use_space.kit_marker_faults(bench,[room],use_space.SIT,[0,1])[0])
        clear=reg("test/kitnative/room2.nif",[floor])
        self.assertEqual(use_space.kit_marker_faults(bench,[clear],use_space.SIT,[0,1]),[])
        chest=reg("test/kitnative/chest.nif",[([-50,-25,0],[50,25,30])],"container")
        front=reg("test/kitnative/room3.nif",[floor,([-10,-47,0],[10,-33,130])])
        self.assertEqual(use_space.container_faults(chest,[front]),[])
        self.assertIn("authored front -y",use_space.container_faults(chest,[front],front="-y",lid=True)[0])
        self.assertEqual(use_space.container_faults(chest,[front],front="+y",lid=True),[])
        overhead=reg("test/kitnative/room4.nif",[floor,([-15,-15,40],[15,15,50])])
        self.assertIn("lid cannot open",use_space.container_faults(chest,[overhead],front="-y",lid=True)[0])


if __name__=="__main__":unittest.main()
