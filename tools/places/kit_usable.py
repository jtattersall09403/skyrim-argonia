"""Read-only audit of one kit room's intended native fixed-use references.

Consumes the normal city finish_items review directory, authored manifest,
explicit native policies, built shard plan and current installed records/scene.
It does not stage placements, alter stock, write a plugin or certify runtime.
"""
from __future__ import annotations

import argparse
import json
import hashlib
from pathlib import Path
import math
import re
import sys
import tempfile

import numpy as np


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def unique(rows, key, value):
    found = [r for r in rows if r.get(key) == value]
    need(len(found) == 1, f"expected one {key}={value}, got {len(found)}")
    return found[0]


def form(key):
    need(isinstance(key, str) and bool(re.fullmatch(r"[^/\\]+\.(?:esm|esp|esl):[0-9a-fA-F]{6}", key, re.I))
         and not key.endswith(":000000"), "unresolved native form key")
    return key


def norm_model(value):
    return str(value or "").lower().replace("\\", "/").removeprefix("meshes/")


def items(rows, rec):
    got = {}
    for key, n in rows:
        form(key)
        need(type(n) is int and n > 0 and key not in got and rec.item(key) is not None,
             f"invalid, duplicate or unresolved inventory item {key}")
        got[key] = n
    return got


def lock(value):
    """Exact numeric plan lock, without guessing names or level from narrative."""
    if value is None:
        return None
    if type(value) is int:
        value = {"level": value, "key": None}
    need(isinstance(value, dict) and set(value) == {"level", "key"} and type(value["level"]) is int
         and 0 <= value["level"] <= 255, "explicit numeric lock and key policy required")
    if value["key"] is not None:
        form(value["key"])
    return value


def exact_pose(want, got):
    a, b = np.asarray(want["pos"], float), np.asarray(got["pos"], float)
    q, r = np.asarray(want["rot"], float), np.asarray(got["rot"], float)
    need(a.shape == b.shape == q.shape == r.shape == (3,) and np.isfinite([a,b,q,r]).all()
         and np.allclose(a, b, atol=.035, rtol=0)
         and np.all(np.abs((q - r + math.pi) % (2 * math.pi) - math.pi) <= .0001)
         and abs(float(want.get("scale", 1)) - float(got.get("scale", 1))) <= .0001,
         "native reference moved/turned/scaled after layout")


def active(ref):
    return not (ref.get("removed") or ref.get("disabled") or ref.get("enable_parent")
                or "initially_disabled" in (ref.get("flags") or []))


def audit_container(t, c, source, ref, plan, rec):
    """Follow a normal non-respawning stock copy, and read its built base."""
    need(set(c) == {"ownerForm", "persistent", "contents", "lock", "reset", "motion", "front"}
         and c["reset"] == "never" and c["motion"] == "lid" and c["front"] == t.get("front")
         and c["front"] in ("+x", "-x", "+y", "-y"), "unresolved container reset/motion/front policy")
    wanted = items(c["contents"].items(), rec)
    expected_lock = lock(c["lock"])
    need(lock(ref.get("lock")) == expected_lock, "wrong container lock/key")
    if expected_lock and expected_lock["key"]:
        key = expected_lock["key"]
        need(rec.sig(key) == "KEYM", "unresolved native key")
        generated = [k for k in plan["stock"].get("keys", []) if k["fk"] == key]
        if generated:
            need(len(generated) == 1 and generated[0]["opens"] == ref["fk"], "generated key opens another reference")
    donor = rec.cont(source)
    need(donor and donor.get("model") and rec.raw[source].sub("VMAD") is None,
         "unresolved or scripted CONT donor (special handling required)")
    base = form(ref["base"])
    need(base != source and ref.get("stock_base_from") == source and ref.get("name"),
         "named, exclusive stock copy required")
    unique(plan["refs"], "base", base)
    copy = unique(plan["stock"]["containers"], "ref", ref["fk"])
    need(unique(plan["stock"]["containers"], "fk", base) is copy and copy.get("row") is True
         and copy["from"] == source and copy.get("name") == ref["name"], "wrong stock copy or source")
    need(items(((i["item"],i["count"]) for i in copy["items"]),rec) == wanted, "wrong planned contents")
    live = rec.cont(base)
    need(live and live["model"] == donor["model"] and live["respawns"] is False
         and rec.raw[base].sub("DATA") and live["name"] == ref["name"]
         and rec.raw[base].sub("VMAD") is None and items(live["items"],rec) == wanted,
         "built native CONT differs: model, contents, script or respawn flag")
    return dict(stockBase=base, contents=wanted, lock=expected_lock, reset="never", nativeBaseRead=True)


def audit(manifest, review, solved, room, contract, plan, catalogue, rec, scene, layout, use_space, verify):
    """Validate one complete room. All geometry results are screens, runtime pending."""
    need(manifest["place"] == review["place"] == plan["place_id"] and room != "exterior"
         and review["source"] == digest(manifest) and review["status"] == "geometry only, review before use",
         "wrong room or stale staged manifest")
    need(solved["room"] == room and solved["verdict"] == "clear" and not any(solved[k] for k in
         ("left_out", "overlaps", "users_blocked", "unread")) and solved["walking"]["status"] == "every station reached"
         and solved["walking"]["stations"] > 0 and not solved["walking"]["issues"], "incomplete geometry review")
    rows = manifest["spaces"][room]["things"]
    fixtures = {t["id"]:t for t in rows if manifest["assets"][t["asset"]]["type"] in ("CONT", "FURN")}
    need(fixtures and set(contract) == set(fixtures), "contract must cover every native CONT/FURN in room")
    b = unique(review["spaces"],"space",room)
    need(len(b["bindings"]) == len(rows) and len(solved["things"]) == len(rows)
         and {v["id"] for v in b["bindings"]} == {v["id"] for v in rows} == {v["id"] for v in solved["things"]},
         "review does not cover exact room things")
    choices = {a:review["assets"][a] for a in {t["asset"] for t in fixtures.values()}}
    verify(choices, catalogue)
    out = {}
    for tid,t in fixtures.items():
        c = contract[tid]
        choice = choices[t["asset"]]
        spec = manifest["assets"][t["asset"]]
        base = form(choice["base"])
        cat = catalogue[base]
        sig, use = spec["type"], spec["use"]
        need(cat["type"] == sig and cat["model"] == choice["model"] and rec.sig(base) == sig
             and rec.raw[base].plugin.name.lower() == cat["plugin"].lower()
             and norm_model(rec.raw[base].zstr("MODL")) == norm_model(cat["model"]),
             "wrong/changed winning native donor type, model or plugin")
        rid = layout.ref_id(f"{room}#kit-{manifest['place']}-{room}", tid)
        need(unique(b["bindings"],"id",tid) == dict(t,ref=rid), "foreign/changed staged reference")
        unique(b["bindings"],"ref",rid)
        ss = unique(solved["things"],"id",tid)
        need(ss["result"] == "PLACED", "native fixture not placed")
        scene_ref = scene.refs[rid]
        ref = unique(plan["refs"],"id",rid)
        fk = form(ref["fk"])
        unique(plan["refs"],"fk",fk)
        expected_kind = "container" if sig == "CONT" else "furniture"
        need(ref["space"] == room and ref["kind"] == expected_kind and scene_ref["kind"] == expected_kind
             and active(ref) and active(scene_ref) and not ref.get("src") and scene_ref["base"] == base,
             "missing/replaced or conditionally enabled native reference")
        m = {k: np.asarray(choice["measured"][k+"_m"]) * layout.UNITS for k in ("lo", "hi")}
        want = layout.ref_of(dict(base=base,kind=expected_kind),ss,m)
        exact_pose(want,scene_ref)
        exact_pose(want,ref)
        owner = form(c["ownerForm"])
        need(rec.sig(owner) in ("FACT","NPC_") and ref.get("owner") == owner, "wrong or unresolved native owner")
        need(type(c["persistent"]) is bool and bool(ref.get("persistent",False)) == c["persistent"],
             "wrong or unresolved reference persistence policy")
        p = scene.by_id[rid]
        need(p.get("resolved") and p.get("model") == choice["model"], "unreadable current native geometry")
        if sig == "CONT":
            need(use == "open" and "front" in t.get("users", []), "unresolved container user")
            info = audit_container(t,c,base,ref,plan,rec)
            faults = use_space.container_faults(p,scene.pieces,front=c["front"],lid=True)
        else:
            need(use in ("sit","sleep") and set(c) == {"ownerForm","persistent","markers"}
                 and ref["base"] == base and rec.sig(base) == "FURN"
                 and rec.raw[base].sub("VMAD") is None,
                 "unresolved/scripted FURN, copied record or workbench (separate review required)")
            kind = {"sit":use_space.SIT,"sleep":use_space.SLEEP}[use]
            required = c["markers"]
            need(isinstance(required,list) and type(spec.get("places",1)) is int
                 and spec.get("places",1) >= 1 and len(required) == spec.get("places",1), "wrong marker demand")
            faults = use_space.kit_marker_faults(p,scene.pieces,kind,required)
            info = dict(markers=required, enabledMarkerFlags="unverified")
        need(not faults, f"{tid}: {'; '.join(faults)}")
        out[tid] = dict(ref=rid, placedForm=fk, donor=base, ownerForm=owner, persistent=c["persistent"],
                        screen="clear", nativeRefReadback="outstanding", fullMotion="outstanding",
                        runtime="outstanding", **info)
    return dict(room=room, status="offline record/plan/access screens clear; runtime outstanding", fixtures=out)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path); p.add_argument("review",type=Path)
    p.add_argument("room");p.add_argument("contract",type=Path);p.add_argument("plan",type=Path)
    p.add_argument("plugins",type=Path,help="JSON array of exact local plugin paths in winning order including built stock plugin")
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args(argv)
    def read(path):return json.loads(path.read_text())
    try:
        from tools.places import draft_bundle, kit_bindings, kit_intake, layout, use_space
        from tools.places.look.scene import Scene, state
        from tools.places.stock.records import Records
        from tools.places.heavy_lock import heavy_lock
        manifest=read(a.manifest); plugins=read(a.plugins)
        sys.path.insert(0,str(kit_intake.KIT_REPO / "tools"))
        import finish_items
        need(isinstance(plugins,list) and plugins and all(Path(i).is_absolute() and Path(i).is_file() for i in plugins)
             and len({Path(i).name.lower() for i in plugins}) == len(plugins),
             "installed source and built stock plugin paths required in load order")
        # Committed scene only: the shard plan is built from committed place files.
        # A nonempty edit session invalidates this audit's context.
        with heavy_lock("kit native usable audit"):
            need(not layout.session_ops(manifest["place"]), "commit/review outstanding studio edits first")
            fact=state(manifest["place"])
            cat=draft_bundle.catalogue()
            old=read(a.review/"review.json")
            need(old["source"] == digest(manifest), "stale/foreign receipt")
            finish_items.validate(manifest,manifest["place"],layout)
            kit_bindings.verify(old["assets"],cat)
            requests=finish_items.bind(manifest,old["assets"],cat,use_space.markers)
            need(a.room in requests and a.room != "exterior", "room absent in native manifest")
            # Re-run the existing whole-room geometry judgement once in a
            # temporary scratch directory; an altered or incomplete layout
            # is refused. No staging/publication of these operations occurs.
            with tempfile.TemporaryDirectory() as tmp:
                d=Path(tmp)
                full=layout.check(manifest["place"],a.room,requests[a.room],d)
                ops=read(d/"ops.json")
                finish_items.review(full,ops,a.room,requests[a.room],layout)
                need(not ops, "current committed room differs from reviewed layout")
            records=Records.load(plugins,extra_sigs={"FURN"})
            result=audit(manifest,old,full,a.room,
                         read(a.contract),read(a.plan),cat,records,Scene(manifest["place"],space=a.room),
                         layout,use_space,kit_bindings.verify)
            need(not layout.session_ops(manifest["place"]) and state(manifest["place"]) == fact,
                 "studio/committed place changed during audit")
            with a.out.open("x") as f:f.write(json.dumps(result,indent=2,allow_nan=False)+"\n")
    except (OSError,ValueError,TypeError,KeyError) as e:p.error(str(e))


if __name__=="__main__":main()
