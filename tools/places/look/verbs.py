"""The look verbs, run inside the daemon (daemon.py) against its warm page. Each returns a dict: `png` (a path) and/or
numbers. Hands make ops of the studio's own kinds (ref.move, ref.remove, ref.add), kept as strokes in the session."""
from __future__ import annotations

import copy
import json
import math
import os
import re
import time
from pathlib import Path

import numpy as np

from tools.places.look import canopy, capture, draw, framing, geom, hands, room
from tools.places import xform
from tools.places.look.scene import LOOK_OUT
from tools.game_units import say

VIEWS = ("at", "orbit", "walk", "section", "overview", "along", "strip")
PACE = 160.0   # a walk in a room ends this far short of its end, so its last frame shows where it arrived
HANDS = ("edge", "batch", "move", "turn", "tilt", "roll", "sink", "scale", "delete", "duplicate", "swap", "steps", "place", "flush", "op", "land", "paint",
         "seatdoor", "restoredoor", "fitleaf")



def ours_outdoors(place: str, pieces: list[dict], places: Path | None = None) -> list[str]:
    """The bases an outdoor space's empty view leaves out: what we added (a row of ours, tier AGENT_INVENTED, or a
    piece placed this session), never the built place's own pieces, small ones (a stair's treads, a post) included.
    A base the built place also uses stays drawn (the view draws by base), as do doors and lights."""
    from tools.places.seat import PLACES
    f = (places or PLACES) / place / "spaces" / "exterior" / "refs.jsonl"
    rows = {r["id"]: r for r in (json.loads(x) for x in f.read_text().splitlines() if x.strip())} if f.exists() else {}
    built = {r.get("base") for r in rows.values() if r.get("tier") != "AGENT_INVENTED"}
    added = {p["base"] for p in pieces if p.get("base") and p.get("kind") not in ("door", "light")
             and str(p.get("id") or "").startswith(f"{place}.")
             and (p["id"] not in rows or rows[p["id"]].get("tier") == "AGENT_INVENTED")}
    return sorted(added - built)


def view_spec(spec: str) -> tuple[list[float], list[float]]:
    """A hand-chosen view, `x,y,z:x,y,z` or as the skills write it, `eye x,y,z:target x,y,z`: (eye, target)."""
    e, t = (part.strip().removeprefix("eye").removeprefix("target").strip() for part in spec.split(":"))
    return [float(c) for c in e.split(",")], [float(c) for c in t.split(",")]

def _opts(args: list[str], flags: dict) -> tuple[list[str], dict]:
    """Split positional words from --flags (flags: name -> takes a value). A value may follow its flag or be joined
    to it with '=' (`--stand=-76030,44240`); a bare `--` ends the flags, so every word after it is positional
    (`flush --why w -- <base> <target> -62081,46560`)."""
    pos, o, i = [], {}, 0
    while i < len(args):
        a = args[i]
        if a == "--":
            pos.extend(args[i + 1:])
            break
        if a.startswith("--") and "=" in a and a[2:].split("=", 1)[0] in flags:
            k, v = a[2:].split("=", 1)
            o[k] = v if flags[k] else True
        elif a.startswith("--") and a[2:] in flags:
            if flags[a[2:]]:
                o[a[2:]] = args[i + 1]
                i += 2
                continue
            o[a[2:]] = True
        else:
            pos.append(a)
        i += 1
    return pos, o


def _out(place: str, name: str) -> str:
    d = LOOK_OUT / place
    d.mkdir(parents=True, exist_ok=True)
    global _SEQ
    _SEQ += 1   # two looks in one millisecond keep both: a running number besides the time
    return str(d / f"{time.strftime('%H%M%S')}{int(time.time() * 1000) % 1000:03d}-{_SEQ % 10000:04d}-{name}.png")


_SEQ = 0


def _save(img, path: str, cam: dict | None = None, extra: dict | None = None) -> str:
    img.convert("RGB").save(path, optimize=False, compress_level=3)
    if cam is not None:
        meta = {k: v for k, v in cam.items()} | (extra or {})
        open(path + ".json", "w").write(json.dumps(meta))
    return path


CLEAN_VERBS = ("at", "view")   # the single stills, and a room's `overview --arrival`; a sheet's tiles are told apart only by their captions
CLEAN_DRAWS = ("--sheet", "--mesh", "--grid", "--helpers")


def check_clean(verb: str, args: list[str]) -> None:
    """`--clean` only where the still is one picture with nothing asked to be drawn on it."""
    inner = args[1] if verb == "in" and len(args) > 1 else verb
    drawn_ = [a for a in args if a in CLEAN_DRAWS]
    one = inner in CLEAN_VERBS or (verb == "in" and inner == "overview" and "--arrival" in args)
    if not one or drawn_:
        raise ValueError(f"--clean is for one still with nothing drawn on it: at, or in <room> at|view|overview --arrival door"
                         f"{', without ' + ' '.join(drawn_) if drawn_ else ''} (not {inner})")


def take_state(args: list[str]) -> tuple[list[str], str | None]:
    """`--state <name>` out of a call's words: the quest state (the place's states.jsonl) the call sees the place in."""
    if "--state" not in args:
        return args, None
    i = args.index("--state")
    if i + 1 >= len(args):
        raise ValueError("--state <state id or name> (python -m tools.places states <place> lists them)")
    return args[:i] + args[i + 2:], args[i + 1]


def take_hour(args: list[str]) -> tuple[list[str], float | None]:
    """`--hour H` (0 to 24, a fraction for the half hour) out of the args: the studio's clock for this call's stills."""
    if "--hour" not in args:
        return args, None
    i = args.index("--hour")
    try:
        h = float(args[i + 1])
    except (IndexError, ValueError):
        raise ValueError("--hour <0 to 24>: the hour the people are drawn at") from None
    if not 0 <= h <= 24:
        raise ValueError(f"--hour {h}: an hour is 0 to 24")
    return args[:i] + args[i + 2:], h


def take_stage(args: list) -> tuple[list, float | None]:
    """`--stage R`: the radius (units) of a clean stage round the subject; (args without it, R or None)."""
    if "--stage" not in args:
        return args, None
    i = args.index("--stage")
    return args[:i] + args[i + 2:], float(args[i + 1])


def stage_of(r: float | None, th: dict | None) -> dict:
    """The shot's stage: every placed piece (world or ours) whose origin stands farther than r across the ground from
    the subject's middle is left out of the shot, so a far giant tree's limbs never hang in the sky of a still, and the
    world's own small plants and ground cover are left out everywhere (the page), so only what the session planted shows."""
    if not r or not th or th.get("lo") is None:
        return {}
    lo, hi = th["lo"], th["hi"]
    return {"stage": {"x": (lo[0] + hi[0]) / 2, "y": (lo[1] + hi[1]) / 2, "r": float(r)}}


def run(d, place: str, sess: dict, verb: str, args: list[str]) -> dict:
    from tools.places.look.daemon import save_session
    space = "exterior"
    args, d.qstate = take_state(args)
    d.people = "--people" in args   # people drawn as named stand-ins (always in a quest state)
    args = [x for x in args if x != "--people"]
    args, d.hour = take_hour(args)   # --hour H: the people stand where their routines put them at H (default 9)
    d.noon = "--noon" in args   # every still of this call lit at midday by the place's own weather (outside)
    args = [x for x in args if x != "--noon"]
    d.clear = "--clear" in args   # the same midday under a clear sky: stills shown to people (never the game's light)
    args = [x for x in args if x != "--clear"]
    d.clean = "--clean" in args   # a still for the owner or anyone else: nothing drawn on it, marked so (gallery add)
    args = [x for x in args if x != "--clean"]
    if d.clean:
        check_clean(verb, args)
    args, d.stage = take_stage(args)   # --stage R: a clean stage, every piece farther than R from the subject's middle left out
    if d.qstate:
        from tools.places import states
        from tools.places.look.scene import PLACES
        st = states.find(states.load(PLACES / place), d.qstate)
        if st is None:
            raise ValueError(f"{place} has no quest state {d.qstate!r}; `python -m tools.places states {place}` lists them")
        d.qstate = st["id"]
    if verb == "in":   # look <place> in <room> <verb> ...: every verb inside a room
        if len(args) < 2:
            raise ValueError("in <room id or the name its door shows> <verb> ...")
        space = room.space_id(d.scene(place, sess["strokes"]).files["spaces"], args[0])
        verb, args = args[1], args[2:]
    if verb == "spots":   # in <room> spots: the room's authored spots, the kit's reserves or its maker's pieces
        sc = d.scene(place, sess["strokes"], space)
        from tools.places import maker_spots
        got = maker_spots.spots(sc, place)
        if not args:
            return {"place": place, "space": space, "spots": got}
        thing = sc.piece({"id": "spots.TRY", "base": args[0], "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0})
        own = maker_spots.matching(got, thing or {})
        return {"place": place, "space": space, "role": maker_spots.role_of(thing or {}),
                "spots": own or maker_spots.learnt(sc, thing or {})[:12]}
    if verb == "walls":   # in <room> walls [--height H] [--z Z]: the free runs along the room's walls (freespace)
        from tools.places import freespace
        _, o_ = _opts(list(args), {"height": True, "z": True})
        sc = d.scene(place, sess["strokes"], space)
        z = float(o_.get("z") or 0.0)
        f = sc.ground.height_below(0.0, 0.0, z) if hasattr(sc.ground, "height_below") else None
        level = z if f is None or abs(f - z) > 16.0 else f
        fr = freespace.Room(sc.pieces, level)
        return {"place": place, "space": space, "level": round(level, 1),
                "runs": freespace.wall_runs(fr, sc.pieces, float(o_.get("height") or 150.0),
                                            walked=lambda x, y: sc.ground.height_below(x, y, level) is not None)}
    if verb == "view":   # in <room> view <Name> | <eye x,y,z>:<target x,y,z> [--empty]: a room's judging view
        from tools.places import kit_intake
        rd = kit_intake.room_dir(place, space) if space != "exterior" else None
        vs = kit_intake.views(rd) if rd else {}
        if args and ":" in args[0] and args[0] not in vs:   # a carried room's view, chosen by the hand: eye:target
            e_, t_ = view_spec(args[0])
            vs[args[0]] = {"eye": e_, "target": t_, "lens": 20}
        empty = "--empty" in args
        args = [a for a in args if a != "--empty"]
        if not args or args[0] not in vs:
            raise ValueError(f"in <room> view <name>: this room's views are {sorted(vs) or 'none (not a kit room here)'}")
        v = vs[args[0]]
        # the kit's own camera exactly: its eye where the kit stood it (never re-seated on a floor, a stair or a loft),
        # its lens as the kit's (a 35 mm frame's width over the focal length)
        fov = round(math.degrees(2 * math.atan(36.0 / (2 * float(v["lens"])))), 1)
        cam = {"pos": v["eye"], "target": v["target"], "up": [0, 0, 1], "fov": fov, "w": draw_w(), "h": draw_h(),
               "near": 8, "far": 6000, "stood": {"on": f"the kit's {args[0]} view"}}
        if empty:   # the room as built, nothing of ours in it: its shell, its doors and its lights (a study's base)
            from tools.places.look import capture
            sc_ = d.scene(place, sess["strokes"], space)
            if space == "exterior":
                cam["hide"] = ours_outdoors(place, sc_.pieces)
            else:
                cam["hide"] = sorted({p["base"] for p in sc_.pieces if p.get("base") and not capture.shell(p)
                                      and p.get("kind") not in ("door", "light")})
        res = view(d, place, sess["strokes"], "at", [",".join(f"{c:.0f}" for c in v["target"]), *args[1:]],
                   space=space, cam=cam)
        if res.get("img") is not None and not res.get("png"):   # the kit's camera given: the still saved as any view's
            res["png"] = _save(res.pop("img"), _out(place, f"{space}-view-{args[0][:24].replace(':', '_').replace(',', '_')}"))
        return res
    if verb in VIEWS:
        return view(d, place, sess["strokes"], verb, args, space=space)
    if verb == "fits":   # which of a few bases fit here, and where: tools/places/finder.py (proposes, writes nothing)
        sc = d.scene(place, sess["strokes"], space)
        pos, o = _opts(args, {"near": True, "wall": False, "spot": True, "within": True, "rot": True})
        if not pos or not o.get("near") and not o.get("spot"):
            raise ValueError("in <room> fits <base> [<base> ...] --near x,y [--wall | --within <id> | --spot x,y,z,yaw] [--rot deg]")
        from tools.places import finder
        near = [float(v) for v in str(o.get("near") or o["spot"]).split(",")][:2]
        spot = [float(v) for v in str(o["spot"]).split(",")] if o.get("spot") else None
        return {"place": place, "space": space, "fits": finder.fits(
            sc, pos, near=near, wall=bool(o.get("wall")), spot=spot, within=o.get("within"), rot=float(o.get("rot") or 0))}
    if verb == "probe":
        sc = d.scene(place, sess["strokes"], space)
        pos, o = _opts(args, {"all": False, "mesh": False, "no-void": False})
        if o.get("mesh"):
            return mesh_probe(sc, place, pos)
        if o.get("all") or not pos:
            f = sc.faults()
            by = {}
            for x in f:
                by[x["fault"]] = by.get(x["fault"], 0) + 1
            res = {"place": place, "space": space, "pieces": len(sc.pieces), "counts": by, "faults": f,
                   "accepted": sc.accepted_faults(), "notes": alt_tex_notes(sc)}
            if space == "exterior" and getattr(sc, "files", None):   # what stands in a walk (tools/places/ways.py)
                from tools.places import ways
                bl = ways.blockers(sc.files, sc.everything(), sc.ground, ways.spots(sc.files),
                                   road=ways.road_paint(place))
                res["ways"] = [b for b in bl if not b.get("reason")]
                res["ways_allowed"] = [b for b in bl if b.get("reason")]
                if res["ways"]:
                    by["stands in a walk"] = len(res["ways"])
            if space != "exterior" and not o.get("no-void"):
                res["openings"] = voids(d, place, sess["strokes"], sc)
                if res["openings"]:
                    by["opening onto the void"] = len(res["openings"])
            if space != "exterior":   # a piece of ours laid through another (interiors.crossings: the real triangles)
                from tools.places import interiors
                from tools.places.look.daemon import flat
                touched = {op.get("id") or (op.get("ref") or {}).get("id") for op in flat(sess["strokes"])}
                res["crosses"] = interiors.crossings(sc.pieces, interiors.hand_made(sc, touched))
                if res["crosses"]:
                    by["crosses a piece"] = len(res["crosses"])
            return res
        th = sc.resolve(pos[0])
        boxes = {q["id"]: geom.aabb(q) for q in sc.everything()}
        rows = [geom.probe_piece(p, sc.ground, sc.everything(), boxes) for p in th["pieces"]]
        if len(rows) == 1:   # what the piece's real triangles pass through, whoever laid either
            from tools.places import interiors
            rows[0]["crosses"] = interiors.crossings_of(sc.pieces, rows[0]["id"])
        if len(rows) > 1:   # a structure: each piece short, its faults whole
            fl = {x["id"] for x in sc.faults()}
            rows = [{k: r[k] for k in ("id", "edid", "kind", "resolved", "box", "lowest_over_ground", "feet_over_ground",
                                       "held_by") if k in r} | ({"ends": r["ends"]} if "ends" in r else {})
                    | ({"fault": True} if r["id"] in fl else {}) for r in rows]
        return {"thing": th["name"], "kind": th["kind"], "box": [th["lo"], th["hi"]], "pieces": rows}
    if verb == "playwalk":
        from tools.places.look import playwalk
        return playwalk.run(d, place, sess["strokes"], args, space)
    if verb == "stand":
        return stand(d.scene(place, sess["strokes"], space), args, space != "exterior")
    if verb == "doors":
        return doors_read(d.scene(place, sess["strokes"], space), args)
    if verb == "measure":
        from tools.places.look import measure
        return measure.run(d.scene(place, sess["strokes"], space), place)
    if verb == "survey":
        from tools.places.look import survey
        return survey.run(d, place, sess["strokes"], args)
    if verb == "pick":
        return pick(d, place, sess["strokes"], args)
    if verb == "paint" and args[:1] == ["textures"]:   # the palette, no stroke
        from tools.places.look import paintverb
        from tools.places.look.scene import data_out
        return paintverb.run(d.scene(place, sess["strokes"], space), args, data_out())
    if verb in HANDS:
        pos, o = _opts(args, {})
        if "--view" in args:
            i = args.index("--view")
            act, vw = args[:i], args[i + 1:]
        else:
            act, vw = args, []
        before = view(d, place, sess["strokes"], vw[0], vw[1:], keep=True, space=space) if vw else None
        sc = d.scene(place, sess["strokes"], space)
        ops = hand(sc, verb, act, sess)
        for op in ops:
            sess["n_op"] = op["n"] = sess.get("n_op", 0) + 1
        sess["strokes"].append(ops)
        save_session(place, sess)
        res = {"verb": verb, "ops": len(ops), "ids": [op.get("id") or op.get("ref", {}).get("id") for op in ops][:20]}
        new = [(op.get("ref") or {}) if op.get("op") == "ref.add" else dict(op.get("after") or {}, id=op.get("id"))
               for op in ops if op.get("op") == "ref.add" or (op.get("after") or {}).get("base")]
        if new:   # the place's standing rulings each piece added or swapped in breaks or touches, shown at once
            from tools.places import rulings
            res["rulings"] = rulings.for_bases(place, [n["base"] for n in new if n.get("base")],
                                               [n.get("id") or "" for n in new if n.get("base")])
        for op in ops:
            for k in [k for k in op if k.startswith("_") and k != "_dz"]:
                if k == "_seated":   # each thing the stroke seated, by id
                    res.setdefault("seated", {})[op.get("id") or op.get("ref", {}).get("id")] = op.pop(k)
                else:
                    res[k[1:]] = op.pop(k)
        put = {(op.get("ref") or {}).get("id") or op.get("id"): {k: (op.get("ref") or op.get("after") or {}).get(k)
               for k in ("pos", "rot")} for op in ops if op.get("op") in ("ref.add", "ref.move")}
        if put:   # where each thing went, as the finder put it
            res["put"] = put
        if verb == "sink":
            res["dz"] = ops[0].get("_dz") if ops else 0
            for op in ops:
                op.pop("_dz", None)
        save_session(place, sess)
        if verb in ("move", "sink"):   # the decks a person stands on: their height over the ground before and after
            p_, _o = _opts(act, {"until-feet-buried": False, "depth": True, "force": False})
            mv = [float(v) for v in p_[1:4]] if verb == "move" else [0.0, 0.0, float(res["dz"] or 0)]
            res["decks"] = hands.deck_heights(sc, _rows(sc, sc.resolve(p_[0])), *mv)
        if vw:   # a move's after is framed on the thing where it now is, the same camera carried with it
            cam = moved_cam(before["cam"], mv) if verb == "move" else before["cam"]
            after = view(d, place, sess["strokes"], vw[0], vw[1:], keep=True, cam=cam, space=space)
            p = _out(place, f"{verb}-before-after")
            res["png"] = _save(draw.pair(before["img"], after["img"], "before", f"after {verb}"), p)
        return res
    if verb == "undo":
        if not sess["strokes"]:
            return {"undone": 0}
        last = sess["strokes"].pop()
        save_session(place, sess)
        return {"undone": len(last)}
    if verb == "snapshot":
        sess["snapshots"][args[0]] = copy.deepcopy(sess["strokes"])
        save_session(place, sess)
        return {"snapshot": args[0], "strokes": len(sess["strokes"])}
    if verb == "restore":
        sess["strokes"] = copy.deepcopy(sess["snapshots"][args[0]])
        save_session(place, sess)
        return {"restored": args[0], "strokes": len(sess["strokes"])}
    if verb == "commit":
        res = commit(place, sess, args)
        d.scenes.clear()
        d.place = None   # the page reloads the place files as now written
        return res
    if verb == "release":
        res = release(place, args)
        d.scenes.clear()
        d.place = None
        return res
    if verb == "compare":
        a, b, vw = args[0], args[1], args[2:]
        sa = sess["snapshots"][a] if a != "now" else sess["strokes"]
        sb = sess["snapshots"][b] if b != "now" else sess["strokes"]
        va = view(d, place, sa, vw[0], vw[1:], keep=True, space=space)
        vb = view(d, place, sb, vw[0], vw[1:], keep=True, cam=va["cam"], space=space)
        p = _out(place, f"compare-{a}-{b}")
        return {"png": _save(draw.pair(va["img"], vb["img"], a, b), p)}
    if verb == "reset":
        sess["strokes"] = []
        save_session(place, sess)
        return {"reset": True}
    if verb == "status":
        return {"place": d.place, "strokes": len(sess["strokes"]), "snapshots": list(sess["snapshots"]), "timing": d.timing}
    raise ValueError(f"unknown verb {verb!r}")


# ---------- views ----------
def moved_cam(cam: dict | None, d) -> dict | None:
    """A camera carried by a move's shift: its eye, target and line moved with the thing it looks at."""
    if not cam:
        return cam
    out = copy.deepcopy(cam)
    for k in ("pos", "target"):
        if k in out:
            out[k] = [round(float(v) + float(dv), 2) for v, dv in zip(out[k], d)] + list(out[k][3:])
    if out.get("line"):
        out["line"] = [[float(v) + float(dv) for v, dv in zip(pt, d)] + list(pt[3:]) for pt in out["line"]]
    return out


def view(d, place, strokes, verb, args, keep=False, cam=None, space="exterior") -> dict:
    t0 = time.time()
    d.open(place, space)
    d.sync(strokes)
    d.go(space)
    d.page_state()
    t_open = time.time()
    sc = d.scene(place, strokes, space)
    t_scene = time.time()
    inside = space != "exterior"
    pos, o = _opts(args, {"from": True, "eye": False, "high": False, "top": False, "plain": False, "size": True,
                          "slab": True, "axis": False, "grass": False, "n": True, "helpers": False,
                          "mesh": False, "lit": False, "ceiling": True, "no-canopy": False, "canopy": False,
                          "once": False, "grid": False, "distance": True, "stand": True, "face": True, "own-light": False, "stand-report": False,
                          "no-plants": False, "stations": True, "no-grass": False, "no-inside": False,
                          "arrival": True, "street": True, "sheet": False, "figure": True, "walls": False})
    d.helpers = bool(o.get("helpers"))
    d.fill = lit_fill(inside, o)
    w, h = (int(v) for v in o.get("size", f"{draw_w()}x{draw_h()}").split("x"))
    clean = bool(getattr(d, "clean", False))
    plain = clean or bool(o.get("plain"))
    height = "eye" if o.get("eye") else "high" if o.get("high") else "top" if o.get("top") else "oblique"
    side = o.get("from", "se")
    timing = {"scene_s": round(time.time() - t0, 2), "open_s": round(t_open - t0, 2),
              "build_s": round(t_scene - t_open, 2)}
    mesh_facts: dict = {}
    M = marks = None
    if o.get("mesh"):
        M, mesh_facts = built_mesh(place, space)
        net = network_rule(place, mesh_facts.get("build")) if M is not None and not inside else None
        marks = mesh_marks(sc, M, net) if M is not None else None
    raw_shot = d.shot
    seen_past: dict = {}
    spent: dict = {}   # where a view's seconds went: the page's shot (and its ids), then the score
    counted: dict = {}   # the last shot's census: pieces sent, loaded, drawn as stand-ins, drawn in the frame

    def past_trees(c, th):
        """The canopy cut over the subject's ground: always with --no-canopy; by itself from high or above when the
        canopy hides more than half the subject (--canopy keeps it)."""
        if inside or o.get("canopy") or th is None or not th.get("pieces"):
            return c
        if o.get("no-canopy"):
            seen_past["why"] = "asked"
        elif height in ("high", "top"):
            hid = canopy.hidden(c, th["pieces"], sc.everything())
            seen_past["hidden_before"] = hid
            if hid["frac"] <= 0.5:
                return c
            seen_past["why"] = f"the canopy hid {hid['frac']:.0%} of it ({', '.join(hid['by'][:3])})"
        else:
            return c
        z = canopy.cut_height(sc.ground_under(th["lo"], th["hi"]))
        seen_past["cut_at"] = round(z)
        return c | {"canopy": {"z": z}}

    def shot(c, th_=None):   # each frame judged by its id buffer; the built mesh over it when asked
        t1 = time.time()
        c = c | ({"noplants": True} if o.get("no-plants") else {})
        c = c | {"grass": c.get("grass", True) and not o.get("no-grass")}   # every view grows the grass the game grows
        c = c | stage_of(getattr(d, "stage", None), th_)
        img_, r_ = raw_shot(c | {"ids": True, "subject": [p_["id"] for p_ in (th_ or {}).get("pieces", [])][:400]})
        t2 = time.time()
        if r_.get("census"):
            counted.clear()
            counted.update(r_["census"])
        if "ids" in r_:
            r_["score"], ids_ = judge(sc, c, r_, th_, inside)
            if img_ is not None and not clean:   # an ids-only try has no picture; a clean one is left as drawn
                img_ = capture.hatch(img_, ids_, r_["table"], r_["id0"], helper_label(sc))
            r_["ids_arr"] = ids_
        spent["page_s"] = round(spent.get("page_s", 0) + t2 - t1, 2)
        spent["page_draw_ms"] = spent.get("page_draw_ms", 0) + r_.get("draw_ms", 0)
        spent["page_render_ms"] = spent.get("page_render_ms", 0) + r_.get("render_ms", 0)
        spent["page_png_ms"] = spent.get("page_png_ms", 0) + r_.get("png_ms", 0)
        spent["page_ids_ms"] = spent.get("page_ids_ms", 0) + r_.get("ids_ms", 0)
        spent["judge_s"] = round(spent.get("judge_s", 0) + time.time() - t2, 2)
        if M is not None:
            keep_ = None
            if c.get("line"):
                a_, b_ = np.asarray(c["line"][0][:2], float), np.asarray(c["line"][1][:2], float)
                t_ = (b_ - a_) / max(float(np.linalg.norm(b_ - a_)), 1e-9)
                rel = M.C[:, :2] - a_
                keep_ = np.abs(rel[:, 0] * t_[1] - rel[:, 1] * t_[0]) <= float(o.get("slab", 96))
            img_ = draw.mesh_overlay(img_, c, M, *marks, keep=keep_)
        return img_, r_
    if verb == "at" and o.get("sheet") and not keep:   # many things, one contact sheet, each tile its thing and stand
        return street_sheet(d, place, strokes, args, pos, o, space)
    if verb == "at":
        th = sc.resolve(pos[0])
        if o.get("figure"):   # the 1.8 m figure stood at x,y,z (a doorway's sill) instead of beside the subject
            th = dict(th, figure=[float(v) for v in str(o["figure"]).split(",")])
        street = None
        if o.get("street") is not None and not cam:   # the stand on a street, D metres walked from the thing's door
            if inside:
                raise ValueError("--street stands on the place's paths: outside only")
            from tools.places.look import street as st
            street = st.find(sc.files, th, float(o["street"]))
            if street["stand"] is None:
                raise ValueError(f"no street stand for {th['name']}: {street['why']}")
            o["stand"] = f"{street['stand'][0]},{street['stand'][1]}"
        if cam:   # a hand's before and after, or a compare: the same camera twice
            img, r = shot(cam, th)
            res = {"cam": cam, "img": img if plain else draw.annotate(img, cam, sc, th, th["name"], grid=bool(o.get("grid")))[0]}
        elif o.get("stand"):   # the camera at an explicit point a person stands on, looking at the subject
            pt = [float(v) for v in str(o["stand"]).split(",")]
            if len(pt) not in (2, 3):
                raise ValueError("--stand takes x,y or x,y,z")
            ps_, gr_ = drawn(sc, bool(o.get("no-plants"))), None if inside else sc.ground
            moved = None
            try:
                c = framing.stand_camera(ps_, gr_, pt, th["lo"], th["hi"], w, h,
                                         face=float(o["face"]) if o.get("face") is not None else None, eye_over=bool(o.get("eye")),
                                         walk=sc.ground if inside else None)
            except ValueError as e:   # a blocked stand: the nearest free one offered, taken unless --stand-report
                if len(pt) > 2:
                    raise
                from tools.places.look import standpoint
                sub_ = standpoint.subject(th["pieces"], ground=gr_) if th["pieces"] else \
                    {**standpoint.subject([], point=th["point"]), "radius": (th["hi"][0] - th["lo"][0]) / 2}   # a bare point: the space about it
                got = standpoint.find(ps_, gr_, sub_, start=pt, near=True,
                                      mesh=stand_mesh(sc, space))
                if got["stand"] is None:
                    raise ValueError(f"{e}; {got['why']}") from None
                moved = {"from": pt, "to": got["stand"], "heading": got["heading"], "pitch": got["pitch"],
                         "in_view": got["in_view"], "why": str(e)}
                if o.get("stand-report"):
                    raise ValueError(f"{e}; the nearest free stand is {','.join(f'{v:.0f}' for v in got['stand'][:2])} "
                                     f"(eye {got['stand'][2]:.0f}), heading {got['heading']:.0f}, pitch {got['pitch']:.0f}, "
                                     f"{got['in_view']:.0%} in view: --stand {got['stand'][0]:.0f},{got['stand'][1]:.0f}") from None
                c = framing.stand_camera(ps_, gr_, got["stand"][:2], th["lo"], th["hi"], w, h,
                                         face=float(o["face"]) if o.get("face") is not None else None,
                                         walk=sc.ground if inside else None)
                c["moved_stand"] = moved
            c |= {"grass": not o.get("no-grass"), "space": space}
            img, r = shot(c, th)
            sco = r.get("score") or {"capture": "good"}
            if not plain:
                cap = f"{th['name']} from {','.join(f'{v:.0f}' for v in c['pos'])}"
                if street:
                    cap += f" ({street['walked_m']:g} m walked along {street['way']})"
                if moved:
                    cap += f" (STAND MOVED from {','.join(f'{v:.0f}' for v in moved['from'])}: {moved['why']})"
                img, _ = draw.annotate(img, c, sc, th, cap,
                                       grid=bool(o.get("grid")))
            res = {"cam": c, "img": img, "street": street}
            if not keep:
                res = {"thing": th["name"], "kind": th["kind"], "stand": c["pos"], "stood_on": c["stood"]["on"], **sco}
                if moved:
                    res["moved_stand"] = moved
                if street:
                    res["street"] = street
                res["png"] = _save(img, _out(place, f"at-{_slug(th['name'])}-{'street' if street else 'stand'}"), c)
                if "ids_arr" in r:
                    save_ids(res["png"], [{"ids": r["ids_arr"], "table": r["table"], "id0": r["id0"]}])
        else:
            got = framed(sc, place, th, side, height, w, h, o, inside, space, plain, shot, past_trees)
            timing |= got.pop("timing")
            img = got["img"]
            res = {"cam": got["cam"], "img": img}
            if not keep:
                res = {k: v for k, v in got.items() if k not in ("img", "cam", "ids", "meta")}
                ts = time.time()
                res["png"] = _save(img, _out(place, f"at-{_slug(th['name'])}-{got['side']}"), got["meta"])
                save_ids(res["png"], got["ids"])
                spent["save_s"] = round(time.time() - ts, 2)
    elif verb == "orbit":
        th = sc.resolve(pos[0])
        tw, thh = w, h
        tiles, caps, rms = [], [], []
        for s in ("n", "e", "s", "w"):
            c = room_cam(sc, th, s, height, tw, thh, o) if inside else \
                geom.frame(th["lo"], th["hi"], s, height, tw, thh, ground_z=sc.ground_under(th["lo"], th["hi"]))
            c = past_trees(c, th)
            img, r = shot(c, th)
            rms.append(r["ms"])
            if not plain:
                img, _ = draw.annotate(img, c, sc, th, f"from {s.upper()}", grid=bool(o.get("grid")))
            tiles.append(img)
            caps.append({"side": s} | (r.get("score") or {}))
        timing |= {"shot_ms": rms}
        res = {"cam": None, "img": draw.sheet(tiles, 2) if keep else None}
        if not keep:
            png, files = save_panels(_out(place, f"orbit-{_slug(th['name'])}"), tiles, 2)
            img = tiles[0]
            res = {"png": png, "panels": files, "thing": th["name"], "tiles": caps}
    elif verb in ("along", "strip"):   # a street end to end, or a way in station by station, at eye height
        if verb == "strip":
            line, thr = strip_line(sc, place, pos)
            stops_, labels = strip_stops(line, thr, o.get("stations"), inside=not o.get("no-inside"))
        else:
            line = along_line(sc, pos)
            stops_ = along_stops(line, max(1, int(o.get("n", 3))))
            labels = [f"along {k + 1}/{len(stops_)}" for k in range(len(stops_))]
        n = len(stops_)
        tiles, caps, rms = [], [], []
        for k, (st0, ahead) in enumerate(stops_):
            th = sc.resolve(f"{ahead[0]:.0f},{ahead[1]:.0f}")
            if len(ahead) > 2:   # a walked surface's height (a deck, a city world's paved street with no land under it)
                z = float(ahead[2]) - framing.STAND_EYE
                th = dict(th, lo=[th["lo"][0], th["lo"][1], z], hi=[th["hi"][0], th["hi"][1], z + framing.STAND_EYE])
            img = c = sco = None
            why = []
            for st in along_tries(st0, ahead, sc.ground):   # a crown or a leaf over the stop: a pace on or back, then lower
                try:
                    c = framing.stand_camera(drawn(sc, bool(o.get("no-plants"))), sc.ground, st, th["lo"], th["hi"], w, h)
                except ValueError as e:
                    why.append(str(e))
                    continue
                c |= {"grass": not o.get("no-grass"), "space": space}
                img, r = shot(c, th)
                rms.append(r["ms"])
                sco = r.get("score") or {"capture": "good"}
                if sco.get("capture") != "failed" or not along_plant_fault(sco.get("why")):
                    break
                why.append(sco.get("why") or "")
            if img is None:
                caps.append({"stop": k, "at": [round(v) for v in st0[:2]], "capture": "failed", "why": "; ".join(why)})
                continue
            if not plain:
                img, _ = draw.annotate(img, c, sc, th, f"{labels[k]} from {c['pos'][0]:.0f},{c['pos'][1]:.0f}",
                                       grid=bool(o.get("grid")))
            tiles.append(img)
            caps.append({"stop": k, "label": labels[k], "at": [round(v) for v in c["pos"][:2]], "looking_at": [round(v) for v in ahead[:2]],
                         "tried": len(why) + 1} | sco)
        timing |= {"shot_ms": rms}
        if not tiles:
            raise ValueError("along: no stop on the line had ground to stand on: " + "; ".join(x.get("why", "") for x in caps))
        if verb == "strip":   # what the sheet does and does not show, in the slot after the last still
            tiles.append(draw.legend_tile(tiles[0].size, STRIP_LEGEND if not o.get("no-grass") else STRIP_LEGEND_NO_GRASS))
        res = {"cam": None, "img": draw.sheet(tiles, min(3, len(tiles))) if keep else None}
        if not keep:
            png, files = save_panels(_out(place, f"{verb}-{_slug(pos[0])}"), tiles, min(3, len(tiles)))
            img = tiles[0]
            res = {"png": png, "panels": files, "tiles": caps}
    elif verb == "walk":
        a, b = sc.resolve(pos[0]), sc.resolve(pos[1])
        pa, pb = _point(a), _point(b)
        lines = [p["points"] for p in sc.files.get("paths") or [] if p.get("points")] if not inside else []
        way = geom.route(lines, pa, pb)
        n = int(o.get("n", 6)) if "n" in o else 6
        tw, thh = w, h
        tiles, caps, rms = [], [], []
        if inside and len(way) >= 2:   # in a room the walk stops a pace short of its end, facing where it arrives
            (ax_, ay_, *_), (bx_, by_, *rest) = way[-2], way[-1]
            ln = math.hypot(bx_ - ax_, by_ - ay_)
            if ln > 2 * PACE:
                f = (ln - PACE) / ln
                way = list(way[:-1]) + [[ax_ + (bx_ - ax_) * f, ay_ + (by_ - ay_) * f, *rest]]
        sts = geom.stations(way, n)
        if inside:   # in a room the walk stops at its last walkable point: no station off the room's floor
            sts = [(p, dv) for p, dv in sts if sc.ground.height(p[0], p[1]) is not None] or sts
            n = len(sts)
        for i, (p, dv) in enumerate(sts):
            # a person's eye on the walkable ground or a deck at the station, stepped aside out of any piece
            st = framing.stand(p, [-dv[0], -dv[1]], 60.0, floor_fn(sc, place, inside), framing.blocker(sc.everything(), None if inside else sc.ground),
                               scales=(1.0, 0.0, 2.0, 3.0), turns=(0, 90, -90, 180), ground=sc.ground)
            eye = st["pos"] if st else [p[0], p[1], _floor_at(sc, p[0], p[1]) + geom.EYE]
            if not st:
                framing.over_water(sc.ground, eye)
            c = {"pos": eye, "target": [p[0] + dv[0] * 800, p[1] + dv[1] * 800, eye[2] - geom.EYE * 0.3],
                 "up": [0, 0, 1], "fov": 70, "w": tw, "h": thh, "near": 8, "far": 7000}
            img, r = shot(c)
            caps.append({"station": i + 1} | {k: v for k, v in (r.get("score") or {}).items() if k in ("capture", "why", "occluders")})
            rms.append(r["ms"])
            heading = (math.degrees(math.atan2(dv[0], dv[1])) + 360) % 360
            if not plain:
                img, _ = draw.annotate(img, c, sc, None, f"{i + 1}/{n} heading {heading:.0f}", grid=False)
            tiles.append(img)
        timing |= {"shot_ms": rms}
        res = {"cam": None, "img": draw.sheet(tiles, 3) if keep else None}
        if not keep:
            png, files = save_panels(_out(place, f"walk-{_slug(a['name'])}-{_slug(b['name'])}"), tiles, 3)
            img = tiles[0]
            res = {"png": png, "panels": files, "route_len": round(_len(way)), "tiles": caps,
                   "route": [[round(v) for v in q] for q in way]}
    elif verb == "section":
        slab = float(o.get("slab", 96))
        if o.get("axis") or len(pos) == 1:
            th = sc.resolve(pos[0])
            if len(th["pieces"]) == 1:
                A, B = geom.long_axis(th["pieces"][0])
            else:
                lo, hi = th["lo"], th["hi"]
                if hi[0] - lo[0] >= hi[1] - lo[1]:
                    A, B = [lo[0] - 300, (lo[1] + hi[1]) / 2], [hi[0] + 300, (lo[1] + hi[1]) / 2]
                else:
                    A, B = [(lo[0] + hi[0]) / 2, lo[1] - 300], [(lo[0] + hi[0]) / 2, hi[1] + 300]
            title = f"section along {th['name']}"
        else:
            A, B = [_xy(sc, pos[0]), _xy(sc, pos[1])]
            title = f"section {pos[0]} to {pos[1]}"
        cam, crossed, prof = section_setup(sc, A, B, slab, w, h)
        img, r = shot(cam)
        timing |= {"shot_ms": r["ms"], "draw_ms": r["draw_ms"]}
        if not plain:
            img = draw.annotate_section(img, cam, sc, prof, crossed, title + f" (slab {say(slab)} each side, looking {_facing(cam)})")
        res = {"cam": cam, "img": img}
        if not keep:
            res = {"png": _save(img, _out(place, "section"), cam), "line": [A, B], "crossed": crossed}
    elif verb == "overview" and inside and o.get("arrival"):
        cam = arrival_cam(sc, None if o["arrival"] in ("door", "1", True) else o["arrival"], w, h)
        img, r = shot(cam)
        name = sc.info.get("name") or space
        if not plain:
            img, _ = draw.annotate(img, cam, sc, None, f"{name}: as a player arrives ({cam['by']})", grid=False)
        timing |= {"shot_ms": r["ms"]}
        res = {"cam": cam, "img": img}
        if not keep:
            res = {"png": _save(img, _out(place, f"arrival-{_slug(space)}"), cam), "space": space, "by": cam["by"]}
    elif verb == "overview" and inside:
        c1, c2 = room_overview(sc, w, h, o)
        i1, r1 = shot(c1)
        i2, r2 = shot(c2)
        name = sc.info.get("name") or space
        if not plain:
            th = {"name": name, "lo": c2["box"][0], "hi": c2["box"][1]}
            i1, _ = draw.annotate(i1, c1, sc, None, f"{name}: from its door, eye height", grid=False)
            i2, _ = draw.annotate(i2, c2, sc, th, f"{name} from above, ceiling cut at {c2['ceiling']:.0f}", grid=bool(o.get("grid")))
        tiles, rms = [i2, i1], [r1["ms"], r2["ms"]]
        if o.get("walls"):   # the room's sheet: each wall at eye height from the furnished middle, in the same call
            for cw in wall_cams(sc, c2, w, h):
                iw, rw = shot(cw)
                if not plain:
                    iw, _ = draw.annotate(iw, cw, sc, None, f"{name}: {cw['label']}, eye height", grid=False)
                tiles.append(iw)
                rms.append(rw["ms"])
        img = draw.sheet(tiles, 2 if len(tiles) <= 2 else 3)
        timing |= {"shot_ms": rms}
        res = {"cam": None, "img": img}
        if not keep:
            res = {"png": _save(img, _out(place, f"overview-{_slug(space)}"), c2 | {"tiles": [c2, c1]}), "space": space,
                   "pieces": len(sc.pieces)}
    elif verb == "overview":
        cl = sc.clusters()
        keep_c = [c for c, ps in cl.items() if not c.startswith("w") and c != "outside"] or list(cl)
        allp = [p for c in keep_c for p in cl[c]] or list(sc.pieces)   # a kit-built place's refs carry no source cluster
        th = sc._of(place, "place", allp)
        c1 = geom.frame(th["lo"], th["hi"], side, "high" if o.get("high") else "oblique", w, h,   # --high, --distance k: steeper, k times as far
                        ground_z=sc.ground_under(th["lo"], th["hi"]), fill=0.95 / float(o.get("distance") or 1))
        c2 = geom.frame(th["lo"], th["hi"], "s", "top", w, h, fill=0.95)
        if o.get("no-canopy"):   # the crowns over the place's ground cut away, as every view does when asked
            c1, c2 = past_trees(c1, th), past_trees(c2, th)
        i1, r1 = shot(c1)
        i2, r2 = shot(c2)
        if not plain:
            i1, _ = draw.annotate(i1, c1, sc, th, f"{place} from {side.upper()}", grid=bool(o.get("grid")))
            i2, _ = draw.annotate(i2, c2, sc, th, f"{place} from above", grid=bool(o.get("grid")))
        img = draw.sheet([i1, i2], 2)
        timing |= {"shot_ms": [r1["ms"], r2["ms"]]}
        res = {"cam": None, "img": img}
        if not keep:
            res = {"png": _save(img, _out(place, "overview"), c1 | {"tiles": [c1, c2]})}
    else:
        raise ValueError(verb)
    if seen_past and not keep:
        res["canopy"] = seen_past
    if mesh_facts and not keep:
        res["mesh"] = {k: v for k, v in mesh_facts.items() if k not in ("built", "build")}
    if counted and not keep:
        res["census"] = census(sc, counted, d)
    th_ = locals().get("th")
    if not keep and isinstance(th_, dict) and th_.get("pieces"):   # a subject piece the game draws and the still does not
        from tools.places.look import undrawn
        nothing = [{"id": p_["id"], "edid": p_.get("edid"), "why": w_} for p_ in th_["pieces"][:400] if (w_ := undrawn.why_undrawn(p_))]
        if nothing:
            res["undrawn"] = nothing
            res["warning"] = (res.get("warning", "") + " " if res.get("warning") else "") + \
                f"{len(nothing)} piece(s) of the subject are drawn as nothing in this still (undrawn): judge them in the game, not here"
    if not keep:
        res["timing"] = timing | spent | {"total_s": round(time.time() - t0, 2)}
        res["size"] = list(img.size)
    return res


def census(sc, c: dict, d=None) -> dict:
    """What exists and what was drawn, said loudly: the page's count of pieces sent against the scene's (the numbers'),
    every model drawn as a stand-in with why, and the page's own errors since the last answer."""
    out = dict(c) | {"scene_pieces": len(sc.pieces)}
    warn = []
    if c.get("sent") is not None and c["sent"] != len(sc.pieces):
        warn.append(f"the page holds {c['sent']} pieces, the numbers {len(sc.pieces)}: they are not of one state")
    if c.get("failed"):
        warn.append(f"{c['stand_in']} pieces drawn as stand-in boxes, their model would not load: "
                    + ", ".join(f['model'] for f in c['failed'][:6]))
    errs = getattr(d, "page_errors", None) if d is not None else None
    if errs:
        out["page_errors"] = errs[:10]
        errs.clear()
    if warn:
        out["warn"] = warn
    return out


def units_aware(sc, place: str) -> None:
    """The scene's names take a unit's name too (tools/places/units.py: a house with its deck, posts, doors, steps,
    railings and hangings; a dock, walkway or bridge): the whole unit as one thing."""
    plain = sc.resolve

    def resolve(name):
        try:
            return plain(name)
        except KeyError:
            if "." not in name or "+" in name:
                raise
            if not hasattr(sc, "_units"):
                from tools.places import units
                sc._units = units.Place(place, scene=sc)
            try:
                un = sc._units.unit(name)
            except (KeyError, ValueError):
                raise KeyError(f"no thing or unit named {name!r}") from None
            ids = [pid for v in un["pieces"].values() for pid in v]
            return sc._of(un["id"], "unit", [sc.by_id[i] for i in ids if i in sc.by_id])
    sc.resolve = resolve


# ---------- what each capture shows, and trying again when it shows too little ----------
def judge(sc, c, r, th, inside) -> tuple[dict, np.ndarray]:
    """The capture's score from its id buffer (capture.score) and where its camera stands."""
    scored = capture.decode(r["ids"], *r["ref"])   # the id pass is at most 768 wide, whatever the image's size
    ids = capture.enlarge(scored, c["w"], c["h"])
    if not hasattr(sc, "_names"):
        sc._names = {p["id"]: {"edid": p.get("edid"), "kind": p.get("kind")} for p in sc.everything()}
    ins = None
    if not c.get("ortho"):
        blk = _blocker(sc, inside, bool(c.get("noplants")))
        ins = blk(c["pos"], (c.get("canopy") or {}).get("z"), (c.get("stood") or {}).get("on"))
    floor = (blk.floor_of((c.get("stood") or {}).get("on")) if not c.get("ortho") else None) or set()
    if th and th.get("point") and not c.get("ortho"):   # a paved court, a deck: the ground of a point it covers
        floor = floor | floor_under(sc.pieces, th["point"])
    subj = {p["id"] for p in (th or {}).get("pieces", [])}
    near, on = {}, None
    if not c.get("ortho"):
        pos = np.asarray(c["pos"], float)
        n = float(scored.size)
        vals, counts = np.unique(scored, return_counts=True)
        for v, k in zip(vals.tolist(), counts.tolist()):   # how far each piece that covers the frame lies from the lens
            if v >= r["id0"] and v - r["id0"] < len(r["table"]) and k / n > capture.NEAR_SHARE:
                p = sc.by_id.get(r["table"][v - r["id0"]][0])
                if p is not None and p["id"] not in floor:   # the deck stood on is the camera's ground
                    near[p["id"]] = lens_distance(p, pos)
        if th and th.get("pieces") and not c.get("part"):   # taken from on or inside its own subject
            lo, hi = np.asarray(th["lo"], float), np.asarray(th["hi"], float)
            if np.all(pos[:2] >= lo[:2]) and np.all(pos[:2] <= hi[:2]) and lo[2] <= pos[2] <= hi[2] + capture.ON_SUBJECT * geom.EYE:
                on = "the camera stands on or inside its own subject"
    s = capture.score(scored, r["table"], r["id0"], subj, r.get("wide"), sc._names, ins,
                      ground_needed=not inside and not c.get("ortho"), part=bool(c.get("part")), near=near, on_subject=on,
                      backdrop=room_shells(sc) if inside else None,
                      eye_in_room=bool(inside and not c.get("ortho") and not c.get("clip")),   # a cut-away looks in from outside
                      floor=floor)
    return s, ids


FLOOR_RISE = 60.0   # a built surface this little over the land at a point is that point's ground (a court's paving)


def floor_under(pieces: list[dict], point) -> set[str]:
    """The built pieces that are the ground at a point: a static or building whose real triangles face up over it
    within FLOOR_RISE of the point's land (a paved court, a deck at the land), so a view of a paved space has ground."""
    from tools.places.look import rays
    from tools.places.seat import top_at
    x, y, z = (float(v) for v in point[:3])
    out = set()
    for p in pieces:
        if p.get("kind") not in ("static", "building") or not p.get("model") or not p.get("m") or not p.get("lo"):
            continue
        m = np.asarray(p["m"], float)
        loc = np.linalg.solve(m, np.array([x, y, z, 1.0]))[:2]
        if np.any(loc < np.asarray(p["lo"][:2], float)) or np.any(loc > np.asarray(p["hi"][:2], float)):
            continue
        t = top_at(rays.world_tris(p), x, y)
        if t is not None and abs(t - z) <= FLOOR_RISE:
            out.add(p["id"])
    return out


def lens_distance(p: dict, pos) -> float:
    """How far a piece's solid lies from the camera: its box in its own frame; a tree's trunk and crown only (its box
    is mostly air)."""
    m = np.asarray(p["m"], float)
    loc = np.linalg.solve(m, np.array([*pos[:3], 1.0]))[:3]
    lo, hi = np.asarray(p["lo"], float), np.asarray(p["hi"], float)
    boxes = [(lo, hi)]
    if p.get("kind") == "tree":
        mid, half = (lo + hi) / 2, (hi - lo) * capture.TRUNK
        zc = lo[2] + (hi[2] - lo[2]) * capture.CROWN_FROM
        boxes = [(np.array([mid[0] - half[0], mid[1] - half[1], lo[2]]), np.array([mid[0] + half[0], mid[1] + half[1], zc])),
                 (np.array([lo[0], lo[1], zc]), hi)]
    scale = float(np.linalg.norm(m[:3, 0])) or 1.0
    return min(float(np.linalg.norm(np.maximum(0, np.maximum(a - loc, loc - b)))) for a, b in boxes) * scale


def room_shells(sc) -> set:
    """The ids of a room's own shell (capture.shell: the walls, a cave mound, a kit room's halls and chambers)."""
    if not hasattr(sc, "_shells"):
        sc._shells = {p["id"] for p in sc.pieces if capture.shell(p)}
    return sc._shells


def street_sheet(d, place, strokes, args, refs, o, space) -> dict:
    """`at a b c --street D --sheet`: each thing seen from its street stand (or its usual view without --street), one
    contact sheet, each tile labelled with the thing and the distance; a thing with no stand is a row of `missed`."""
    rest = [a for a in args if a not in refs and a != "--sheet"]
    imgs, caps, rows, missed = [], [], [], []
    for ref in refs:
        try:
            got = view(d, place, strokes, "at", [ref, *rest], keep=True, space=space)
        except (ValueError, KeyError) as e:
            missed.append({"ref": ref, "why": str(e)})
            continue
        stt = got.get("street")
        imgs.append(got["img"])
        caps.append(f"{ref} {stt['walked_m']:g} m" if stt else ref)
        rows.append({"ref": ref, "stand": got["cam"].get("pos")} | ({"walked_m": stt["walked_m"], "way": stt["way"]} if stt else {}))
    if not imgs:
        raise ValueError(f"no thing could be seen: {missed}")
    img = draw.sheet(imgs, min(3, len(imgs)), caps)
    tag = f"-street{o['street']}" if o.get("street") is not None else ""
    return {"tiles": rows, "missed": missed, "png": _save(img, _out(place, f"sheet{tag}-{len(imgs)}"))}


def lit_fill(inside: bool, o: dict) -> bool:
    """Whether a view adds the neutral fill light: only with --lit (for judging shape). Without it a view is lit as
    the game lights it: a room by its cell's own ambient and lights (`--own-light` says the same, kept for old
    calls), the outside by day."""
    return bool(o.get("lit"))


PLANT_KINDS = {"tree", "plant", "groundcover"}   # what --no-plants leaves out, as the studio's hide-plants switch


def drawn(sc, no_plants: bool = False) -> list[dict]:
    """The pieces a view draws: every one, or with --no-plants all but the trees, plants and ground cover."""
    return [p for p in sc.everything() if p.get("kind") not in PLANT_KINDS] if no_plants else sc.everything()


def _blocker(sc, inside, no_plants: bool = False):
    key = "_blocked_np" if no_plants else "_blocked"
    if not hasattr(sc, key):
        setattr(sc, key, framing.blocker(drawn(sc, no_plants), None if inside else sc.ground))
    return getattr(sc, key)


def helper_label(sc):
    def label(row):
        p = sc.by_id.get(row[0]) or {"model": row[2]}
        if row[3]:
            return f"model did not load: {row[2].rsplit(chr(92), 1)[-1]} ({p.get('edid') or row[0]})"
        return f"{capture.helper_kind(p) or 'helper'}: {p.get('edid') or row[2]}"
    return label


def save_ids(png: str, got: dict | None) -> None:
    """The id buffer beside the image, for pick: what is drawn at each pixel."""
    if not got:
        return
    np.savez_compressed(png + ".ids.npz", **{f"ids{k}": t["ids"].astype(np.int32) for k, t in enumerate(got)},
                        tables=json.dumps([t["table"] for t in got]), id0=got[0]["id0"])


def floor_fn(sc, place, inside):
    """Where a person stands at (x, y): the built walkable mesh where it is loaded (the triangle nearest the ground),
    else the top of a deck, bridge or walkway over the ground there, else the ground."""
    if inside:
        return lambda x, y: _floor_at(sc, x, y)
    M = next((m for k, m in _MESH.items() if f"/{place}/" in k[0] or place in k[0]), None)
    decks = [(p, *geom.aabb(p)) for p in sc.pieces if geom.is_span(p) and p.get("model")]

    def f(x, y):
        g = sc.ground.height(x, y)
        if g is None:
            return None
        if M is not None:
            t, z = M.tri_at(x, y, g, tol=600)
            if t >= 0:
                return float(z)
        top = None
        for p, lo, hi in decks:
            if lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and g - 50 <= hi[2] <= g + 600:
                top = max(top or -1e9, float(hi[2]))
        return top if top is not None else float(g)
    return f


def make_cam(sc, place, th, side, height, w, h, o, inside, scale, gz) -> dict | None:
    """One try's camera: framed on the thing from a side and height, `scale` times as far; from the eye, standing on
    what a person stands on, never inside a piece (None when no such spot is near)."""
    if inside:
        return room_cam(sc, th, side, height, w, h, o)
    c = geom.frame(th["lo"], th["hi"], side, height, w, h, ground_z=gz, fill=0.85 / scale)
    if height != "eye":
        return c
    t = np.asarray(c["target"], float)
    away = np.asarray(c["pos"], float)[:2] - t[:2]
    want = float(np.linalg.norm(away))
    st = framing.stand(t, away, want, floor_fn(sc, place, inside), _blocker(sc, inside, bool(o.get("no-plants"))), ground=sc.ground)
    if st is None:
        return None
    c["pos"] = st["pos"]
    horiz = float(np.linalg.norm(np.asarray(st["pos"][:2]) - t[:2]))
    mid = (float(th["lo"][2]) + float(th["hi"][2])) / 2
    c["target"][2] = round(max(gz + geom.EYE * 0.6, min(mid, st["pos"][2] + horiz * 0.25)), 2)
    c["far"] = round(horiz + 3 * want + 2000)
    c["stood"] = {"floor": st["floor"], "scale": st["scale"], "turn": st["turn"]}
    return c


TRY_IDS_ONLY = os.environ.get("LOOK_TRY_IDS_ONLY", "1") != "0"   # `at`'s framing tries scored without a colour render


def framed(sc, place, th, side, height, w, h, o, inside, space, plain, shot, past_trees) -> dict:
    """`at`: the asked view, judged; when it fails, the next try (other sides, further, higher, the canopy cut) until
    one is good or none is to be had. A tall thing (a great tree, a pyramid) is framed whole, and a second view shows
    its base."""
    t0 = time.time()
    if inside and height in ("oblique", "eye") and th.get("pieces"):
        return room_framed(sc, place, th, side if o.get("from") else None, w, h, o, space, plain, shot, t0)
    gz = sc.ground_under(th["lo"], th["hi"])
    tall =not inside and framing.is_tall(th["lo"], th["hi"]) and height in ("oblique", "eye")
    attempts, metas, idl = [], [], []

    def first_good(sub, hh0, title, part=False):
        best = None
        best_try: list = [None]   # the ids-only try that saw most of its subject
        for s, hh, scale, cut in framing.candidates(side, hh0, bool(o.get("no-canopy")), n=1 if o.get("once") else 12,
                                                   distance=float(o.get("distance") or 1.0)):
            c = make_cam(sc, place, sub, s, hh, w, h, o, inside, scale, gz)
            att = {"view": title, "side": s, "height": hh, "distance": scale, "canopy_cut": cut}
            if c is None:
                attempts.append(att | {"capture": "failed", "why": "no spot a person can stand there"})
                continue
            c |= {"grass": not o.get("no-grass"), "space": space, "part": part}
            c = (c | {"canopy": {"z": canopy.cut_height(gz)}}) if cut and not inside else past_trees(c, th)
            if TRY_IDS_ONLY and not o.get("once"):   # the try judged by its id buffer alone; the good one drawn whole
                _, r = shot(c | {"ids_only": True}, th)
                if (r.get("score") or {"capture": "good"})["capture"] != "good":
                    att |= {k: v for k, v in (r.get("score") or {}).items()}
                    attempts.append(att)
                    if best_try[0] is None or att.get("subject_seen", 0) > best_try[0][1].get("subject_seen", 0):
                        best_try[0] = (c, att)
                    continue
            img, r = shot(c, th)
            sco = r.get("score") or {"capture": "good"}
            if not plain:
                img, _ = draw.annotate(img, c, sc, sub, f"{th['name']}{title} from {s.upper()}, {hh}"
                                       f"{', x%.1f' % scale if scale != 1 else ''}{', canopy cut' if cut else ''}", grid=bool(o.get("grid")))
            att |= {k: v for k, v in sco.items()}
            got = (img, r, c, att)
            if sco["capture"] == "good":
                return got
            att["png"] = _save(img, _out(place, f"at-failed-{_slug(th['name'])}-{s}-{hh}"), c)
            attempts.append(att)
            if best is None or sco.get("subject_seen", 0) > best[3].get("subject_seen", 0):
                best = got
        if best is None and best_try[0] is not None:   # no try was good: the best of them drawn whole, marked
            c, _ = best_try[0]
            img, r = shot(c, th)
            att = {"view": title, **(r.get("score") or {})}
            if not plain:
                img, _ = draw.annotate(img, c, sc, sub, f"{th['name']}{title}", grid=bool(o.get("grid")))
            best = (img, r, c, att)
        if best is None:
            return None
        img, r, c, att = best
        return img, r, c, att | {"none_good": True}

    views = [(th, "oblique" if tall else height, " whole" if tall else "", False)]
    if tall:
        lo, hi = framing.base_box(th["lo"], th["hi"])
        views.append((dict(th, lo=lo, hi=hi), "eye", " base", True))
    shots, final = [], []
    for sub, hh0, title, part in views:
        got = first_good(sub, hh0, title, part)
        if got is None:
            final.append({"view": title.strip() or "view", "capture": "failed", "why": "no camera could be placed"})
            continue
        img, r, c, att = got
        shots.append(img)
        metas.append(c)
        idl.append({"ids": r["ids_arr"], "table": r["table"], "id0": r["id0"]} if "ids_arr" in r else None)
        final.append(att)
    if not shots:
        raise ValueError(f"no capture of {th['name']} could be made: {attempts[-1]['why'] if attempts else '?'}")
    img = shots[0] if len(shots) == 1 else draw.sheet(shots, 2)
    meta = metas[0] if len(metas) == 1 else metas[0] | {"tiles": metas}
    out = {"thing": th["name"], "kind": th["kind"], "side": final[0].get("side", side), "views": final, "img": img,
           "cam": metas[0], "meta": meta, "ids": [x for x in idl if x] or None,
           "timing": {"tries": len(attempts) + len(final), "framed_s": round(time.time() - t0, 2)}}
    out["capture"] = "failed" if any(v.get("capture") == "failed" for v in final) else "good"
    if out["capture"] == "failed":
        out["why"] = "no good capture to be had: " + "; ".join(sorted({a.get("why", "") for a in attempts}))[:600]
    if attempts:
        out["failed_tries"] = [{k: a[k] for k in ("view", "side", "height", "distance", "canopy_cut", "why", "png") if k in a}
                               for a in attempts]
    return out


# ---------- inside a room ----------
ROOM_SEEN = 0.80    # an eye stand in a room must see this share of the thing's own pixels, else the cut-away is tried
ROOM_TRIES = 6      # the best stands by the rays, each judged by its id buffer
LUM_FLOOR = 40.0    # mean luminance (0-255) of the thing's pixels under which the neutral fill is added (measured on
                    # Gideon's Lodge3 and Lodge6 beds 2026-12-20: 5 in the room's own light, 62 with the fill)


def subject_lum(img, r: dict, th: dict) -> float | None:
    """Mean luminance of the thing's own pixels in a still (its id buffer says which)."""
    if img is None or "ids_arr" not in r:
        return None
    ids = r["ids_arr"]
    want = [r["id0"] + i for i, row in enumerate(r["table"]) if row[0] in {p["id"] for p in th["pieces"]}]
    m = np.isin(ids, want)
    a = np.asarray(img.convert("RGB"), float)
    if a.shape[:2] != m.shape or not m.any():
        return None
    return float((a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722)[m].mean())


def room_framed(sc, place, th, side, w, h, o, space, plain, shot, t0) -> dict:
    """`at` inside a room: the stand on the room's floor that sees most of the thing whole with no void in the frame
    (roomstand: rays order the stands, the id buffer judges the best few); where none sees ROOM_SEEN of it, the
    cut-away from above with the ceiling cut just over the thing, when it shows more, and a finding with the best
    stand's share. A thing left darker than LUM_FLOOR by the room's own light is drawn again with the neutral fill."""
    from tools.places.look import roomstand
    lo, hi = th["lo"], th["hi"]
    tr = time.time()
    found = roomstand.stands(sc.ground, sc.everything(), th["pieces"], lo, hi,
                             geom.SIDES.get(side) if side else None, keep=ROOM_TRIES)
    rays_s = round(time.time() - tr, 2)
    tries, best = [], None
    for s in found[:ROOM_TRIES]:
        c = roomstand.camera(s["eye"], lo, hi, w, h, space) | {"grass": False}
        _, r = shot(c | {"ids_only": True}, th)
        sco = r.get("score") or {}
        tries.append({"stand": [round(v) for v in s["eye"]], "rays_seen": s["seen"], **{k: sco.get(k) for k in ("subject_seen", "capture", "why")}})
        if sco.get("capture") == "good" and (best is None or sco["subject_seen"] > best[1]["subject_seen"]):
            best = (c, sco)
        if best and best[1]["subject_seen"] >= ROOM_SEEN:
            break
    finding = None
    if best is None or best[1]["subject_seen"] < ROOM_SEEN:
        cut = room_cam(sc, th, side or "se", "high", w, h, o)
        cut["clip"] = [[0.0, 0.0, -1.0, float(hi[2]) + 40.0]]   # the ceiling cut just over the thing
        _, r = shot(cut | {"ids_only": True}, th)
        sco = r.get("score") or {}
        tries.append({"stand": "cut-away from above", **{k: sco.get(k) for k in ("subject_seen", "capture", "why")}})
        eye_seen = best[1]["subject_seen"] if best else 0.0
        finding = (f"no stand in the room sees {ROOM_SEEN:.0%} of it: the best eye stand sees {eye_seen:.0%}"
                   + ("" if found else " (no stand on the floor round it is closed in by the room)"))
        if sco.get("capture") == "good" and sco.get("subject_seen", 0) > eye_seen:
            best = (cut, sco)
            finding += f"; shown from above with the ceiling cut over it ({sco['subject_seen']:.0%} seen)"
    if best is None:
        raise ValueError(f"no capture of {th['name']} could be made in the room: {finding}")
    c = best[0]
    if o.get("lit"):
        c = c | {"fill": True}
    img, r = shot(c, th)
    lum = subject_lum(img, r, th)
    if lum is not None and lum < LUM_FLOOR and not c.get("fill"):
        c = c | {"fill": True}
        img, r = shot(c, th)
        lum2 = subject_lum(img, r, th)
        c["lum"] = {"own_light": round(lum, 1), "with_fill": None if lum2 is None else round(lum2, 1)}
    sco = r.get("score") or {"capture": "good"}
    view_ = "eye" if not c.get("clip") else "cut-away"
    if not plain:
        cap = f"{th['name']} from {','.join(f'{v:.0f}' for v in c['pos'])} ({view_})"
        if c.get("lum"):
            cap += f"; fill light added (the room's own light left it at {c['lum']['own_light']:.0f}/255)"
        img, _ = draw.annotate(img, c, sc, th, cap, grid=bool(o.get("grid")))
    att = {"view": view_, **sco}
    out = {"thing": th["name"], "kind": th["kind"], "side": side or "room", "views": [att], "img": img, "cam": c, "meta": c,
           "ids": [{"ids": r["ids_arr"], "table": r["table"], "id0": r["id0"]}] if "ids_arr" in r else None,
           "timing": {"tries": len(tries) + 1, "rays_s": rays_s, "rays": dict(roomstand.SPENT), "framed_s": round(time.time() - t0, 2)},
           "capture": sco.get("capture", "good"), "stand": c["pos"], "room_tries": tries}
    if finding:
        out["finding"] = finding
    if c.get("lum"):
        out["light"] = c["lum"]
    if sco.get("capture") == "failed":
        out["why"] = sco.get("why")
    return out


def _floor_at(sc, x, y, z=None):
    g = sc.ground.height(x, y)
    return sc.ground.floor if g is None else g


def _ceiling(sc, o, over: float = 0.0) -> list | None:
    """A clip plane that cuts away what rises over the floor by more than the ceiling height (--ceiling u) or over."""
    top = sc.ground.floor + max(float(o.get("ceiling", room.CEILING)), over)
    return [0.0, 0.0, -1.0, top]


def covers_room(sc, p, cut: float) -> bool:
    """Whether a shell piece of a room has surface over the room's furnishing, higher than the furnishing and under
    the plan cut (a cave dome lower than the cut): it is left out of the plan view, which then shows the furnishing."""
    from tools.places import interiors, shape
    things = interiors.furnishing(sc.pieces)
    if not things:
        return False
    tops: dict = {}
    for t in things:
        c = (int(np.floor(t["m"][0][3] / 48.0)), int(np.floor(t["m"][1][3] / 48.0)))
        tops[c] = max(tops.get(c, -1e9), float(t["m"][2][3]))
    P = shape.posed(p).P
    for (a, b), z in zip(np.floor(P[:, :2] / 48.0).astype(int), P[:, 2]):
        t = tops.get((int(a), int(b)))
        if t is not None and t + 40 < z < cut:
            return True
    return False


def furnished_box(sc, box, pad: float = 300.0) -> tuple:
    """A room's plan box narrowed to where its furnishing stands (pad round it): one room of a shared cell carries the
    whole cell's floor and the cave round it, and a frame on that shows the room as a speck."""
    from tools.places import interiors
    xy = np.array([[p["m"][0][3], p["m"][1][3]] for p in interiors.furnishing(sc.pieces)] or [[0.0, 0.0]])
    if len(xy) < 3:
        return box
    x1, y1, x2, y2 = box
    n = (max(x1, float(xy[:, 0].min()) - pad), max(y1, float(xy[:, 1].min()) - pad),
         min(x2, float(xy[:, 0].max()) + pad), min(y2, float(xy[:, 1].max()) + pad))
    return n if n[0] < n[2] and n[1] < n[3] else box


def low_ceiling(sc, margin: float = 10.0) -> float:
    """How high over the floor a room's plan view is cut: the room's ceiling height (room.CEILING), or lower where the
    room's shell (a building or static wider than capture.ROOM_SHELL, a cave mound) comes down over its furnishing,
    so a low cave roof never hides the room from above. Never under a person's height."""
    from tools.places import interiors
    from tools.places.look import capture
    f = sc.ground.floor
    shells = [p for p in sc.pieces if p.get("model") and p.get("kind") in ("building", "static")
              and capture._plan(p) > capture.ROOM_SHELL]
    things = interiors.furnishing(sc.pieces)
    if not shells or not things:
        return room.CEILING
    from tools.places import shape
    xy = np.array([[p["m"][0][3], p["m"][1][3]] for p in things])
    low = room.CEILING
    for p in shells:
        P = shape.posed(p).P
        P = P[P[:, 2] > f + geom.PERSON]
        if not len(P):
            continue
        cells = {(int(a), int(b)) for a, b in np.floor(xy / 48.0)}   # the 48-unit squares the things stand in
        k = np.floor(P[:, :2] / 48.0).astype(int)
        over = P[np.fromiter(((int(a), int(b)) in cells for a, b in k), bool, len(k)), 2]
        if len(over):
            low = min(low, float(over.min()) - f - margin)
    return max(low, geom.PERSON)


def room_cam(sc, th, side, height, w, h, o) -> dict:
    """A framed look at a thing inside a room: from the eye, the camera stands on the room's floor no further than the
    floor goes (a wall behind it is never in the way); from above, the ceiling is cut away."""
    gz = _floor_at(sc, (th["lo"][0] + th["hi"][0]) / 2, (th["lo"][1] + th["hi"][1]) / 2)
    cam = geom.frame(th["lo"], th["hi"], side, height, w, h, ground_z=gz)
    if height == "eye":
        t = np.asarray(cam["target"], float)
        u = np.asarray(cam["pos"], float)[:2] - t[:2]
        want = float(np.linalg.norm(u))
        got = room.stand_inside(sc.ground, t, u, want, blocks=room.walls(sc.pieces))
        xy = t[:2] + u / max(want, 1e-9) * got
        cam["pos"] = [round(float(xy[0]), 2), round(float(xy[1]), 2), round(_floor_at(sc, *xy) + geom.EYE, 2)]
        cam["near"] = 4
        if got < want:   # nearer than the frame wanted: a wider lens keeps the thing in
            cam["fov"] = 75
    else:
        cam["clip"] = [_ceiling(sc, o, float(th["hi"][2]) - sc.ground.floor + 40 if th.get("kind") == "piece" else 0.0)]
    return cam


STEP_IN = 128.0    # the eye view of a room stands this far in from where the way in lands


def first_step_in(sc, at, box, inset: float = 60.0):
    """Where a player first stands inside the furnished room: the way in's landing when it lies within the room's
    furnished box, else the walkable floor nearest it inside that box (a door at the end of an entry passage through a
    cave mound lands in the passage, whose walls fill an eye view from there)."""
    x1, y1, x2, y2 = box
    at = np.asarray(at, float)
    if x1 + inset <= at[0] <= x2 - inset and y1 + inset <= at[1] <= y2 - inset:
        return at
    C = sc.ground.centres() if len(sc.ground.T) else np.zeros((0, 3))
    C = C[(C[:, 0] >= x1 + inset) & (C[:, 0] <= x2 - inset) & (C[:, 1] >= y1 + inset) & (C[:, 1] <= y2 - inset)] if len(C) else C
    if not len(C):
        return np.array([min(max(at[0], x1 + inset), x2 - inset), min(max(at[1], y1 + inset), y2 - inset)])
    return C[np.argmin(np.hypot(C[:, 0] - at[0], C[:, 1] - at[1])), :2].astype(float)


def entry_target(at, mid, facing):
    """Where the entering view looks: the way the player faces on landing (the arrival's turn), as the game shows
    the room first; with no turn known, the room's middle, or north when the landing is at the middle."""
    at, mid = np.asarray(at, float), np.asarray(mid, float)
    if facing is not None:
        return at + np.asarray(facing, float) * 400.0
    return mid if float(np.linalg.norm(mid - at)) > 200 else at + np.array([0, 400.0])


ARRIVAL_EYE = 135.0    # a player's eye over the floor in the game's first-person view
ARRIVAL_PITCH = 8.0    # degrees the view rests below level on arriving


def arrival(sc, door: str | None = None) -> tuple[list, float | None, str]:
    """Where a way into the room lands a player and the way they face: (xyz, heading z or None, the door's id). The
    door named (a ref of any space whose door leads into this room), else the room's own way in (space.json
    `door_from`), else the first door anywhere that leads here."""
    rows = [r for sp in sc.files["spaces"].values() for r in sp.get("refs") or [] if (r.get("door") or {}).get("to_pos")]
    into = [r for r in rows if (r["door"].get("to_space") or r["door"].get("to")) in (sc.space, None)]
    pick = next((r for r in rows if r["id"] == door), None) if door else \
        next((r for r in into if r["id"] == sc.info.get("door_from")), None) or next(iter(into), None)
    if pick is None:
        raise ValueError(f"no door leads into {sc.space}" + (f" by the id {door}" if door else ""))
    d = pick["door"]
    return list(d["to_pos"]), ((d.get("to_rot") or [None] * 3)[2]), pick["id"]


def arrival_cam(sc, door: str | None, w: int, h: int) -> dict:
    """The still a player sees on arriving: stood at the arrival's point and heading, the eye ARRIVAL_EYE over its
    feet, pitched ARRIVAL_PITCH down as the game's first-person view rests. One way for every room's arrival."""
    at, rz, by = arrival(sc, door)
    z = float(at[2]) + ARRIVAL_EYE   # the arrival's own height is the player's feet, as the game places them
    rz = 0.0 if rz is None else float(rz)
    fwd = np.array([math.sin(rz), math.cos(rz)])
    t = np.asarray(at[:2], float) + fwd * 400.0
    return {"pos": [float(at[0]), float(at[1]), z], "by": by,
            "target": [float(t[0]), float(t[1]), z - 400.0 * math.tan(math.radians(ARRIVAL_PITCH))], "up": [0, 0, 1],
            "fov": 75, "w": w, "h": h, "near": 4, "far": 20000, "space": sc.space}


def room_overview(sc, w, h, o) -> tuple[dict, dict]:
    """A room's overview: from its door at eye height, looking to the room's middle; and straight down on its plan
    box with the ceiling cut away."""
    x1, y1, x2, y2 = sc.plan_box
    if len(sc.ground.T):   # framed on the walkable floor within the room's box
        C = sc.ground.centres()
        x1, y1 = max(x1, float(C[:, 0].min()) - 300), max(y1, float(C[:, 1].min()) - 300)
        x2, y2 = min(x2, float(C[:, 0].max()) + 300), min(y2, float(C[:, 1].max()) + 300)
    x1, y1, x2, y2 = furnished_box(sc, (x1, y1, x2, y2))
    f = sc.ground.floor
    lo, hi = [x1, y1, f], [x2, y2, f + 200]
    top = geom.frame(lo, hi, "s", "top", w, h, fill=0.95)
    clip = _ceiling(sc, o) if "ceiling" in o else [0.0, 0.0, -1.0, f + low_ceiling(sc)]
    # the plan from above is a layout drawing: lit by the neutral fill (its own light leaves a floor seen from above dark)
    top |= {"clip": [clip], "ceiling": clip[3] - f, "box": [lo, hi], "space": sc.space, "nofog": True, "fill": True,
            "hide": sorted({sc.by_id[i]["base"] for i in room_shells(sc) if covers_room(sc, sc.by_id[i], clip[3])})}
    door = None
    try:
        door = sc.resolve("door")["pieces"][0]
    except KeyError:
        pass
    mid = np.array([(x1 + x2) / 2, (y1 + y2) / 2])
    facing = None   # the way the player faces on landing (the arrival's turn: forward is (sin z, cos z))
    if door is not None:
        ext = {r["id"]: r for r in sc.files["spaces"]["exterior"]["refs"]}.get(sc.info.get("door_from")) or {}
        arr = (ext.get("door") or {}).get("to_pos")   # where the way in lands inside the room
        rz = ((ext.get("door") or {}).get("to_rot") or [None] * 3)[2]
        facing = None if rz is None else np.array([math.sin(rz), math.cos(rz)])
        at = np.asarray(arr[:2], float) if arr else np.array([door["m"][0][3], door["m"][1][3]], float)
        # a step in from the landing: the door's own frame, the ivy or the curtain hung at it never fill the lens
        at = at + (mid - at) / max(float(np.linalg.norm(mid - at)), 1e-9) * min(STEP_IN, float(np.linalg.norm(mid - at)) / 2)
    else:
        at = mid
    at = first_step_in(sc, at, (x1, y1, x2, y2))
    z = _floor_at(sc, *at) + geom.EYE
    look = entry_target(at, mid, facing)
    eye = {"pos": [float(at[0]), float(at[1]), z], "target": [float(look[0]), float(look[1]), z - 20], "up": [0, 0, 1],
           "fov": 75, "w": w, "h": h, "near": 4, "far": 20000, "space": sc.space}
    return eye, top


def wall_cams(sc, top: dict, w: int, h: int) -> list[dict]:
    """Four eye-height views, one to each wall, each stood on the room's walkable floor farthest from that wall and
    looking across the room to it (a stand in the middle of a narrow room's box can fall in a partition): the room's
    sheet (`overview --walls`)."""
    (x1, y1, _), (x2, y2, _) = top["box"]
    C = sc.ground.centres() if len(sc.ground.T) else np.array([[(x1 + x2) / 2, (y1 + y2) / 2, 0.0]])
    C = C[(C[:, 0] >= x1) & (C[:, 0] <= x2) & (C[:, 1] >= y1) & (C[:, 1] <= y2)] if len(C) else C
    if not len(C):
        C = np.array([[(x1 + x2) / 2, (y1 + y2) / 2, 0.0]])
    cams = []
    for label, (dx, dy) in (("north wall", (0, 1)), ("east wall", (1, 0)), ("south wall", (0, -1)), ("west wall", (-1, 0))):
        far = C[int(np.argmin(C[:, 0] * dx + C[:, 1] * dy))]   # the floor farthest from the wall it faces
        at = first_step_in(sc, np.array([float(far[0]), float(far[1])]), (x1, y1, x2, y2))
        z = _floor_at(sc, *at) + geom.EYE
        cams.append({"pos": [float(at[0]), float(at[1]), z], "target": [float(at[0]) + dx * 500, float(at[1]) + dy * 500, z - 60],
                     "up": [0, 0, 1], "fov": 75, "w": w, "h": h, "near": 4, "far": 20000, "space": sc.space, "label": label})
    return cams


def voids(d, place, strokes, sc, n: int = 16, size: int = 48) -> list[dict]:
    """Openings onto the void: from n points spread over the room's walkable floor, at eye height, a cube of looks
    with a background no model has; each way out of the shell (a cut room's edge left open, a hole) as where it meets
    the room's plan box, which way it lies and the floor points that see it."""
    C = sc.ground.centres()
    if not len(C):
        return [{"why": "the room has no walkable mesh to look out from: openings not tested"}]
    pts = room.spread(C, n, sc.ground.area())
    pts = [[round(float(p[0]), 1), round(float(p[1]), 1), round(float(p[2]) + geom.EYE, 1)] for p in pts]
    d.open(place, sc.space)
    d.sync(strokes)
    d.go(sc.space)
    looks = d.page.evaluate("([p, s]) => agent.voids(p, s)", [pts, size])
    return room.openings(looks, sc.plan_box)


VIEW_W, VIEW_H = 1920, 1440     # a single view, and each panel of an orbit, a walk or an overview (4:3)
INDEX_W, INDEX_H = 640, 480     # a panel as it stands on an index sheet


def draw_w():
    return VIEW_W


def draw_h():
    return VIEW_H


ALONG_AHEAD = 1600.0   # an along view looks this far down the line from where it stands


def along_line(sc, pos: list[str]) -> list:
    """The line an `along` view walks: a path row by its id (or the id's last characters) or its name, else the
    points given as x,y."""
    if len(pos) == 1 and "," not in pos[0]:
        want = pos[0].lower()
        for p in sc.files.get("paths") or []:
            if p.get("points") and (p["id"].lower().endswith(want) or str(p.get("name") or "").lower() == want):
                return [q[:2] for q in p["points"]]
        raise ValueError(f"along: no path {pos[0]!r} (a path's id, its last characters or its name; or x,y points)")
    pts = [[float(v) for v in q.split(",")[:2]] for q in pos]
    if len(pts) < 2:
        raise ValueError("along <path id or name> | <x1,y1> <x2,y2> ...")
    return pts


ALONG_PACE = 160.0    # an along stop under a crown steps this far on or back along the line
ALONG_LOW_EYE = 70.0  # and last stands with the eye this high over the ground (a crouch under low leaves)


def along_plant_fault(why) -> bool:
    """A failed along capture that a pace or a lower eye mends: the camera in a tree's crown or a plant at the lens."""
    w = str(why or "").lower()
    return "crown" in w or ("lens" in w and any(k in w for k in ("tree", "palm", "tropic", "cypress", "plant", "fern", "shrub", "hist")))


STRIP_STATIONS = (300, 150, 60, 20, 0)
STRIP_INSIDE = 15.0      # metres past the threshold: the first view inside
STRIP_AHEAD = 40.0       # metres: each station looks this far on along the way
STRIP_LEGEND = ["Eye-height stills, 1.7 m, along the way in.",
                "Drawn: the land, every placed piece by its real mesh,",
                "trees and plants, and the grass the land's textures",
                "grow, by the game's own grass models at the game's",
                "density (blade positions differ from the game's).",
                "Not drawn: daylight and shadow, weather, fog,",
                "people, animals, sound. Labels name pieces."]
STRIP_LEGEND_NO_GRASS = STRIP_LEGEND[:2] + ["trees and plants. NOT the grass (--no-grass):",
                                            "the ground shows bare where it grows.", *STRIP_LEGEND[5:]]


def on_water(ground, q: list) -> list:
    """A route point as a traveller stands on it: over open water, on a boat's deck at the water's surface (x, y, z);
    on land, as given (x, y), so the stand takes the land's height."""
    try:
        wz, lz = ground.water(q[0], q[1]), ground.height(q[0], q[1])
    except (AttributeError, TypeError):
        return list(q)
    if wz is not None and lz is not None and wz > lz + 32:
        return [q[0], q[1], float(wz) + 40.0]
    return list(q)


def strip_line(sc, place: str, pos: list[str]) -> tuple[list, float]:
    """A way in's line, outside first, and how far along it the threshold stands (units): a way of the place's
    approaches.json by its id (its route, then its streets), else a path row or x,y points ending at the threshold."""
    if len(pos) == 1 and "," not in pos[0]:
        from tools.places import approach
        A = approach.load_file(place) or {}
        w = next((x for x in A.get("ways") or [] if x.get("id") == pos[0]), None)
        if w:
            route = [q[:2] for q in w.get("route") or []]
            if len(route) < 2:
                raise ValueError(f"strip: way {pos[0]} has no route from 300 m out to its threshold")
            thr = float(sum(math.dist(a, b) for a, b in zip(route, route[1:])))
            route = [on_water(sc.ground, q) for q in route]
            paths = {p["id"]: p for p in sc.files.get("paths") or []}
            tail = []
            for pid in w.get("streets") or []:
                pts = [q[:2] for q in (paths.get(pid) or {}).get("points") or []]
                if pts and tail and math.dist(tail[-1], pts[-1]) < math.dist(tail[-1], pts[0]):
                    pts = pts[::-1]
                elif pts and not tail and math.dist(route[-1], pts[-1]) < math.dist(route[-1], pts[0]):
                    pts = pts[::-1]
                tail += pts
            return route + tail, thr
    if all("," in q for q in pos):   # x,y or x,y,z points (z: the walked surface, a navmesh's height, for a bridge or deck)
        line = [[float(v) for v in q.split(",")[:3]] for q in pos]
        if len(line) < 2 or len({len(q) for q in line}) > 1:
            raise ValueError("strip: give two or more points, all x,y or all x,y,z")
    else:
        line = along_line(sc, pos)
    return line, float(sum(math.dist(a[:2], b[:2]) for a, b in zip(line, line[1:])))


def strip_stops(line: list, thr: float, stations: str | None, inside: bool = True) -> tuple[list[tuple], list[str]]:
    """The strip's stands: each station so many metres out from the threshold, the threshold, and the first view
    inside; each looking STRIP_AHEAD on along the line (past its end, straight on)."""
    P = np.asarray([q[:2] for q in line], float)
    Z = np.asarray([q[2] if len(q) > 2 else np.nan for q in line], float)   # a walked surface's height, where given
    seg = np.hypot(*(P[1:] - P[:-1]).T)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    L = float(cum[-1])

    def at(d):
        if d >= L:
            u = (P[-1] - P[-2]) / (seg[-1] or 1.0)
            return (P[-1] + u * (d - L)).tolist()
        d = max(d, 0.0)
        i = min(int(np.searchsorted(cum, d, side="right")) - 1, len(seg) - 1)
        f = (d - cum[i]) / (seg[i] or 1.0)
        xy = (P[i] + (P[i + 1] - P[i]) * f).tolist()
        z = Z[i] + (Z[i + 1] - Z[i]) * f
        return xy + [float(z) + framing.STAND_EYE] if np.isfinite(z) else xy
    ms = [float(v) for v in stations.split(",")] if stations else list(STRIP_STATIONS)
    out, labels = [], []
    for m in ms + ([-STRIP_INSIDE] if inside else []):   # no inside view where the inside is another space (a city's own world)
        d = thr - m * 70.0
        if d < 0:
            continue
        out.append((at(d), at(d + STRIP_AHEAD * 70.0)))
        labels.append("first view inside" if m < 0 else ("threshold" if m == 0 else f"{m:.0f} m out"))
    return out, labels


def along_tries(st, ahead, ground) -> list:
    """Where an along stop may stand: the stop, a pace on toward what it looks at, a pace back, then the stop again
    with a low eye (x, y, z)."""
    d = np.asarray(ahead[:2], float) - np.asarray(st[:2], float)
    u = d / (float(np.linalg.norm(d)) or 1.0)
    on, back = (np.asarray(st[:2]) + u * ALONG_PACE).tolist(), (np.asarray(st[:2]) - u * ALONG_PACE).tolist()
    if len(st) > 2:   # an eye over a walked surface (a navmesh's height): kept on it a pace on and back
        return [list(st[:3]), on + [st[2]], back + [st[2]], [st[0], st[1], st[2] - framing.STAND_EYE + ALONG_LOW_EYE]]
    out = [list(st[:2]), on, back]
    h = ground.height(st[0], st[1]) if ground is not None else None
    if h is not None:
        out.append([st[0], st[1], float(h) + ALONG_LOW_EYE])
    return out


def along_stops(line: list, n: int, ahead: float = ALONG_AHEAD) -> list[tuple]:
    """n stops spread along a line from its start, each with the point `ahead` further on (or the line's end):
    [(stand xy, look-at xy)]."""
    P = np.asarray(line, float)
    seg = np.hypot(*(P[1:] - P[:-1]).T)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    L = float(cum[-1]) or 1.0

    def at(d):
        d = min(max(d, 0.0), L)
        i = min(int(np.searchsorted(cum, d, side="right")) - 1, len(seg) - 1)
        t = (d - cum[i]) / (seg[i] or 1.0)
        return P[i] + (P[i + 1] - P[i]) * t
    span = max(L - min(ahead, L / 2), 0.0)
    return [(at(span * k / max(n - 1, 1) if n > 1 else 0.0).tolist(), at(span * k / max(n - 1, 1) + ahead if n > 1 else ahead).tolist())
            for k in range(n)]


def save_panels(png: str, tiles: list, cols: int) -> tuple[str, list[str]]:
    """The panels of an orbit or a walk, each full-size in a file of its own (`<name>-N.png`), and the index sheet
    at `png`: the same panels downscaled to INDEX_W x INDEX_H, `cols` across."""
    from PIL import Image
    stem = png[:-4]
    files = []
    for i, t in enumerate(tiles, 1):
        files.append(_save(t, f"{stem}-{i}.png"))
    small = [t.convert("RGB").resize((INDEX_W, INDEX_H), Image.LANCZOS) for t in tiles]
    _save(draw.sheet(small, cols), png)
    return png, files


def section_setup(sc, A, B, slab, w, h):
    prof = geom.profile(sc.ground, A, B)
    boxes = {p["id"]: geom.aabb(p) for p in sc.pieces}
    crossed = []
    for p in sc.pieces:
        if not p.get("model") or p.get("kind") in ("light", "marker", "groundcover"):
            continue
        if geom.crosses(p, A, B, slab, boxes[p["id"]]):
            lo, hi = boxes[p["id"]]
            g = [sc.ground.height(x, y) for x, y, _ in geom.bottom_points(p)]
            g = [v for v in g if v is not None]
            crossed.append({"id": p["id"], "edid": p.get("edid"), "kind": p.get("kind"), "z": [round(float(lo[2])), round(float(hi[2]))],
                            "over": round(float(lo[2]) - max(g), 1) if g else None,
                            "label": p.get("kind") in ("building", "static", "door", "furniture") and (hi[0] - lo[0]) * (hi[1] - lo[1]) > 20000})
    zs = [v for _, g, wz in prof for v in (g, wz) if v is not None]
    zs += [z for c in crossed for z in c["z"] if c.get("label") or c["kind"] in ("building", "static")]
    zlo, zhi = min(zs) - 60, max(zs) + 60
    cam = geom.section_camera(A, B, zlo, zhi, w, h, slab)
    # the ground and water drawn across the whole frame, past A and B
    t = (np.asarray(B, float) - np.asarray(A, float)) / max(float(np.linalg.norm(np.subtract(B, A))), 1e-9)
    mid, hw = (np.asarray(A, float) + np.asarray(B, float)) / 2, cam["upp"] * w / 2
    cam["prof_line"] = [(mid - t * hw).tolist(), (mid + t * hw).tolist()]
    prof = geom.profile(sc.ground, *cam["prof_line"])
    crossed.sort(key=lambda c: -(c["over"] or 0))
    return cam, crossed, prof


def _facing(cam):
    v = np.asarray(cam["target"]) - np.asarray(cam["pos"])
    names = ["east", "north-east", "north", "north-west", "west", "south-west", "south", "south-east"]
    return names[int(round(math.degrees(math.atan2(v[1], v[0])) / 45)) % 8]


def _xy(sc, s):
    th = sc.resolve(s)
    return _point(th)[:2]


def _point(th):
    if th.get("point"):
        return th["point"]
    if th["kind"] == "door":
        arr = (th["pieces"][0].get("door") or {}).get("arrival")
        if arr:
            return arr
    lo, hi = th["lo"], th["hi"]
    return [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]


def _len(way):
    return float(np.sum(np.linalg.norm(np.diff(np.asarray(way, float), axis=0), axis=1)))


def _slug(s):
    return "".join(c if c.isalnum() else "-" for c in str(s).split(".")[-1])[:24]


# ---------- pick ----------
def cam_scale(t: dict) -> float:
    """How much larger a tile's own image is than the tile on the sheet (a survey sheet shows 1280-wide tiles at 640)."""
    return t["w"] / t["sw"] if t.get("sw") else 1.0


def pick(d, place, strokes, args) -> dict:
    png, px, py = args[0], float(args[1]), float(args[2])
    cam = json.loads(open(png + ".json").read())
    k = 0
    if cam.get("tiles"):   # a sheet: the tile under the pixel (placed by its offset, else side by side)
        ts = cam["tiles"]
        k = next((i for i, t in enumerate(ts) if "ox" in t and t["ox"] <= px < t["ox"] + t.get("sw", t.get("w", 0))
                  and t["oy"] <= py < t["oy"] + t.get("sh", t.get("h", 0))), None)
        if k is None:
            k = int(px // ts[0]["w"])
            ox, oy = k * ts[0]["w"], 0
        else:
            ox, oy = ts[k]["ox"], ts[k]["oy"]
        cam, px, py = ts[k], (px - ox) * cam_scale(ts[k]), (py - oy) * cam_scale(ts[k])
        if cam.get("file") and os.path.exists(cam["file"] + ".json"):   # a survey tile: its own file and id buffer
            png, k, cam = cam["file"], 0, json.loads(open(cam["file"] + ".json").read())
    sc = d.scene(place, strokes, cam.get("space", "exterior"))
    # what is drawn at the pixel, from the image's own id buffer; then what the ray passes through behind it
    drawn = None
    if os.path.exists(png + ".ids.npz"):
        z = np.load(png + ".ids.npz")
        if f"ids{k}" in z:
            drawn = capture.ref_at(z[f"ids{k}"], json.loads(str(z["tables"]))[k], int(z["id0"]), px, py)
            p = sc.by_id.get(drawn.get("ref")) or next((q for q in sc.world if q["id"] == drawn.get("ref")), None)
            if p is not None:
                drawn |= {"edid": p.get("edid"), "base": p.get("base"), "structure": p.get("cluster"),
                          **({"helper": capture.helper_kind(p)} if capture.helper_kind(p) else {})}
    hits = geom.pick(cam, px, py, sc.everything(), cam.get("clip"))
    out = []
    if drawn and drawn.get("ref"):
        hits = [h for h in hits if h[1]["id"] != drawn["ref"]]
    for t, p in hits[:5]:
        lo, hi = geom.aabb(p)
        g = [sc.ground.height(x, y) for x, y, _ in geom.bottom_points(p)]
        g = [v for v in g if v is not None]
        out.append({"id": p["id"], "base": p["base"], "edid": p.get("edid"), "model": p.get("model"), "kind": p.get("kind"),
                    "structure": p.get("cluster"), "dist": round(t), "lowest_over_ground": round(float(lo[2]) - max(g), 1) if g else None})
    o, dv = geom.ray(cam, px, py)
    ground = None
    for s in np.arange(0, 60000, 16.0):
        q = o + dv * s
        gz = sc.ground.height(q[0], q[1])
        if gz is not None and q[2] <= gz:
            ground = [round(float(q[0]), 1), round(float(q[1]), 1), round(float(gz), 1)]
            break
    if drawn is None:
        return {"drawn": None, "why": "this image has no id buffer (made before ids were kept): the boxes the ray crosses",
                "behind": out, "ground": ground}
    return {"drawn": drawn, "behind": out, "ground": ground}


# ---------- commit: the session into the place files ----------
def commit(place: str, sess: dict, args: list[str], places=None, bundles=None) -> dict:
    """`commit -m "<why>"`: the session's strokes written into the committed place files by the studio's own apply
    (edits.apply_agent_save), as the agent's draft edits: the save kept at <place>/agent-edits/<save_id>.json and
    listed in place.json `agent_saves_applied`; a stroke on a row the owner's finalised saves touched is left out and
    reported. `--answers <note id>` marks every stroke as the answer to that note of the owner's save (his "you should
    fix ..."), `--lead "<decision>"` to a lead's decision kept in the save's notes: such a stroke may change his rows
    (edits.apply_agent_save). The session is then emptied (its snapshots too: they name the old files)."""
    from tools.places.look.daemon import save_session
    args, answers, lead = list(args), None, None
    for flag in ("--answers", "--lead"):
        if flag in args:
            i = args.index(flag)
            if i + 1 >= len(args):
                raise ValueError(f"{flag} needs a value")
            val = args[i + 1]
            del args[i:i + 2]
            answers, lead = (val, lead) if flag == "--answers" else (answers, val)
    why = " ".join(a for a in args if a not in ("-m", "--m")).strip()
    if not why or why.startswith("-"):     # a stray flag (--help) is no reason: refused, never saved as the why
        raise ValueError('commit needs -m "<why>"')
    if not sess["strokes"]:
        return {"committed": 0, "why": "the session has no strokes"}
    got = write_agent_save(place, sess["strokes"], why, places, bundles, answers=answers, lead=lead)
    changed = touched_ids(sess["strokes"])
    sess["strokes"], sess["snapshots"] = [], {}
    save_session(place, sess)
    # a changed surround (a shell or doorway swapped, added, moved or raised whole) has its doors seated again by the
    # code restoredoor uses, in the same step; a door no maker's pair decides fails the commit, named (place-doors)
    from tools.places.draft import doors as doors_mod
    got["doors"] = doors_mod.reseat(place, changed, why, places, bundles)
    return got


def touched_ids(strokes: list[list[dict]]) -> set:
    """Every row id a session's strokes touch: moved, swapped, added or removed, a unit's members too."""
    out = set()
    for stroke in strokes:
        for op in stroke:
            if op.get("op") == "ref.move" and all(   # a fitting swapped to its own base to light it changed nothing built
                    (op.get("before") or {}).get(k) == (op.get("after") or {}).get(k) for k in ("base", "pos", "rot", "scale")):
                continue
            for k in ("id",):
                if op.get(k):
                    out.add(op[k])
            if isinstance(op.get("ref"), dict) and op["ref"].get("id"):
                out.add(op["ref"]["id"])
            for m in op.get("refs") or []:
                if isinstance(m, dict) and m.get("id"):
                    out.add(m["id"])
    return out


def owner_note_text(place: str, note_id: str, pdir) -> str:
    """The words of the owner's note `note_id` (a g-note of a change): his open session's autosave first, then his
    saves in the place's edits folder; "" when none holds it."""
    from tools.places.notes import AUTOSAVES
    for p in [AUTOSAVES / f"{place}.json", *sorted((pdir / "edits").glob("*.json"))]:
        try:
            save = json.loads(p.read_text()) if p.exists() else {}
        except (OSError, ValueError):
            continue
        for n in save.get("notes") or []:
            if isinstance(n, dict) and n.get("id") == note_id and n.get("text"):
                return str(n["text"])
    return ""


def save_text(save: dict) -> str:
    """The save's file: its heads, then one operation to a line, so a great room's furnishing is half a megabyte and a
    change of one thing is one line of a diff."""
    ops = ",\n".join("  " + json.dumps(op, ensure_ascii=False, separators=(",", ":")) for op in save["ops"])
    head = json.dumps({k: v for k, v in save.items() if k != "ops"}, indent=1, ensure_ascii=False)
    return f'{head[:-2]},\n "ops": [\n{ops}\n ]\n}}\n'


def write_agent_save(place: str, strokes: list[list[dict]], why: str, places=None, bundles=None,
                     answers: str | None = None, lead: str | None = None) -> dict:
    """Strokes of ref ops written into the committed place files as one agent's draft-edit save (the path of `look
    commit`, also taken by `units apply`); a stroke on an owner's row is left out and reported."""
    from tools.places import edits
    from tools.places.draft.stages import owner_rows, owner_touches
    from tools.places.look.scene import data_out
    from tools.places.seat import PLACES
    pdir = (places or PLACES) / place
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    sid = "agent-" + time.strftime("%Y%m%dT%H%M%S", time.gmtime())
    ad = pdir / "agent-edits"
    while (ad / f"{sid}.json").exists():
        sid += "b"
    notes = [{"id": "lead-" + sid, "text": lead, "at": at, "by": "lead"}] if lead else []
    if answers and not lead:     # his note's own words, from his open session or a save of his, so the studio shows them
        words = owner_note_text(place, answers, pdir)
        if words:
            notes.append({"id": answers, "text": words, "at": at, "by": "owner"})
    tag = {"answers": answers or notes[0]["id"]} if (answers or lead) else {}
    ops, n = [], 0
    for k, stroke in enumerate(strokes, 1):
        for op in stroke:
            n += 1
            ops.append({kk: v for kk, v in op.items() if not kk.startswith("_")} | {"n": n, "stroke": k, "at": at} | tag)
    save = {"save_id": sid, "place_id": place, "name": why, "at": at, "by": "agent", "final": False, "ops": ops}
    if notes:
        save["notes"] = notes
    files = edits.load_place(pdir)
    out, left = edits.apply_agent_save(files, save, owner_rows(pdir),
                                       edits.bundle_source(bundles or (data_out() / "bundles")), owner_touches(pdir))
    edits.write_place(pdir, out, keep_same=True)
    ad.mkdir(exist_ok=True)
    (ad / f"{sid}.json").write_text(save_text(save))
    got = {"save": str(ad / f"{sid}.json"), "ops": n, "strokes": len({op["stroke"] for op in ops}),
           "left_for_owner": left,
           "answered": [a for a in (out["place"].get("agent_answers") or []) if a["save"] == sid]}
    if places is None and any((op.get("ref") or op.get("before") or {}).get("layout") for op in ops if op["op"] in ("ref.add", "ref.remove")):
        from tools.places.placing import loose
        got["stock"] = "{} stock rows added, {} dropped".format(*loose.level(place))     # goods laid with no stock row are taken away by the build
    if left:
        got["warning"] = (f"REFUSED: {len(left)} stroke(s) touch the owner's rows and answer none of his notes "
                          f"(left out): {[x['why'] + ' ' + ','.join(x['owner_rows']) for x in left]}")
    return got


def release(place: str, args: list[str], places=None) -> dict:
    """`release <row id> [--space <space>] -m "<why>"`: give a row an agent's hand placed back to the draft stages
    (place.json `released`), so the next stage run places it by its own rule; a later hand stroke on it holds it
    again. A row the owner's finalised saves touched is the owner's and is never released here."""
    from tools.places import hands
    from tools.places.draft.stages import owner_rows
    from tools.places.seat import PLACES
    pos, o = _opts(args, {"space": True})
    pos = [a for a in pos if a not in ("-m", "--m")]
    o["m"] = " ".join(pos[1:])
    if not pos:
        raise ValueError('release <row id> [--space <space>] -m "<why>"')
    pdir = (places or PLACES) / place
    rid, space = pos[0], str(o.get("space") or "exterior")
    if rid in owner_rows(pdir):
        raise ValueError(f"{rid} is the owner's (a finalised save): only the owner moves it")
    if (f"spaces/{space}/refs.jsonl", rid) not in hands.placed(pdir):
        return {"released": None, "why": f"{rid} in {space} is not placed by an agent's hand"}
    pj = pdir / "place.json"
    pl = json.loads(pj.read_text())
    pl["released"] = [r for r in pl.get("released") or [] if (r.get("space", "exterior"), r["id"]) != (space, rid)] + [
        {"space": space, "id": rid, "after": len(pl.get("agent_saves_applied") or []),
         "why": o["m"]}]
    pj.write_text(json.dumps(pl, indent=1, ensure_ascii=False) + "\n")
    return {"released": rid, "space": space}


def stand_mesh(sc, space: str = "exterior"):
    """The place's built walking mesh where a stand is chosen from, or None (then the ground and decks are read)."""
    try:
        M, _f = built_mesh(sc.place_id, space)
        return M
    except Exception:  # noqa: BLE001  no build here
        return None


def stand(sc, args, inside: bool = False) -> dict:
    """`stand --for <ref id, unit, thing or x,y[,z]> [--from x,y[,z]]`: where a person stands to see the subject
    (standpoint.find): on the built walking mesh (else ground or a deck), at a stand-off that fits it in the frame,
    on its door's side (else --from's side), with the most of it in view; position, heading, pitch and the share in
    view."""
    from tools.places.look import standpoint
    pos, o = _opts(args, {"for": True, "from": True, "no-plants": False})
    want = o.get("for") or (pos[0] if pos else None)
    if not want:
        raise ValueError("stand --for <ref id, unit, thing or x,y[,z]> [--from x,y[,z]]")
    ps, gr = drawn(sc, bool(o.get("no-plants"))), None if inside else sc.ground
    if "," in str(want):
        v = [float(t) for t in str(want).split(",")]
        if len(v) < 3:
            z, _ = framing.stand_surface(ps, gr, v[0], v[1])
            v.append((z or 0.0) + framing.STAND_EYE / 2)
        sub, name = standpoint.subject([], point=v), want
    else:
        th = hands.thing(sc, want, piece=True)
        door = None
        try:
            u = hands.units_of(sc).unit(want) if sc.space == "exterior" else None
            did = next(iter((u or {}).get("pieces", {}).get("door") or []), None)
            if did and did in sc.by_id:
                m = sc.by_id[did]["m"]
                door = (m[0][3], m[1][3])
        except Exception:  # noqa: BLE001  not a unit: no door side
            door = None
        sub, name = standpoint.subject(th["pieces"], door=door, ground=gr), th["name"]
    start = [float(t) for t in str(o["from"]).split(",")][:3] if o.get("from") else None
    got = standpoint.find(ps, gr, sub, start=start, mesh=None if inside else stand_mesh(sc))
    if got["stand"] is None:
        raise ValueError(f"no stand for {name}: {got['why']} (stand-off {got['stand_off']})")
    return {"for": name, "subject": [round(float(v), 1) for v in sub["centre"]], "from": start, **got,
            "line": f"stand {got['stand'][0]:.0f},{got['stand'][1]:.0f} eye {got['stand'][2]:.0f} heading "
                    f"{got['heading']:.0f} pitch {got['pitch']:.0f} in view {got['in_view']:.0%}"}


# ---------- hands ----------
FIXED_TOUCH = 10.0   # a row whose real triangles come this near a moved piece's touches it
FIXED_LIFT = 12.0    # and whose lowest point stands this far over the ground is held by it, not standing on the land
FIXED_REACH = 1500.0


def fixed_to(sc, rows: list[dict], on_only: bool = False) -> list[dict]:
    """`on_only` (a piece named by its exact id): only what rests ON the movers rides, never a sibling beside them or
    what they rest on: a row rides when at least ON_SHARE of its lowest points (those within ON_BAND units of its
    lowest) have a mover's point within FIXED_TOUCH units under them (real triangles, never boxes); a door rides with
    its building as ever.

    Otherwise: The rows held by these (a light on its fixture, a sign or a banner with its rod and ties, a window, a pot on a
    porch, a ware on a stall's counter, a door in its opening): every other row of the space whose real triangles
    touch theirs and whose lowest point stands clear of the ground (in a room, its floor: the walking mesh or the
    shell's own walked top, whichever is higher under it), and every door whose building is among them; again over
    what that adds. A room's shell is never carried."""
    import numpy as np
    from scipy.spatial import cKDTree
    from tools.places import shape
    from tools.places.draft import doors as D
    from tools.places.look import capture
    room = sc.space != "exterior"
    allrows = list(sc.refs.values()) if room else sc.files["spaces"]["exterior"]["refs"]
    shell = {p["id"] for p in sc.pieces if capture.shell(p)} if room else set()
    floors = [shape.posed(p) for p in sc.pieces if p["id"] in shell] if room else []

    def floor_at(x: float, y: float, z: float) -> float | None:
        """The floor under a point: the ground, or in a room the highest of its walking mesh and its shell's own
        walked tops (a stone floor, a foundation) reaching no higher than the point stands."""
        hs = [sc.ground.height(x, y) if sc.ground is not None else None] + [S.at(x, y, "walk") for S in floors]
        hs = [h for h in hs if h is not None and h <= z + FIXED_LIFT]
        return max(hs) if hs else None
    bases = D.with_catalogue(allrows, sc.bases)
    have = {r["id"] for r in rows}
    got: list[dict] = []
    todo = list(rows)
    while todo:
        cloud = [c[0] for c in (D._pose_pts(r, bases.get(r.get("base")) or {}) for r in todo) if c is not None and len(c[0])]
        if not cloud:
            break
        T = cKDTree(np.concatenate(cloud))
        base_z = float(min(c[:, 2].min() for c in cloud))   # the movers' own lowest point
        centre = np.mean([r["pos"][:2] for r in todo], axis=0)
        new = []
        for r in allrows:
            if r["id"] in have or r["id"] in shell or not r.get("pos") or r.get("removed") \
                    or float(np.hypot(*np.subtract(r["pos"][:2], centre))) > FIXED_REACH:
                continue
            if r.get("kind") == "door":
                b = D.door_building(r, allrows, bases)
                if b is not None and b["id"] in have:
                    new.append(r)
                continue
            c = D._pose_pts(r, bases.get(r.get("base")) or {})
            Q = c[0] if c is not None and len(c[0]) else np.asarray([r["pos"]], float)
            if float(T.query(Q, k=1)[0].min()) > FIXED_TOUCH:
                continue
            if on_only:
                if _rests_on_movers(T, Q):
                    new.append(r)
                continue
            low = Q[int(np.argmin(Q[:, 2]))]
            gz = floor_at(float(low[0]), float(low[1]), float(low[2]))
            # with no floor under it at all, a row rides only when it stands on or over the movers: a blade moved on
            # a counter never takes the counter
            if (gz is None and low[2] >= base_z - FIXED_TOUCH) or (gz is not None and low[2] > gz + FIXED_LIFT):
                new.append(r)
        for r in new:
            have.add(r["id"])
        got += new
        todo = [r for r in new if r.get("kind") != "door"]
    return got


ON_BAND = 2.0     # units: a row's bottom is its points this near its lowest
ON_SHARE = 0.5    # a row rests on the movers when this share of its bottom has a mover's point just under it


def _rests_on_movers(T, Q) -> bool:
    """Q's bottom points (within ON_BAND units of its lowest) each with a point of the movers' cloud (KD-tree T)
    within FIXED_TOUCH units and at most ON_BAND over it: the share of them is at least ON_SHARE. A plate beside a
    plate touches it only at a rim; a cup on a plate has its whole foot over the plate."""
    import numpy as np
    B = Q[Q[:, 2] <= Q[:, 2].min() + ON_BAND]
    hits = T.query_ball_point(B, FIXED_TOUCH)
    P = T.data
    ok = [any(P[j, 2] <= b[2] + ON_BAND for j in h) for b, h in zip(B, hits)]
    if bool(len(ok)) and float(np.mean(ok)) >= ON_SHARE:
        return True
    # or the middle of its bottom stands on the movers: a jar wider than the pole top it sits on overhangs it all
    # round, so most of its foot has nothing under it, yet the pole holds it up (2026-12-18, Helstrom)
    c = B.mean(axis=0)
    under = P[(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) <= FIXED_TOUCH) & (P[:, 2] <= c[2] + ON_BAND)
              & (P[:, 2] >= c[2] - FIXED_TOUCH)]
    return bool(len(under))


def hung_elsewhere(sc, r: dict, movers: list[dict]) -> bool:
    """A row of a base made for a wall or to hang (settle.on_wall, classify.hanging: by its record) belongs to the
    wall or hook it hangs from, never to a piece it merely touches below it (a net on the wall over a bed)."""
    if sc.space == "exterior":
        return False
    from tools.places import settle
    p = sc.piece(r)
    from tools.places import classify
    return bool(p and p.get("model")) and (settle.on_wall(p) or classify.hanging(p))


def carried_or_all(sc, th, rows: list[dict], wide: bool) -> tuple[list[dict], dict]:
    """What rides with a move or sink of th beyond its own rows, and the report of it. A piece named by its exact id
    (not a building) carries only what rests on it; `wide` (--with-touching) takes everything touching and held clear
    of the ground as a building or a structure does. Report: carried {n, ids}, left {n, ids} (touching, not moved)."""
    allrows = fixed_to(sc, rows)
    if th.get("kind") != "piece" or wide or any(r.get("kind") == "building" for r in rows):
        return allrows, {"carried": {"n": len(allrows), "ids": [r["id"] for r in allrows][:30]}}
    on = fixed_to(sc, rows, on_only=True)
    on = [r for r in on if not hung_elsewhere(sc, r, rows)]
    keep = {r["id"] for r in on}
    left = [r["id"] for r in allrows if r["id"] not in keep]
    rep = {"carried": {"n": len(on), "ids": [r["id"] for r in on][:30]}}
    if left:
        rep["left"] = {"n": len(left), "ids": left[:30],
                       "why": "touching but not resting on the named piece; --with-touching moves them too"}
    return on, rep


def carried_lights(sc, rows: list[dict]) -> list[dict]:
    """The lights seated on any of rows (a brazier's, a lantern's), not themselves among rows."""
    ids = {r["id"] for r in rows}
    every = sc.files["spaces"]["exterior"]["refs"] if sc.space == "exterior" else list(sc.refs.values())
    return [r for r in every if r.get("kind") == "light" and r["id"] not in ids
            and (r.get("seat") or {}).get("on") in ids]


def _rows(sc, th):
    rows = {r["id"]: r for r in sc.files["spaces"]["exterior"]["refs"]} if sc.space == "exterior" else sc.refs
    return [rows[p["id"]] for p in th["pieces"] if p["id"] in rows]


def scale_allowed(sc, r: dict, s: float) -> None:
    """Refuse a scale the furnishing rule forbids (a thing a player picks up, a standard container, furniture under
    0.9, a basket outside 0.9 to 1.1, a sack under 0.75): `interiors.scaled` on the piece as it would stand."""
    from tools.places import interiors
    p = next((q for q in sc.pieces if q["id"] == r["id"]), None)
    if p is None:
        return
    m = xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], s)
    types = {k: (b or {}).get("type") or "" for k, b in sc.bases.items()}
    bad = interiors.scaled([dict(p, m=m)], types)
    if bad:
        raise ValueError(f"{r['id']} ({p.get('edid')}) at scale {s}: {bad[0]['rule']}")


def _filed(r):
    """The row as the place files hold it: its filed position, no scene-only keys."""
    out = {k: copy.deepcopy(v) for k, v in r.items() if k != "_filed_pos"}
    if r.get("_filed_pos"):
        out["pos"] = list(r["_filed_pos"])
    return out


def _pose(r):
    """A row's pose as the place files hold it (an op's `before` must match them): its filed position, not the
    position the scene seated it at."""
    return copy.deepcopy({"pos": r.get("_filed_pos") or r["pos"], "rot": r.get("rot") or [0, 0, 0],
                          "scale": r.get("scale", 1), "seat": r.get("seat")})


def _move_op(r, after):
    before = _pose(r)
    keys = [k for k in ("pos", "rot", "scale", "seat") if k in r or k in ("pos", "rot")]
    return {"op": "ref.move", "space": "exterior", "id": r["id"], "call": "fault",
            "before": {k: before[k] for k in keys}, "after": {k: after[k] for k in keys}}


def _shift(r, dx, dy, dz, rot=None, moved=frozenset()):
    """r moved by dx dy dz (and turned); its seat's dz moves with it, unless it sits `on` a piece moved with it."""
    a = _pose(r)
    a["pos"] = [round(a["pos"][0] + dx, 3), round(a["pos"][1] + dy, 3), round(a["pos"][2] + dz, 3)]
    if a.get("seat") and a["seat"].get("mode", "free") != "free" and a["seat"].get("on") not in moved:
        a["seat"] = dict(a["seat"], dz=round(float(a["seat"].get("dz", 0)) + dz, 3))
    if rot is not None:
        a["rot"] = [round(v % (2 * math.pi), 5) for v in xform.turn_rot(a["rot"], rot)] if a["rot"][0] or a["rot"][1] \
            else [a["rot"][0], a["rot"][1], round((a["rot"][2] + rot) % (2 * math.pi), 5)]
    return a


SEATED_VERBS = ("place", "move", "turn", "tilt", "roll", "scale", "duplicate", "swap")
OUTDOOR_LOOSE = ("furniture", "container", "clutter")


def hand(sc, verb, args, sess) -> list[dict]:
    """One stroke's ops, in the space the scene is of. A thing the stroke adds, moves, turns or swaps is seated and
    cleared at once, as the city kit seats and clears each thing it places (`seat_and_clear`)."""
    ops = _hand(sc, verb, args, sess)
    if verb in SEATED_VERBS:
        ops = found(sc, ops, args)
    if verb in SEATED_VERBS and sc.space != "exterior":
        ruled(sc, ops)
    for op in ops:
        if verb != "op" or not op.get("space"):   # a raw op keeps the space it names (a room's row from his session)
            op["space"] = sc.space
    return ops


def found(sc, ops: list[dict], args) -> list[dict]:
    """In a room the pose written is the one the finder gives (tools/places/finder.py), never the pose typed: the hand's
    point is where the search starts (`--wall`: along the room's walls; `--spot x,y,z,yaw`: the kit's reserve, as
    `kit_intake spots` gives it; `--within <id>`: on that surface). A thing that hangs, a light and a wall thing are
    left to settle's own rules (seat_and_clear). Outdoors the same: the nearest spot to the hand's point that cuts no
    hard neighbour (finder.find_out). No free pose: refused, with what was tried. `--force` writes nothing."""
    from tools.places import finder, settle
    _, o = _opts(list(args), {"wall": False, "spot": True, "within": True, "beside": True, "force": False, "why": True, "rot": True,
                              "scale": True, "above": True, "on": True, "kind": True, "shown": True, "radius": True,
                              "piece": False, "same": False, "with-touching": False})
    spot = [float(v) for v in str(o["spot"]).split(",")] if o.get("spot") else None
    rest_ops, moved = [], {}
    for op in ops:
        if op.get("op") == "ref.add" and (op.get("ref") or {}).get("pos"):
            row, key = op["ref"], "ref"
        elif op.get("op") == "ref.move" and op.get("id") in sc.refs:
            row, key = {**sc.refs[op["id"]], **op["after"]}, "after"
        else:
            rest_ops.append(op)
            continue
        b4 = op.get("before") or {}
        relit_only = key == "after" and b4.get("base") == op["after"].get("base") and b4.get("pos") is not None \
            and list(b4["pos"])[:2] == list(op["after"].get("pos") or [])[:2]   # a fitting swapped to its own base to light it keeps its maker's pose
        if relit_only:
            rest_ops.append(op)
            continue
        p = finder._posed(sc, row)
        if p is None or p.get("kind") in ("light", "marker", "other", "actor", "sound") \
                or settle.fixed_why(p) or settle.on_wall(p):
            rest_ops.append(op)
            continue
        within, near = o.get("within"), row["pos"][:2]
        if o.get("beside"):   # a thing in a group: on the surface its neighbour rests on, nearest it first
            within, near = finder.beside(sc, str(o["beside"]))
        if sc.space == "exterior":
            got = finder.find_out(sc, row, near=near, within=within)
        else:
            got = finder.find(sc, row, near=near, wall=bool(o.get("wall")), spot=spot, within=within)
        if got["pose"] is None:
            raise ValueError(f"not written: no free pose for {row['id']} ({row.get('base')}) in room {sc.space}: "
                             f"{got['tried']} spots tried, failing on {got['why']} (another base, another room, or "
                             f"clear the room first)")
        tgt = op[key]
        tgt["pos"], tgt["rot"] = got["pose"]["pos"], got["pose"]["rot"]
        if key == "after":   # a move names the same fields before and after: the row's own pose filled in before
            was = sc.refs[op["id"]]
            for f in ("pos", "rot"):
                op.setdefault("before", {}).setdefault(f, copy.deepcopy(was.get(f) or [0, 0, 0]))
        asked = float((row.get("rot") or [0, 0, 0])[2])
        turned = round(math.degrees(float(got["pose"]["rot"][2]) - asked)) % 360
        if got.get("free"):   # found free and level on the real floor and judged: settle has nothing to add
            op["_free"] = True
        op["_seated"] = (f"put by the finder ({got['from']}, {got['tried']} spots judged)"
                         + (f"; TURNED {turned} degrees from the turn asked: none free at it" if turned else ""))
        rest_ops.append(op)
        moved[row["id"]] = [a - b for a, b in zip(got["pose"]["pos"], row["pos"])]
    for op in rest_ops:   # a light added with its fixture goes where the finder put the fixture
        r = op.get("ref") if op.get("op") == "ref.add" else None
        d = moved.get(((r or {}).get("seat") or {}).get("on"))
        if r and d and r.get("pos") and r["id"] not in moved:
            r["pos"] = [round(a + b, 2) for a, b in zip(r["pos"], d)]
    return seat_and_clear(sc, rest_ops)


def seat_and_clear(sc, ops: list[dict]) -> list[dict]:
    """The stroke's added and moved things judged and seated from the meshes' real triangles before anything is
    written. In a room each loose thing is settled (tools/places/settle.py: onto the surface truly under it, the least
    way out of what it cuts, its heading kept) and the settled pose written into its op; one settle cannot seat is
    refused with why. Outdoors a seat rule sets its height on the ground (place-site), so only its clearance is
    judged: a piece of furniture, a container or clutter cutting a hard neighbour deeper than contact is refused.
    `--force` writes the stroke as typed (a thing that hangs or is let in by design that the tests cannot tell)."""
    from tools.places import settle
    new = {}
    for op in ops:
        if op.pop("_free", False):
            continue
        if op.get("op") == "ref.add" and op.get("ref", {}).get("pos"):
            new[op["ref"]["id"]] = (op, op["ref"])
        elif op.get("op") == "ref.move" and op.get("id") in sc.refs:
            new[op["id"]] = (op, {**sc.refs[op["id"]], **op["after"]})
    if not new:
        return ops
    have = {p["id"]: p for p in sc.pieces}

    def posed_piece(r):   # the scene's own piece of a moved row at its new pose; a new row's from its base
        p = have.get(r["id"])
        if p is None or not p.get("model"):
            return sc.piece(r)
        return dict(p, m=xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1)))
    pieces = [p for p in sc.pieces if p["id"] not in new] + [q for q in (posed_piece(r) for _, r in new.values()) if q]
    bad = []
    if sc.space != "exterior":
        for g in settle.settle(pieces, list(new), {}):
            op, r = new[g["id"]]
            if g["left"]:
                if not g["did"].startswith("left alone"):
                    bad.append(f"{g['id']}: {g['did']}")
                continue
            d = [g["dx"], g["dy"], g["dz"]]
            pose = op["ref"] if op["op"] == "ref.add" else op["after"]
            pose["pos"] = [round(pose["pos"][i] + d[i], 2) for i in range(3)]
            op["_seated"] = g["did"]
    else:
        by_id = {p["id"]: p for p in pieces}
        hard = [p for p in pieces if p.get("model") and p.get("kind") not in ("light", "marker", "other", "actor")]
        for i, (op, r) in new.items():
            p = by_id.get(i)
            if p is None or (r.get("kind") or p.get("kind")) not in OUTDOOR_LOOSE or settle.fixed_why(p):
                continue
            depth, into = settle.cut(p, [q for q in hard if q["id"] != i and not check_rests(r, sc.refs.get(q["id"]) or q)])
            if depth > settle.CLEAR:
                q = by_id[into]
                far = float(np.hypot(*(np.asarray(p["m"])[:2, 3] - np.asarray(q["m"])[:2, 3])))
                bad.append(f"{i}: cuts {say(depth)} into {into} ({q.get('kind')}, "
                           f"{(q.get('model') or q.get('base'))}, its origin {say(far)} away in plan)")
    if bad:
        raise ValueError("not written: " + "; ".join(bad) + " (move it by hand, choose another spot or base, or "
                         "--force where it is let in or hung by design)")
    return ops


def ruled(sc, ops: list[dict]) -> None:
    """The rooms rule's verdict on a stroke in a room (rooms_rest.judge over the room as the stroke leaves it): a
    stroke that adds a finding is never written, `--force` or not, so what the stroke accepts the rule accepts."""
    from tools.places import rooms_rest
    new = rooms_rest.added(sc, ops)
    if new:
        raise ValueError("not written: the rooms rule rejects it: " + "; ".join(f["text"].split(": settle it")[0]
                         .split(": place it again")[0] for f in new) + " (choose another spot or base; a thing meant to "
                         "stand on furniture is placed with --within <its id>)")


def check_rests(a: dict, b: dict) -> bool:
    from tools.places.check import rests
    return rests(a, b)


def _hand(sc, verb, args, sess) -> list[dict]:
    pos, o = _opts(args, {"until-feet-buried": False, "why": True, "piece": False, "rot": True, "above": True,
                          "kind": True, "depth": True, "force": False, "scale": True, "within": True, "same": False, "level": True,
                          "grade": False, "width": True, "shoulder": True, "ends": True, "on": True, "radius": True,
                          "height": True, "roof": False, "sink": True, "roll": True, "face": True, "along": True,
                          "frame": True, "with-touching": False, "shown": True, "palette": True, "every": True,
                          "side": True, "from": True, "to": True, "seed": True})
    if verb == "edge":
        return _edge(sc, pos, o, sess)
    if verb == "flush":
        return _flush(sc, pos, o, sess)
    if verb == "steps":
        return _steps(sc, pos, o, sess)
    if verb == "place":
        return _place(sc, pos, o, sess)
    if verb == "batch":
        return _batch(sc, pos, sess)
    if verb == "seatdoor":
        return seatdoor_ops(sc, pos, o)
    if verb == "restoredoor":
        return restoredoor_ops(sc, pos, o)
    if verb == "fitleaf":
        return fitleaf_ops(sc, pos, o)
    if verb == "op":
        return _raw_ops(pos)
    if verb == "land":
        ops = land_grade_ops(sc.files, sc.ground, pos, o) if o.get("grade") else land_ops(sc.files, sc.ground, pos, o)
        return ops + land_riders(sc.files, sc.ground, ops)
    if verb == "paint":
        from tools.places.look import paintverb
        from tools.places.look.scene import data_out
        return paintverb.run(sc, args, data_out())
    th = hands.thing(sc, pos[0], bool(o.get("piece"))) if verb in ("move", "turn", "tilt", "roll", "sink", "scale") else sc.resolve(pos[0])
    rows = _rows(sc, th)
    if not rows:
        raise ValueError(f"{pos[0]} has no pieces to act on")
    report = {}
    if verb in ("move", "sink") and not o.get("piece"):   # what rides: carried_or_all says which and reports it
        extra, report = carried_or_all(sc, th, rows, bool(o.get("with-touching")))
        rows += extra
    if verb in ("move", "sink", "turn"):   # a light seated on what moves goes with it, --piece or not, as delete takes it
        rows += carried_lights(sc, rows)
    ids = {r["id"] for r in rows}   # a piece seated on one of these moves with it: its own dz stays
    if verb == "move":
        dx, dy, dz = (float(v) for v in pos[1:4])
        ops = [_move_op(r, _shift(r, dx, dy, dz, moved=ids)) for r in rows]
        if ops:
            ops[0].update({"_" + k: v for k, v in report.items()})
        return ops
    if verb == "turn":
        deg = float(pos[1])
        a = math.radians(deg)
        cx, cy = (th["lo"][0] + th["hi"][0]) / 2, (th["lo"][1] + th["hi"][1]) / 2
        if len(rows) == 1:
            cx, cy = rows[0]["pos"][0], rows[0]["pos"][1]
        ops = []
        for r in rows:
            ox, oy = r["pos"][0] - cx, r["pos"][1] - cy
            nx, ny = cx + ox * math.cos(a) + oy * math.sin(a), cy - ox * math.sin(a) + oy * math.cos(a)   # clockwise, as the game's yaw
            ops.append(_move_op(r, _shift(r, nx - r["pos"][0], ny - r["pos"][1], 0.0, rot=a, moved=ids)))
        return ops
    if verb == "scale":   # one piece to a new scale, within the furnishing rule (tools/places/interiors.scaled)
        if len(rows) != 1:
            raise ValueError(f"{pos[0]} has {len(rows)} pieces: scale one piece at a time (--piece)")
        r = rows[0]
        a = _pose(r)
        a["scale"] = round(float(pos[1]), 4)
        scale_allowed(sc, r, a["scale"])
        return [_move_op(dict(r, scale=r.get("scale", 1.0)), a)]
    if verb in ("tilt", "roll"):   # about the piece's own X (tilt: its front end down) or own Y (roll: clockwise from behind)
        if len(rows) != 1:
            raise ValueError(f"{pos[0]} has {len(rows)} pieces: {verb} one piece at a time (--piece)")
        r = rows[0]
        a = _pose(r)
        rot = xform.tilt_rot(a["rot"], 0 if verb == "tilt" else 1, math.radians(float(pos[1])))
        a["rot"] = [round(v % (2 * math.pi), 5) for v in rot]
        return [_move_op(r, a)]
    if verb == "sink":
        if len(pos) > 1 and not o.get("until-feet-buried"):
            dz = -abs(float(pos[1]))
        else:   # until every foot is in the ground by --depth (8): its mesh's feet, never a deck's underside
            depth = float(o.get("depth") or 8.0)
            dz = geom.bury_dz(th["pieces"], sc.ground, depth)
            if dz is None:
                raise ValueError(f"sink --until-feet-buried: no foot of {pos[0]} stands over known ground; give a depth "
                                 f"(sink {pos[0]} <units>)")
            if -dz > geom.SINK_LIMIT and not o.get("force"):
                raise ValueError(f"sink --until-feet-buried would move {pos[0]} {dz:.0f}, over {geom.SINK_LIMIT:.0f}: "
                                 f"look at its feet (probe) and give a depth, or add --force")
        ops = [_move_op(r, _shift(r, 0, 0, dz, moved=ids)) for r in rows]
        if ops:
            ops[0]["_dz"] = round(dz, 1)
            ops[0].update({"_" + k: v for k, v in report.items()})
        return ops
    if verb == "swap":
        return _swap(sc, rows, pos, o, sess)
    if verb == "delete":   # every thing named goes (a light source with the light it carries, as the studio removes it)
        for name in pos[1:]:   # each further name resolves or the whole delete is refused: none goes silently unremoved
            more = _rows(sc, sc.resolve(name))
            if not more:
                raise ValueError(f"delete: {name} has no pieces to act on; nothing deleted")
            rows = rows + [r for r in more if r["id"] not in {q["id"] for q in rows}]
        return [{"op": "ref.remove", "space": "exterior", "id": r["id"], "call": "fault", "before": _filed(r)}
                for r in rows + [x for x in carried_lights(sc, rows) if x["id"] not in {q["id"] for q in rows}]]
    if verb == "duplicate":   # each copy its own seat where it stands and its own reason
        why = str(o.get("why") or "").strip()
        if not why:
            raise ValueError('duplicate needs --why "<why this copy is here>": a copy never carries the original\'s reason')
        dx, dy = (float(pos[1]), float(pos[2])) if len(pos) > 2 else (256.0, 0.0)
        n = next_n(sc, sess, "")
        new = hands.duplicate_rows(sc, rows, dx, dy, why, lambda i: f"{look_stem(sc, n)}{i:04d}")
        ops = [{"op": "ref.add", "space": "exterior", "call": "fault", "ref": nr} for nr in new]
        if ops:
            ops[0]["_seats"] = [nr["seat"] for nr in new][:8]
        return ops
    raise ValueError(verb)


def riders_kept(sc, carrier: str, dz: float) -> list[dict]:
    """What is seated `on` a piece whose height changes by dz while it stays where it is (a lantern's light, when the
    lantern is swapped and raised to keep its underside): one ref.move per rider setting its seat's dz so the seat
    still gives the height it has."""
    if not dz:
        return []
    space_rows = sc.files["spaces"]["exterior"]["refs"] if sc.space == "exterior" else sc.refs.values()
    out = []
    for q in space_rows:
        s = q.get("seat") or {}
        if q.get("removed") or s.get("mode") != "on" or s.get("on") != carrier:
            continue
        ns = dict(s, dz=round(float(s.get("dz", 0.0)) - dz, 3))
        out.append({"op": "ref.move", "space": sc.space, "id": q["id"], "call": "fault",
                    "before": {"pos": copy.deepcopy(q["pos"]), "seat": copy.deepcopy(s)},
                    "after": {"pos": copy.deepcopy(q["pos"]), "seat": ns}})
    return out


def _swap(sc, rows, pos, o, sess) -> list[dict]:
    """`swap <piece> <base> [--same] --why "<why>"`: the piece's model changed for another held base's, by hand (the
    like-for-like swap pass, place-adapt): one ref.move per piece that changes its base, so the row keeps its id (a
    bed a person sleeps in, a quest spot or the owner's open session naming it stay right), its pose, scale, seat,
    ownership, flags and door, at a height that puts the new mesh's underside where the old one's was
    (hands.reseat_dz: geometry, never the boxes). `--same` swaps every piece of that base in the space. The answer
    gives each swap's footprint before and after and what the new mesh cuts into."""
    why = str(o.get("why") or "").strip()
    if len(pos) < 2 or not why:
        raise ValueError('swap <piece> <base> [--same] --why "<why the new piece fits this place>"')
    new_base = pos[1]
    if o.get("same"):
        b0 = {r["base"] for r in rows}
        rows = [r for r in (sc.files["spaces"]["exterior"]["refs"] if sc.space == "exterior" else sc.refs.values())
                if r.get("base") in b0 and not r.get("removed")]
    elif len(rows) != 1:
        raise ValueError(f"{pos[0]} has {len(rows)} pieces: swap one piece (its id), or every piece of its base with --same")
    if sc.piece({"id": "_", "base": new_base, "pos": [0, 0, 0]}).get("missing"):
        raise ValueError(f"{new_base} is not in the catalogue (`python -m tools.places swap <place> candidates <piece>`)")
    ops, report = [], []
    for r in rows:
        nr = dict(copy.deepcopy(r), base=new_base, why=why, swapped_from=r.get("swapped_from") or r["base"])
        dz, fp = hands.reseat_dz(sc, r, nr)
        filed = r.get("_filed_pos") or r["pos"]     # the op names the position the place files hold
        r = dict(r, pos=filed)
        nr["pos"] = [filed[0], filed[1], round(filed[2] + dz, 3)]
        if (nr.get("seat") or {}).get("mode", "free") != "free":
            nr["seat"] = dict(nr["seat"], dz=round(float(nr["seat"].get("dz", 0.0)) + dz, 3))
        keys = ("base", "pos", "seat", "why", "swapped_from")
        ops.append({"op": "ref.move", "space": sc.space, "id": r["id"], "call": "fault",
                    "before": {k: copy.deepcopy(r.get(k)) for k in keys}, "after": {k: copy.deepcopy(nr.get(k)) for k in keys}})
        ops += riders_kept(sc, r["id"], dz)
        from tools.places.light_pairs import light_row   # a lantern swapped in carries its light as the game places it
        lit = light_row(nr, f"{sc.place_id}.{re.sub(r'[^A-Za-z0-9]', '', nr['id'].split('.')[-1])}SWAPL", sc.space == "exterior")
        kept = [p for p in sc.pieces if p.get("kind") == "light" and math.dist(
            (p["m"][0][3], p["m"][1][3], p["m"][2][3]), r["pos"]) <= 64]   # the old fixture's own light
        if lit and not kept:
            ops.append({"op": "ref.add", "space": sc.space, "call": "fault", "ref": lit})
        elif lit:
            own = {q["id"]: q for q in (sc.files["spaces"]["exterior"]["refs"] if sc.space == "exterior" else sc.refs.values())}
            ops += relit(sc, [own[p["id"]] for p in kept if p.get("id") in own], lit)
        from tools.places import swap as swap_tool
        mo = swap_tool.markers((sc.piece(r) or {}).get("model")) if r.get("kind") == "furniture" else None
        mn = swap_tool.markers((sc.piece(nr) or {}).get("model")) if r.get("kind") == "furniture" else None
        report.append({"id": r["id"], "from": r["base"], "to": new_base, "dz": round(dz, 1), **fp,
                       **({"markers_before": mo, "markers_after": mn, "keeps_use": swap_tool.keeps_markers(mo, mn)}
                          if r.get("kind") == "furniture" else {}),
                       "bleeds_into": hands.cuts_into(sc, r, nr)})
    if ops:
        ops[0]["_swaps"] = report[:12]
    return ops


def relit(sc, kept: list[dict], lit: dict) -> list[dict]:
    """The old fixture's light, kept by its id, made the light the new fixture carries: its base, offset and seat as
    the game places that fixture's light (a street lamp's light left under a paper lantern lights the ground below it
    as a hot streak by day). The first kept light takes it; one already the new pair's light is left alone."""
    keys = ("base", "pos", "seat", "why")
    for q in kept[:1]:
        if q.get("base") == lit["base"] and q.get("pos") == lit["pos"]:
            return []
        after = dict(base=lit["base"], pos=list(lit["pos"]), seat=copy.deepcopy(lit.get("seat")),
                     why=lit["why"])
        return [{"op": "ref.move", "space": sc.space, "id": q["id"], "call": "fault",
                 "before": {k: copy.deepcopy(q.get(k)) for k in keys}, "after": after}]
    return []


_TAG: list = []


def lane_tag() -> str:
    """Two letters of the branch the look runs on (ARGONIA_LANE overrides), so two lanes' new pieces never share an id:
    each numbers its own from 1, and two had both minted helstrom.LOOK123PLACE, one form id for two records
    (2026-12-08). The main tree and the studio (no lane) mint without one."""
    if not _TAG:
        import hashlib
        import subprocess
        br = os.environ.get("ARGONIA_LANE") or subprocess.run(
            ["git", "-C", str(Path(__file__).resolve().parents[3]), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True).stdout.strip()
        if br in ("", "HEAD", "main"):
            _TAG.append("")
        else:
            h = int(hashlib.sha1(br.encode()).hexdigest(), 16)
            _TAG.append("".join("ABCDEFGHJKMNPQRSTVWXYZ"[(h >> (5 * i)) % 22] for i in range(2)))
    return _TAG[0]


def look_stem(sc, n: int) -> str:
    """A hand-made piece's id stem: the place, LOOK, the session's number and the lane's tag."""
    return f"{sc.place_id}.LOOK{n:03d}{lane_tag()}"


def next_n(sc, sess, suffix: str) -> int:
    """The session's next hand number whose LOOK id is free in the place. The counter restarts with each session
    while the rows an earlier session committed keep their ids, so a number already taken is skipped, in any space
    of the place (a scene inside a room holds only that room's refs; a form id is the place's, whatever its space)."""
    taken = set(getattr(sc, "refs", None) or {})
    for sp in ((getattr(sc, "files", None) or {}).get("spaces") or {}).values():
        taken |= {r.get("id") for r in sp.get("refs") or []}
    # a scene inside a room may hold only that room's files: every space's refs as the place files have them
    pdir = Path(__file__).resolve().parents[3] / "newworld" / "places" / str(getattr(sc, "place_id", ""))
    for f in pdir.glob("spaces/*/refs.jsonl"):
        taken |= set(re.findall(r'"id":\s*"([^"]+)"', f.read_text(encoding="utf-8")))
    # an id a removed row had stays the owner's and the edit logs' to name: his saved moves and removals replay
    # by id, so a new row given it would be moved or dropped with the old one
    for f in [*pdir.glob("edits/*.json"), *pdir.glob("agent-edits/*.json")]:
        taken |= set(re.findall(r'"id":\s*"([^"]+)"', f.read_text(encoding="utf-8")))
    while True:
        sess["n"] = sess.get("n", 0) + 1
        stem = look_stem(sc, sess["n"])
        if not any(t == stem + suffix or (not suffix and t.startswith(stem)) for t in taken):
            return sess["n"]


SURFACE_KINDS = {"marker", "furniture", "idle", "sound"}   # `place --above` seats these on a deck over the ground


def _door_rows(sc) -> list[dict]:
    return [r for r in (sc.refs.values() if isinstance(sc.refs, dict) else sc.refs) if not r.get("removed")]


def doors_read(sc, args: list[str]) -> dict:
    """`doors [door id ...]`: each door of the space (all when none is named), read whole as the door check reads it
    (draft/doors.py, the skill place-doors): its fit to a person and its building (sill, head, eave, headroom), its
    leaf against its opening (crossing, gap, thin air, proud, ground, standing room), the scales against the sources',
    the source's own reading of the same leaf, the findings with pass or fail, the move that seats it, and the leaf
    its sources set in its frame."""
    from tools.places.draft import doors as doors_mod, scales
    rows = _door_rows(sc)
    ds = doors_mod.doors_of(rows)
    if args:
        ds = [r for r in ds if r["id"] in args or any(r["id"].endswith(a) for a in args)]
    if not ds:
        raise ValueError("doors [door id ...]: no door by that id")
    out = []
    by_id = {r["id"]: r for r in rows}
    ground = sc.ground if getattr(sc, "space", "exterior") == "exterior" else None
    for d in ds:
        got = doors_mod.read(d, rows, sc.bases, ground)
        if got is None:
            out.append({"door": d["id"], "unread": True})
            continue
        m = dict(got["m"])
        pose = m.pop("_pose")
        sc_f = scales.faults([by_id[i] for i in (d["id"], pose["frame"], pose["building"]) if i in by_id])
        fr = by_id.get(pose["frame"]) if pose["frame"] else None
        out.append(m | {"outline": got["ol"], "scales": sc_f, "findings": got["findings"], "as_source": got["as_source"],
                        "pass": not got["findings"] and not sc_f, "seat_move": doors_mod.seat_shift(dict(m, _pose=pose)),
                        "source_leaf": doors_mod.source_leaf(fr) if fr else None})
    return {"doors": out, "limits": doors_mod.limits()}


def seatdoor_ops(sc, pos: list[str], o: dict) -> list[dict]:
    """`seatdoor <door id> --why "<why>"`: the door and its frame moved together so the door's foot is on the floor
    it is entered from, its plane on its building's wall face and its middle on the opening's middle, read from the
    meshes (draft/doors.py). It never scales: a door too big for its house is a house off its source's scale
    (`doors` names it) or the leaf its frame takes (`restoredoor`)."""
    from tools.places.draft import doors as doorfit
    why = str(o.get("why") or "").strip()
    if not pos or not why:
        raise ValueError('seatdoor <door id> --why "<why>"')
    rows = _door_rows(sc)
    d = next((r for r in doorfit.load_doors(rows) if r["id"] == pos[0] or r["id"].endswith(pos[0])), None)
    if d is None:
        raise ValueError(f"{pos[0]} is no outside load door")
    m = doorfit.measure(d, rows, sc.bases, sc.ground)
    mv = doorfit.seat_shift(m) if m else None
    if mv is None:
        raise ValueError(f"{d['id']}: no building found beside the door to seat it in")
    ids = [d["id"]] + ([m["_pose"]["frame"]] if m["_pose"]["frame"] else [])
    by_id = {r["id"]: r for r in rows}
    return [_move_op(by_id[i], _shift(by_id[i], *mv, moved=set(ids))) for i in ids]


def restoredoor_ops(sc, pos: list[str], o: dict) -> list[dict]:
    """`restoredoor <door id> [--frame <frame id>] --why "<why>"`: the door's maker's leaf, the look only. In a frame
    its maker fills: the frame's own source leaf, at the maker's offset, turn and scale ratio from the frame (draft/
    doors.py `source_leaf`; a frame we added takes the maker's choice). With no such frame: the door's own source row's
    leaf at its source's scale, where the door stands (`own_leaf`). One ref.move of base, pose and scale: the row keeps
    its id, its pair both ways, its room, lock, owner, name and marker; its arrival moves along the floor with it."""
    from tools.places.draft import doors as doors_mod
    why = str(o.get("why") or "").strip()
    if not pos or not why:
        raise ValueError('restoredoor <door id> [--frame <frame id>] --why "<why>"')
    rows = _door_rows(sc)
    d = next((r for r in doors_mod.doors_of(rows) if r["id"] == pos[0] or r["id"].endswith(pos[0])), None)
    if d is None:
        raise ValueError(f"{pos[0]} is no door")
    fid = o.get("frame")
    if fid:
        fr = next((r for r in rows if r["id"] == fid or r["id"].endswith(str(fid))), None)
    else:
        fr = doors_mod.frame_of(d, rows, sc.bases)
    leaf = doors_mod.source_leaf(fr) if fr is not None else None
    if leaf is None:            # no frame of the maker's: the door's own source leaf, at its source's scale, where it stands
        own = doors_mod.own_leaf(d)
        if own is None:
            raise ValueError(f"{d['id']}: no maker's leaf: no frame its maker fills, and no source row of its own")
        leaf = own
    if not d.get("door") and _is_load_leaf(leaf["base"], sc.bases):
        raise ValueError(f"{d['id']}: a shut door in a doorway whose room was not carried; its maker's leaf "
                         f"{leaf['base']} is a load door and would open nowhere (place-rooms, a cut): it stays shut")
    files = getattr(sc, "files", None)    # the row as the place's files hold it: the studio checks `before` against them
    if isinstance(files, dict):
        raw = {r["id"]: r for r in (files.get("spaces", {}).get(sc.space, {}).get("refs") or [])}
        d = raw.get(d["id"], d)
    if leaf.get("keeps_pose") and sc.space != "exterior":    # a carried room is its source cell: the maker's spot
        leaf = dict(leaf, pos=leaf["src_pos"], rot=leaf["src_rot"])
    elif leaf.get("keeps_pose"):
        leaf = dict(leaf, pos=list(d["pos"]), rot=list(d.get("rot") or [0, 0, 0]))
    keys = ("base", "pos", "rot", "scale", "seat", "why", "swapped_from")
    # the door keeps standing on its building (the doors check reads `seat.on` as the thing holding the door, never its
    # arrival's obstacle); its height on it is the new leaf's
    on = (d.get("seat") or {}).get("on")
    carrier = next((r for r in rows if r.get("id") == on), None) if on else None
    seat = ({"mode": "on", "on": on, "dz": round(float(leaf["pos"][2]) - float(carrier["pos"][2]), 2)}
            if carrier and carrier.get("pos") else {"mode": "free"})
    after = dict(copy.deepcopy(d), base=leaf["base"], pos=leaf["pos"], rot=leaf["rot"], scale=leaf["scale"],
                 why=f"{why} ({leaf['why']})", seat=d.get("seat") if leaf.get("keeps_pose") else seat)
    # the leaf's look and pose only: its pair, room, lock, owner, name and marker stay ours (the edit carries its
    # arrival along the floor with it)
    after.pop("swapped_from", None)
    op = {"op": "ref.move", "space": sc.space, "id": d["id"], "call": "fault",
          "before": {k: copy.deepcopy(d.get(k)) for k in keys}, "after": {k: copy.deepcopy(after.get(k)) for k in keys}}
    if keeps_arrival(d, leaf["pos"]):
        op["keep_arrival"] = True
    return [op]


def _is_load_leaf(base: str, bases: dict) -> bool:
    """Whether a door base is a load door (a leaf one uses to go elsewhere), by Bethesda's names, as the plugin parity
    check reads it."""
    b = (bases or {}).get(base)
    if b is None:
        from tools.places.draft import io
        b = io.catalogue_bases({base}).get(base) or {}
    return "load" in str(b.get("model") or "").lower().rsplit("/", 1)[-1] or "load" in str(b.get("edid") or "").lower()


ARRIVAL_AHEAD = 48.0   # an arrival kept for a restored leaf stands at least this far out in front of it


def keeps_arrival(d: dict, new_pos) -> bool:
    """Whether a leaf put back in its frame keeps the arrival it had: when that arrival still stands out in front of
    the leaf where it now stands (the leaf went back into its arch, as a ruin door on a vestibule's back wall), so the
    one stepping out lands on the street's walking mesh as before, never inside the arch; a leaf brought out past its
    old arrival takes it along instead."""
    arr = (d.get("door") or {}).get("arrival")
    if not arr or not d.get("pos"):
        return False
    out = [a - p for a, p in zip(arr[:2], d["pos"][:2])]
    n = math.hypot(*out)
    if n < 1:
        return False
    ahead = ((arr[0] - new_pos[0]) * out[0] + (arr[1] - new_pos[1]) * out[1]) / n
    return ahead >= ARRIVAL_AHEAD


def fitleaf_ops(sc, pos: list[str], o: dict) -> list[dict]:
    """`fitleaf <door id> <leaf base> --scale s --why "<why>"`: a held leaf put in a door's opening at the scale the
    place-doors table gives for that opening's kind, seated as `seatdoor` seats one (its foot on the floor, its face on
    the wall's face, its middle on the opening's middle) and stepped out from the wall until nothing of it crosses the
    leaf, as one ref.move: the row keeps its id, its pair, its room and its arrival. Used on one door with a look after
    it."""
    from tools.places.draft import doors as doors_mod
    why = str(o.get("why") or "").strip()
    if len(pos) < 2 or not why or o.get("scale") is None:
        raise ValueError('fitleaf <door id> <leaf base> --scale s --why "<why>"')
    rows = _door_rows(sc)
    d = next((r for r in doors_mod.doors_of(rows) if r["id"] == pos[0] or r["id"].endswith(pos[0])), None)
    if d is None:
        raise ValueError(f"{pos[0]} is no door")
    files = getattr(sc, "files", None)
    raw = d
    if isinstance(files, dict):
        raw = {r["id"]: r for r in (files.get("spaces", {}).get(sc.space, {}).get("refs") or [])}.get(d["id"], d)
    cand = dict(copy.deepcopy(d), base=pos[1], scale=float(o["scale"]))
    if sc.piece({"id": "_", "base": pos[1], "pos": [0, 0, 0]}).get("missing"):
        raise ValueError(f"{pos[1]} is not in the catalogue")
    others = [r for r in rows if r is not d]
    fr = doors_mod.frame_of(d, rows, sc.bases)
    fy = doors_mod.frame_normal(fr, sc.bases) if fr else None
    m = doors_mod.measure(cand, [cand] + others, sc.bases, sc.ground)
    if fy is not None and m is not None:        # square to its frame's way through, as its house was turned
        turn = doors_mod.square_to(fy, m["_pose"]["yaw"] + math.pi / 2)
        rot = list(cand.get("rot") or [0, 0, 0])
        rot[2] = round((float(rot[2]) - turn) % (2 * math.pi), 5)     # a record's z turn is clockwise
        cand["rot"] = rot
        m = doors_mod.measure(cand, [cand] + others, sc.bases, sc.ground)
    if fr is not None:     # from its frame's middle (a leaf left off its house, or at the vestibule's front, is found)
        cand["pos"] = [float(fr["pos"][0]), float(fr["pos"][1]), float(cand["pos"][2])]
        m = doors_mod.measure(cand, [cand] + others, sc.bases, sc.ground)
    mv = doors_mod.seat_shift(m) if m else None
    if mv is None:
        raise ValueError(f"{d['id']}: no building found beside the door to seat the leaf in")
    # out from the wall's face, a step at a time, until nothing of the wall (a dome's flared foot) crosses the leaf
    yaw, out = m["_pose"]["yaw"], m["_pose"]["out"]
    nx, ny = -math.sin(yaw) * out, math.cos(yaw) * out
    base_pos = cand["pos"]
    for t in (0.0, 4.0, 8.0, 12.0, 16.0, 24.0):
        trial = dict(cand, pos=[base_pos[0] + mv[0] + nx * t, base_pos[1] + mv[1] + ny * t, base_pos[2] + mv[2]])
        ol = doors_mod.outline(trial, [trial] + others, sc.bases, sc.ground, out)
        if ol is None or (ol.get("cross_in") or 0) <= doors_mod.CROSS_IN:
            mv = [mv[0] + nx * t, mv[1] + ny * t, mv[2]]
            break
    keys = ("base", "pos", "rot", "scale", "seat", "why", "swapped_from")
    after = dict(copy.deepcopy(raw), base=pos[1], scale=float(o["scale"]), why=why, seat={"mode": "free"},
                 swapped_from=raw.get("swapped_from") or raw.get("base"), rot=cand.get("rot"),
                 pos=[round(base_pos[i] + mv[i], 3) for i in range(3)])
    return [{"op": "ref.move", "space": sc.space, "id": d["id"], "call": "fault",
             "before": {k: copy.deepcopy(raw.get(k)) for k in keys}, "after": {k: copy.deepcopy(after.get(k)) for k in keys}}]


def _source_scale(base: str) -> float:
    """The scale the sources place a base at when they all agree (a house the source stands at 1.3 is placed at 1.3,
    so its door and frame at the source's offsets fit it); 1 otherwise."""
    from tools.places.draft import scales
    try:
        return scales.source_scale(base) or 1.0
    except OSError:
        return 1.0


def _edge(sc, pos, o, sess) -> list[dict]:
    """`edge <structure> --side n|e|s|w | --from x,y --to x,y --palette <groups|form keys> --every <m> --why "<why>"`:
    one run of dressing along one stretch of the structure's seam (tools/places/look/edge.py)."""
    from tools.places import seams, settle
    from tools.places.look import edge
    if sc.space != "exterior":
        raise ValueError("edge dresses a structure's foot on the ground: outside only")
    if not hasattr(sc, "walks"):
        import json as _j
        from tools.places import placemap
        try:
            sc.walks = [p.get("points") or [] for p in _j.loads((placemap.MAPS / f"{sc.place_id}.json").read_text()).get("paths") or []]
        except (OSError, ValueError):
            sc.walks = []
    hard = [p for p in sc.pieces if p.get("model") and p.get("kind") not in ("light", "marker", "other", "actor")
            and not seams.loose(p["model"])]   # a stone or a tuft among strewn chips cuts nothing a player sees

    def place_one(base, x, y, rot, scale):
        return _place(sc, [base, f"{x:.2f},{y:.2f}"], {"above": 0, "on": "ground", "rot": rot, "scale": scale,
                                                         "why": o["why"]}, sess)

    def clear(got):
        r = got[0]["ref"]
        g = sc.ground.height(r["pos"][0], r["pos"][1]) if sc.ground is not None else None
        p = sc.piece(dict(r, pos=[r["pos"][0], r["pos"][1], g if g is not None else r["pos"][2]]))
        if not p or not p.get("model"):
            return f"{r['base']} has no mesh to judge"
        depth, into = settle.cut(p, [q for q in hard + edge_laid(sc) if q["id"] != r["id"]],
                                 ground=sc.ground.height if sc.ground is not None else None)   # only above the land
        if depth <= settle.CLEAR:
            sc._edge_laid = edge_laid(sc) + [p]
            return ""
        q = next(q for q in hard + edge_laid(sc) if q["id"] == into)
        far = math.hypot(p["m"][0][3] - q["m"][0][3], p["m"][1][3] - q["m"][1][3])
        return f"{r['base']} cuts {depth:.0f} into {into} ({q.get('kind')}, {far:.0f} away in plan)"
    sc._edge_laid = []
    return edge.run(sc, pos, o, sess, place_one, clear)


def edge_laid(sc) -> list[dict]:
    return list(getattr(sc, "_edge_laid", None) or [])


def _batch(sc, pos, sess) -> list[dict]:
    """`batch @<wants.jsonl>`: many things of one room placed in one stroke, as the kit furnishes a room: the room's
    free space read once from its real triangles, the wants judged largest first, each thing put becoming an obstacle
    for the next. A want is one JSON line: {"base": key | "bases": [key, ...] (options, the first that fits wins),
    "at": [x, y, z] (where, roughly: the search starts there), "wall": true (backed on a wall), "on": <id> (on that
    piece's surfaces), "rot": deg, "why": "..."}. One ref.add per thing put; the answer's table gives each want's
    pose or its refusal with why."""
    from tools.places import finder, freespace, shape
    if not pos or not pos[0].startswith("@"):
        raise ValueError("batch @<wants.jsonl>")
    wants = [json.loads(ln) for ln in Path(pos[0][1:]).read_text().splitlines() if ln.strip()]

    def area(w):
        b = w.get("base") or (w.get("bases") or [None])[0]
        p = sc.piece({"id": "_", "base": b, "pos": [0, 0, 0], "rot": [0, 0, 0]}) if b else None
        if not p or not p.get("model") or w.get("on"):
            return 0.0
        S = shape.posed(p)
        return float(np.prod(S.hi[:2] - S.lo[:2]))
    order = sorted(range(len(wants)), key=lambda i: -area(wants[i]))
    rooms: dict = {}
    ops, table = [], []
    for i in order:
        w = wants[i]
        why = str(w.get("why") or "").strip()
        if not why:
            table.append({"want": i, "put": None, "why": "no why given"})
            continue
        at = [float(v) for v in w.get("at") or [0, 0, 0]]
        done = None
        last = None
        for b in ([w["base"]] if w.get("base") else list(w.get("bases") or [])):
            out_ = sc.space == "exterior"   # outdoors a thing stands on the ground (seat above 0), as place --above 0
            row = _place(sc, [b, ",".join(str(v) for v in (at + [0.0] * 3)[:2 if out_ else 3])],
                         {"why": why, "rot": w.get("rot") or 0.0} | ({"above": 0.0} if out_ else {}), sess)[0]["ref"]
            p0 = finder._posed(sc, row)
            if p0 is None or not p0.get("model"):
                last = f"{b}: no mesh"
                continue
            if sc.space == "exterior":   # outdoors: the nearest spot that cuts no hard neighbour (finder.find_out)
                got = finder.find_out(sc, row, near=at[:2])
                if got["pose"] is None:
                    last = f"{b}: {got.get('tried')} spots judged, failing on {got.get('why')}"
                    continue
                row["pos"], row["rot"] = got["pose"]["pos"], got["pose"].get("rot", row["rot"])
                ops.append({"op": "ref.add", "space": sc.space, "call": "fault", "ref": row,
                            "_seated": f"put by the finder ({got.get('from')})"})
                done = {"want": i, "id": row["id"], "base": b, "pos": row["pos"],
                        "rot_deg": round(math.degrees(row["rot"][2])), "from": got.get("from")}
                break
            lvl = None
            if not w.get("on"):   # one free-space read per floor level of the room (within 16 units is one level)
                f = finder._floor_z(sc, at[0], at[1], at[2])
                f = at[2] if f is None or abs(f - at[2]) > 16.0 else f   # the level the want gives (a stair is no floor)
                lvl = next((k for k in rooms if abs(k - f) <= 16.0), None)
                if lvl is None:
                    lvl = f
                    rooms[lvl] = freespace.Room(sc.pieces, lvl)
            got = finder.find(sc, row, near=at, wall=bool(w.get("wall")), within=w.get("on"),
                              free=rooms.get(lvl) if lvl is not None else None)
            if got["pose"] is None:
                last = f"{b}: {got['tried']} spots judged, failing on {got['why']}"
                continue
            row["pos"], row["rot"] = got["pose"]["pos"], got["pose"]["rot"]
            if lvl is not None:
                rooms[lvl].add(finder._posed(sc, row))
            op = {"op": "ref.add", "space": sc.space, "call": "fault", "ref": row,
                  "_seated": f"put by the finder ({got['from']})"}
            if got.get("free"):
                op["_free"] = True
            ops.append(op)
            done = {"want": i, "id": row["id"], "base": b, "pos": row["pos"], "rot_deg": round(math.degrees(row["rot"][2])),
                    "from": got["from"]}
            break
        table.append(done or {"want": i, "put": None, "why": last})
    ops = seat_and_clear(sc, ops) if ops else ops
    if ops:
        ops[0]["_batch"] = sorted(table, key=lambda t: t["want"])
    else:
        raise ValueError(f"batch: nothing put: {table}")
    return ops


def _place(sc, pos, o, sess) -> list[dict]:
    """`place <base> <x,y[,z]> [--rot deg] [--scale s (default: the sources' own scale for the base)] [--above dz [--on surface|ground]] [--kind k] [--within id] [--shown "<name>"] --why "<why>"`: one piece of
    any base, by hand, as one ref.add: at z as given (seat free), or `--above dz` over the ground there (seat above); a marker or furniture `--above` sits on the walked surface of a deck or platform over the ground there (seat on it, `--on ground` for the terrain). Its
    kind is the base's own (the catalogue's, as the source's rows of that base have it: an effect is `other`, a basket of
    fish `clutter`), `--kind` over it; `--within` names what it rests in (an egg in its nest or a sap pool, a basket on a
    stall), the one carrier rule the overlap check reads (check.rests)."""
    why = str(o.get("why") or "").strip()
    if len(pos) < 2 or not why:
        raise ValueError('place <base> <x,y[,z]> [--rot deg] [--scale s] [--above dz] [--kind k] --why "<why it is here>"')
    xyz = [float(v) for v in pos[1].split(",")]
    above = o.get("above")
    bases = getattr(sc, "bases", None)
    if isinstance(bases, dict) and pos[0] not in bases:
        from tools.places.look.scene import fill_from_catalogue
        try:
            fill_from_catalogue(bases, [pos[0]])
        except Exception:  # noqa: BLE001 - no catalogue here: the kind falls back below
            pass
    b = ((bases or {}).get(pos[0]) or {}) if isinstance(bases, dict) else {}
    if isinstance(bases, dict) and bases and not b:
        # an editor id or a typo is no base: the piece would be written with a base no build or scene can place
        raise ValueError(f"place: {pos[0]!r} is no base the place or the catalogue holds; give its form key "
                         f"(Plugin.esp:XXXXXX), as `search` names it")
    if above is not None:
        seat = {"mode": "above", "dz": float(above)}
        g = sc.ground.height(xyz[0], xyz[1])
        z = (g if g is not None else 0.0) + float(above)
        # a marker or a piece of furniture sits on the walked surface over the ground there (a deck, a platform),
        # read from the meshes' triangles; `--on ground` keeps it on the terrain
        on = str(o.get("on") or ("surface" if (o.get("kind") or b.get("kind")) in SURFACE_KINDS else "ground"))
        if on == "surface":
            from tools.places.look import framing
            w, pid = framing.stand_surface(sc.everything() if hasattr(sc, "everything") else sc.pieces, sc.ground, xyz[0], xyz[1])
            sup = next((p for p in (sc.everything() if hasattr(sc, "everything") else sc.pieces) if p["id"] == pid), None)
            if pid is not None and w is not None and (g is None or w > g + 1.0) and sup is not None:
                seat = {"mode": "on", "on": pid, "dz": round(w + float(above) - float(((getattr(sc, "refs", {}) or {}).get(pid) or {}).get("pos", [0, 0, sup["m"][2][3]])[2]), 2)}
                z = w + float(above)
    else:
        if len(xyz) < 3:
            raise ValueError("place needs x,y,z, or x,y with --above dz")
        seat, z = {"mode": "free", "dz": 0.0}, xyz[2]
    if o.get("within"):
        seat["carrier"] = str(o["within"])
    model = str(b.get("model") or "").replace("\\", "/").lower()
    # an effect (smoke, a fire's flames) is `other` as the extractor files it (Extractor.KindOfBase), never a solid
    own = "other" if model.startswith("effects/") or model.rsplit("/", 1)[-1].startswith("fx") else b.get("kind")
    next_n(sc, sess, "PLACE")
    row = {"id": f"{look_stem(sc, sess['n'])}PLACE", "base": pos[0], "kind": o.get("kind") or own or "static",
           "pos": [round(xyz[0], 2), round(xyz[1], 2), round(z, 2)],
           "rot": [0.0, 0.0, round(math.radians(float(o.get("rot") or 0.0)), 5)], "scale": float(o.get("scale") or _source_scale(pos[0])), "layer": "place",
           "flags": [], "seat": seat, "why": why, "tier": "AGENT_INVENTED"}
    if o.get("radius") is not None:   # a sound marker heard to this many units (the ref's radius), over its base's own
        row["radius"] = float(o["radius"])
    if o.get("shown"):   # what the crosshair names on a piece that names its way by the ref (a signpost's arm)
        from tools.places.own_bases import BY_REF
        if pos[0] not in BY_REF:
            raise ValueError(f"place --shown: {pos[0]} names nothing by its ref; only a direction post and its arms do")
        row["shown"] = str(o["shown"])
    from tools.places.light_pairs import light_row   # a light source comes with its light, as the game places it
    lit = light_row(row, f"{row['id']}L", sc.space == "exterior")
    return [{"op": "ref.add", "space": sc.space, "call": "fault", "ref": r} for r in [row] + ([lit] if lit else [])]


LEVEL_CORE = 0.6   # `land --level`: the share of the radius made level; the rest eases back to the ground


def land_ops(files: dict, ground, pos, o) -> list[dict]:
    """`land <x,y> <radius> <dz> --why "<why>"`: raise (dz > 0) or lower the ground by dz at x,y, easing to nothing at
    radius (a cosine), as one land.patch per cell the circle reaches: a mound under legs, a bank at a walk's end.
    `land <x,y> <radius> --level <z> --why "<why>"`: the ground made level at z over the inner LEVEL_CORE of the
    circle (a square, a yard a crowd stands on), eased back to the ground as it was at the radius. Inside
    the place's footprint only; every vertex's patch stays within the draft check's land bound (`fit.patch_max`, 105)
    and the stroke is refused when it would pass it. `undo` takes it back like any stroke."""
    why = str(o.get("why") or "").strip()
    level = o.get("level")
    if len(pos) < (2 if level not in (None, True) else 3) or not why:
        raise ValueError('land <x,y> <radius> <dz> --why "<why>"  or  land <x,y> <radius> --level <z> --why "<why>"')
    x0, y0 = (float(v) for v in pos[0].split(",")[:2])
    rad = float(pos[1])
    dz = float(pos[2]) if level in (None, True) else 0.0
    place = files["place"]
    bound = float((place.get("fit") or {}).get("patch_max", 105.0))
    centre = (place.get("fit") or {}).get("anchor")
    if centre and math.dist((x0, y0), centre) + rad > float(place.get("radius_m", 0)) * 70.0 > 0:
        raise ValueError(f"land: the circle reaches outside the place's footprint ({place.get('radius_m')} m)")
    cur: dict = {}
    # a cell's rows become one when patched (edits.apply); that row is bounded as the draft check bounds it: the
    # carried ground's by the ground cap, any other by patch_max
    from tools.places.draft.check import land_bound
    cell_bound: dict = {}
    for r in files.get("land") or []:
        c = (int(r["cell"][0]), int(r["cell"][1]))
        if c not in cell_bound:
            cell_bound[c] = land_bound(r, place)
        for v in r["verts"]:
            k = (c[0], c[1], int(v[0]), int(v[1]))
            cur[k] = cur.get(k, 0.0) + float(v[2])
    add: dict = {}
    for gx in range(int(math.floor((x0 - rad) / 128)), int(math.ceil((x0 + rad) / 128)) + 1):
        for gy in range(int(math.floor((y0 - rad) / 128)), int(math.ceil((y0 + rad) / 128)) + 1):
            d = math.dist((gx * 128, gy * 128), (x0, y0))
            if d >= rad:
                continue
            if level in (None, True):
                add[(gx, gy)] = round(dz * (0.5 + 0.5 * math.cos(math.pi * d / rad)), 1)
            else:   # level: the whole difference inside the core, eased to nothing at the radius
                h = ground.vertex(gx, gy) if ground is not None else None
                if h is None:
                    continue
                core = rad * LEVEL_CORE
                ease = 1.0 if d <= core else 0.5 + 0.5 * math.cos(math.pi * (d - core) / (rad - core))
                add[(gx, gy)] = round((float(level) - h) * ease, 1)
    per: dict = {}
    for (gx, gy), a in add.items():
        if not a:
            continue
        for cx in {gx // 32, (gx - 1) // 32}:
            for cy in {gy // 32, (gy - 1) // 32}:
                col, row = gx - cx * 32, gy - cy * 32
                if 0 <= col <= 32 and 0 <= row <= 32 and (ground is None or (cx, cy) in ground.cells):
                    b = round(cur.get((cx, cy, row, col), 0.0), 3)
                    cap = cell_bound.get((cx, cy), bound)
                    if abs(b + a) > cap:
                        raise ValueError(f"land: vertex {gx},{gy} would be patched by {b + a:.0f}, past the land bound {cap:.0f}: "
                                         "bring the unit down instead")
                    per.setdefault((cx, cy), []).append([row, col, b, round(b + a, 3)])
    return [{"op": "land.patch", "cell": [cx, cy], "verts": sorted(v), "call": "fault", "note": why}
            for (cx, cy), v in sorted(per.items())]


def land_riders(files: dict, ground, ops: list[dict]) -> list[dict]:
    """What stands on the land a stroke moves goes with it in the same stroke: every outdoor ref seated on the ground
    (a seat mode other than free or `on`) whose seated height the patched ground changes is written at its new
    height by its own seat rule (seat.seat_z), and what rides `on` one of them rises or falls with it. Only those
    refs: a ref the stroke's land does not reach keeps its row (Giovesse, 2026-12-20: 39 plants left at their old
    height inside a graded strip, found by the draft check)."""
    import copy as _copy

    from tools.places import seat
    rows = [{"cell": op["cell"], "verts": [[v[0], v[1], round(float(v[3]) - float(v[2]), 3)] for v in op["verts"]]}
            for op in ops if op.get("op") == "land.patch"]
    if ground is None or not rows:
        return []
    after = seat.Ground({k: list(v) for k, v in ground.cells.items()}, ground.water_by_cell, ground.default_water, ground.sha)
    after.apply_patches(rows)
    touched = {(int(r["cell"][0]), int(r["cell"][1])) for r in rows}
    refs = [r for r in ((files.get("spaces") or {}).get("exterior") or {}).get("refs") or [] if not r.get("removed")]
    out, moved = [], {}
    for r in refs:
        mode = (r.get("seat") or {}).get("mode", "free")
        cx, cy = math.floor(r["pos"][0] / 4096.0), math.floor(r["pos"][1] / 4096.0)
        if mode in ("free", "on") or not any((cx + i, cy + j) in touched for i in (-1, 0, 1) for j in (-1, 0, 1)):
            continue
        z0, z1 = seat.seat_z(r, ground), seat.seat_z(r, after)
        if abs(z1 - z0) > 1e-3:   # the land under it moved: it stands where its own rule puts it on the new land
            moved[r["id"]] = z1 - float(r["pos"][2])
            out.append({"op": "ref.move", "space": "exterior", "id": r["id"], "call": "fault",
                        "before": {"pos": _copy.deepcopy(r["pos"])},
                        "after": {"pos": [r["pos"][0], r["pos"][1], z1]}})
    for r in refs:   # riders: a lantern on a post the land lifted
        dz = moved.get((r.get("seat") or {}).get("on")) if (r.get("seat") or {}).get("mode") == "on" else None
        if dz and r["id"] not in moved:
            out.append({"op": "ref.move", "space": "exterior", "id": r["id"], "call": "fault",
                        "before": {"pos": _copy.deepcopy(r["pos"])},
                        "after": {"pos": [r["pos"][0], r["pos"][1], round(r["pos"][2] + dz, 3)]}})
    return out


def grade_heights(points, width: float, shoulder: float, ends, natural):
    """The graded ground of a strip laid along `points` [(x, y), ...]: {(gx, gy): height} for every 128-unit ground
    vertex within width/2 + shoulder of the line. The bed (within width/2) runs an even grade from ends[0] to ends[1]
    along the line, level across; the shoulder blends from the bed's height back to `natural(gx, gy)` (the ground as it
    stands) with a smoothstep, a cut's bank or a fill's batter. Vertices `natural` gives no height for are left out."""
    segs, total = [], 0.0
    for a, b in zip(points, points[1:]):
        ln = math.dist(a, b)
        segs.append((a, b, ln, total))
        total += ln
    if total <= 0:
        raise ValueError("land --grade needs a course of at least two different points")
    half, reach = width / 2.0, width / 2.0 + shoulder
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    out = {}
    for gx in range(int(math.floor((min(xs) - reach) / 128)), int(math.ceil((max(xs) + reach) / 128)) + 1):
        for gy in range(int(math.floor((min(ys) - reach) / 128)), int(math.ceil((max(ys) + reach) / 128)) + 1):
            px, py = gx * 128.0, gy * 128.0
            best = None
            for (a, b, ln, s0) in segs:
                t = 0.0 if ln == 0 else max(0.0, min(1.0, ((px - a[0]) * (b[0] - a[0]) + (py - a[1]) * (b[1] - a[1])) / ln ** 2))
                d = math.dist((px, py), (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
                if best is None or d < best[0]:
                    best = (d, s0 + t * ln)
            d, s = best
            if d > reach:
                continue
            bed = ends[0] + (ends[1] - ends[0]) * s / total
            if d <= half:
                out[(gx, gy)] = bed
                continue
            h = natural(gx, gy)
            if h is None:
                continue
            w = (d - half) / shoulder if shoulder > 0 else 1.0
            k = w * w * (3 - 2 * w)
            out[(gx, gy)] = bed + (h - bed) * k
    return out


def land_grade_ops(files: dict, ground, pos, o) -> list[dict]:
    """`land <x,y> <x,y> [...] --grade --width <w> --shoulder <s> [--ends <z0>,<z1>] --why "<why>"`: a road's bed or a
    causeway graded along a course laid by hand: level across `width`, an even grade from the course's first point to
    its last (`--ends`, else the ground's heights there), the shoulders blended back to the ground over `shoulder` (a
    cut's bank or a fill's batter). Written as land.patch rows like any land stroke, bounded the same way."""
    why = str(o.get("why") or "").strip()
    pts = [tuple(float(v) for v in p.split(",")[:2]) for p in pos]
    if len(pts) < 2 or not why or o.get("width") in (None, True):
        raise ValueError('land <x,y> <x,y> [...] --grade --width <w> --shoulder <s> [--ends z0,z1] --why "<why>"')
    width, shoulder = float(o["width"]), float(o.get("shoulder") or 0.0)
    if o.get("ends") not in (None, True):
        ends = [float(v) for v in str(o["ends"]).split(",")]
    else:
        ends = [ground.height(*pts[0]), ground.height(*pts[-1])]
        if None in ends:
            raise ValueError("land --grade: no ground at the course's ends; give --ends z0,z1")
    want = grade_heights(pts, width, shoulder, ends, ground.vertex)
    place = files["place"]
    bound = float((place.get("fit") or {}).get("patch_max", 105.0))
    from tools.places.draft.check import land_bound
    cur: dict = {}
    cell_bound: dict = {}
    for r in files.get("land") or []:
        c = (int(r["cell"][0]), int(r["cell"][1]))
        cell_bound.setdefault(c, land_bound(r, place))
        for v in r["verts"]:
            k = (c[0], c[1], int(v[0]), int(v[1]))
            cur[k] = cur.get(k, 0.0) + float(v[2])
    per: dict = {}
    for (gx, gy), z in want.items():
        h = ground.vertex(gx, gy)
        if h is None:
            continue
        a = round(z - h, 1)
        if not a:
            continue
        for cx in {gx // 32, (gx - 1) // 32}:
            for cy in {gy // 32, (gy - 1) // 32}:
                col, row = gx - cx * 32, gy - cy * 32
                if 0 <= col <= 32 and 0 <= row <= 32 and (cx, cy) in ground.cells:
                    b = round(cur.get((cx, cy, row, col), 0.0), 3)
                    cap = cell_bound.get((cx, cy), bound)
                    if abs(b + a) > cap:
                        raise ValueError(f"land --grade: vertex {gx},{gy} would be patched by {b + a:.0f}, past the land "
                                         f"bound {cap:.0f}: lay the course where the ground allows, or a gentler grade")
                    per.setdefault((cx, cy), []).append([row, col, b, round(b + a, 3)])
    return [{"op": "land.patch", "cell": [cx, cy], "verts": sorted(v), "call": "fault", "note": why}
            for (cx, cy), v in sorted(per.items())]


def _raw_ops(pos) -> list[dict]:
    """`op <file.json>`: one stroke of the studio's own ops (a list, or one op), as the owner's studio writes them
    (people's spots, paths, quest spots, rows of any kind), each in the space it names, else the scene's; `edits.apply`
    checks them at commit."""
    import json

    from tools.places.edits import OPS
    got = json.loads(Path(pos[0]).read_text())
    ops = got if isinstance(got, list) else [got]
    for op in ops:
        if "op" not in op:
            raise ValueError(f"an op needs its kind: {op}")
        if op["op"] not in OPS:   # refused here, before the stroke enters the session and stops every later view
            raise ValueError(f"unknown op {op['op']!r}: one of {', '.join(sorted(OPS))}")
        op.setdefault("call", "fault")
    return ops


def _flush(sc, pos, o, sess) -> list[dict]:
    """`flush <base> <target> <heading deg | x,y[,z]> [--height h | --roof [--along d]] [--scale s] [--sink d]
    [--roll deg] [--face +y|-y|+x|-x] --why "<why>"`: one piece set into the target's surface by its real triangles
    (hands.flush), as one ref.add; the answer gives the hit point, the normal and what was struck."""
    why = str(o.get("why") or "").strip()
    if len(pos) < 3 or not why:
        raise ValueError('flush <base> <target> <heading deg | x,y[,z]> [--height h | --roof] [--scale s] [--sink d] '
                         '[--roll deg] [--face +y|-y|+x|-x] --why "<why it is here>"')
    base, target, at = pos[0], pos[1], pos[2]
    th = sc.resolve(target)
    if len(th["pieces"]) != 1:
        raise ValueError(f"{target} is {len(th['pieces'])} pieces: name the one ref the piece goes on")
    face = str(o.get("face") or "+y")
    if face not in hands.FACES:
        raise ValueError(f"--face {face}: one of {', '.join(hands.FACES)}")
    where = ("point", [float(v) for v in at.split(",")]) if "," in at else ("heading", float(at))
    bases = getattr(sc, "bases", None)
    if isinstance(bases, dict) and base not in bases:
        from tools.places.look.scene import fill_from_catalogue
        try:
            fill_from_catalogue(bases, [base])
        except Exception:  # noqa: BLE001 - no catalogue here: refused below
            pass
    b = ((bases or {}).get(base) or {}) if isinstance(bases, dict) else {}
    from tools.places.look import rays
    bt = rays.model_tris(b.get("model"))
    if not len(bt):
        raise ValueError(f"{base} has no model triangles to set (not in the catalogue, or its model unread)")
    pieces = sc.everything() if hasattr(sc, "everything") else sc.pieces
    got = hands.flush(th["pieces"][0], pieces, bt, where, height=None if o.get("height") is None else float(o["height"]),
                      roof=bool(o.get("roof")), scale=float(o.get("scale") or 1), sink=float(o.get("sink") or 0),
                      roll=float(o.get("roll") or 0), face=face, along=float(o.get("along") or 0))
    model = str(b.get("model") or "").replace("\\", "/").lower()
    own = "other" if model.startswith("effects/") or model.rsplit("/", 1)[-1].startswith("fx") else b.get("kind")
    next_n(sc, sess, "FLUSH")
    row = {"id": f"{look_stem(sc, sess['n'])}FLUSH", "base": base, "kind": own or "static",
           "pos": got["pos"], "rot": got["rot"], "scale": got["scale"], "layer": "place", "flags": [],
           "seat": {"mode": "free", "dz": 0.0}, "why": why, "tier": "AGENT_INVENTED"}
    from tools.places.light_pairs import light_row
    lit = light_row(row, f"{row['id']}L", sc.space == "exterior")
    ops = [{"op": "ref.add", "space": sc.space, "call": "fault", "ref": r} for r in [row] + ([lit] if lit else [])]
    ops[0]["_flush"] = {k: got[k] for k in ("hit", "normal", "struck")}
    return ops


def _steps(sc, pos, o, sess) -> list[dict]:
    """`steps <from deck or door> <to point or thing>`: one flight of the place's own kit, as one ref.add."""
    if len(pos) < 2:
        raise ValueError("steps <from deck, structure or door> <to ground point or thing> [--why ...]")
    frm, to = sc.resolve(pos[0]), sc.resolve(pos[1])
    at = _point(to)
    deck = hands.deck_of(sc, frm, at)
    next_n(sc, sess, "STEPS")
    why = str(o.get("why") or f"steps from {frm['name']} down to {to['name']}")
    got = hands.lay_steps(sc, deck, at, f"{look_stem(sc, sess['n'])}STEPS", why)
    return [{"op": "ref.add", "space": "exterior", "call": "fault", "ref": got["row"],
             "_flight": {k: got[k] for k in ("edid", "top", "foot", "base")} | {"from_deck": deck["id"]}}]


# ---------- the built walkable mesh ----------
_MESH: dict = {}


def built_mesh(place: str, space: str = "exterior"):
    """(Mesh, facts) of the place's built navmesh in `space`, cached per export; facts say which build and whether
    the place files are newer than it (stale)."""
    from tools.places.look import mesh
    from tools.places.look.scene import data_out
    from tools.places.seat import PLACES
    path, build = mesh.find(place, data_out())
    if path is None:
        return None, {"mesh": None, "why": f"{place} has no build with a navmesh (draft check or the place build makes one)"}
    key = (str(path), path.stat().st_mtime, space)
    if key not in _MESH:
        _MESH.clear()
        _MESH[key] = mesh.load(path, space)
    facts = {"navmesh": str(path), **mesh.stale(PLACES / place, build, place)}
    if facts["stale"]:
        facts["warning"] = "STALE: the place files are newer than the build this mesh is of; rebuild before trusting it"
    facts["build"] = str(build)
    return _MESH[key], facts

_NET: dict = {}


def network_rule(place: str, build) -> dict | None:
    """What the build's own check calls off the town's main network, by its own rule (check.check_streets and the
    draft's island rule: walk.Walkable over the built mesh, walk.off_network, walk.islands): {doors_off: {door row
    id}, samples: [(street id, (x, y), on)]}; cached per build. None when the build cannot be read that way."""
    from pathlib import Path
    from tools.places.seat import PLACES
    if not build:
        return None
    plan = Path(build) / "shards" / place / "plan.json"
    if not plan.exists():
        return None
    key = (place, str(build), plan.stat().st_mtime)
    if key not in _NET:
        try:
            from tools.places import check as C
            from tools.places.draft import walk
            ctx = C.load(place, Path(build))
            ctx["place_dir"] = PLACES / place
            W = walk.Walkable(ctx, *C.surfaces(ctx))
            pf = PLACES / place / "paths.jsonl"
            paths = [json.loads(x) for x in pf.read_text().splitlines() if x.strip()] if pf.exists() else []
            paths = [p for p in paths if p.get("points")]
            off = {(s, tuple(round(v, 3) for v in q)) for s, q in walk.off_network(paths, [], W)[0]}
            samples = [(p["id"], q, (p["id"], tuple(round(v, 3) for v in q)) not in off)
                       for p in paths for _, q in walk.samples(p["points"])]
            _NET.clear()
            _NET[key] = {"doors_off": set(walk.islands(ctx, W)), "samples": samples}
        except Exception as e:  # noqa: BLE001  an unreadable build: the overlay keeps the plain mesh lookup
            _NET[key] = {"error": f"{type(e).__name__}: {e}"[:200]}
    got = _NET[key]
    return None if "error" in got else got


def mesh_marks(sc, M, net: dict | None = None) -> tuple[list, list]:
    """Door arrivals [(name, xyz, on the main network)] and street points [(xyz, on)] for the overlay and the numbers.
    With the build's own rule (`net`, network_rule): a door is off when the check calls its navmesh an island, a
    street's samples (every 64 units, as the check samples them) are off when the check calls them off: one rule."""
    di = M.door_islands()
    doors = []
    for p in sc.pieces:
        dd = p.get("door") or {}
        if p.get("kind") != "door" or not dd.get("to_space"):
            continue
        at = dd.get("arrival") or [p["m"][0][3], p["m"][1][3], p["m"][2][3]]
        if net is not None and p["id"] in di:
            on = p["id"] not in net["doors_off"]
        else:   # the island of its own door triangle; else the island under where one comes out of it
            isl = di[p["id"]] if p["id"] in di else M.island_of(at[0], at[1], at[2])
            on = isl == M.main
        doors.append((dd["to_space"], list(at), on))
    pts = []
    if net is not None:
        for _, q, on in net["samples"]:
            t, z = street_point(sc, M, q)
            pts.append(([q[0], q[1], z], on))
        return doors, pts
    for line in sc.files.get("paths") or []:
        for q in line.get("points") or []:
            t, z = street_point(sc, M, q)
            pts.append(([q[0], q[1], z], bool(t >= 0 and M.lab[t] == M.main)))
    return doors, pts


def street_point(sc, M, q) -> tuple[int, float]:
    """The triangle a street point stands on: the main network's under it if any, else the one nearest the ground."""
    g = sc.ground.height(q[0], q[1]) or 0.0
    t, z = M.tri_at(q[0], q[1], g + 200, tol=400)
    if t >= 0 and M.lab[t] != M.main:
        for zz in (g, g + 100, g + 300):
            t2, z2 = M.tri_at(q[0], q[1], zz, tol=60)
            if t2 >= 0 and M.lab[t2] == M.main:
                return t2, z2
    return (t, z) if t >= 0 else (-1, g)


def alt_tex_notes(sc) -> list[dict]:
    """Notes, not faults: the bases at the place whose alternate textures point at a set in no plugin, the engine's
    NullTextureSet (the shape taken away) or a set absent everywhere (the swap does not apply)."""
    from tools.places import draft_bundle
    cat, out = draft_bundle.catalogue(), {}
    for p in sc.pieces:
        row = cat.get(p.get("base") or "") or {}
        rows = [a for a in row.get("alt_tex") or [] if a.get("null_set") or a.get("set_absent")]
        if rows:
            n = out.setdefault(row["key"], {"base": row["key"], "edid": row.get("edid"), "refs": 0,
                                            "shapes": [f"{a['shape']} ({'NullTextureSet' if a.get('null_set') else 'set absent'})"
                                                       for a in rows]})
            n["refs"] += 1
    return sorted(out.values(), key=lambda n: n["base"])


def mesh_probe(sc, place: str, names: list[str]) -> dict:
    """`probe --mesh [a b]`: the islands and what stands on each; with two things, whether a walk joins them and,
    where it does not, where and how the mesh breaks between them."""
    M, facts = built_mesh(place)
    if M is None:
        return facts
    net = network_rule(place, facts.pop("build", None))
    doors, pts = mesh_marks(sc, M, net)
    facts["rule"] = "the build's check (walk.off_network, walk.islands)" if net is not None else "the mesh's islands"
    di = M.door_islands()
    by_isl: dict[int, dict] = {}
    for p in sc.pieces:
        if p["id"] in di:
            by_isl.setdefault(di[p["id"]], {"doors": [], "points": 0})["doors"].append((p.get("door") or {}).get("to_space"))
    for q, _ in pts:
        t, _z = M.tri_at(q[0], q[1], q[2], tol=8)
        if t >= 0:
            by_isl.setdefault(int(M.lab[t]), {"doors": [], "points": 0})["points"] += 1
    rows = [{"island": int(i), "triangles": int(M.count[i]), **({"main": True} if i == M.main else {}),
             "doors": by_isl.get(i, {}).get("doors", []), "street_points": by_isl.get(i, {}).get("points", 0)}
            for i in sorted(set(by_isl) | {M.main}, key=lambda i: -M.count[i])]
    res = {**facts, "islands": len(M.count), "triangles": int(len(M.T)), "listed": rows,
           "doors_off_main": [n for n, _, on in doors if not on],
           "street_points_off_main": sum(1 for _, on in pts if not on)}
    if len(names) >= 2:
        ends = []
        for n in names[:2]:
            th = sc.resolve(n)
            at = join_point(sc, th)
            pid = th["pieces"][0]["id"] if th["kind"] == "door" else None
            isl = di.get(pid, -1) if pid else -1
            if isl < 0:
                isl = M.island_of(at[0], at[1], at[2] if len(at) > 2 else None)
            ends.append({"thing": th["name"], "at": [round(v) for v in at], "island": int(isl)})
        res["join"] = {"from": ends[0], "to": ends[1], "joined": ends[0]["island"] == ends[1]["island"] >= 0}
        if not res["join"]["joined"] and min(e["island"] for e in ends) >= 0:
            g = M.gap(ends[0]["island"], ends[1]["island"])
            if g:
                g["pieces_at_gap"] = [
                    {"id": p["id"], "edid": p.get("edid")} for p in sc.pieces
                    if p.get("kind") not in ("light", "marker", "plant", "groundcover") and _box_has(p, g["at"], 48)][:8]
            res["join"]["gap"] = g
    return res


def join_point(sc, th) -> list:
    """Where a walk to or from a thing is measured: a door's arrival; a structure's first door's arrival, else the
    middle of its largest deck at the deck's height; a point as given; else the thing's middle at its lowest point."""
    if th.get("point") or th["kind"] == "door":
        return _point(th)
    for p in th["pieces"]:
        arr = (p.get("door") or {}).get("arrival") if p.get("kind") == "door" else None
        if arr:
            return list(arr)
    ds = hands.decks(sc, [sc.refs[p["id"]] for p in th["pieces"] if p["id"] in sc.refs])
    if ds:
        from tools.places.draft import walk
        r, z, rect = max(ds, key=lambda t: (t[2][2] - t[2][0]) * (t[2][3] - t[2][1]))
        x, y = walk.to_world(r, (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2)
        return [x, y, z]
    return _point(th)


def _box_has(p, at, pad):
    lo, hi = geom.aabb(p)
    return all(lo[k] - pad <= at[k] <= hi[k] + pad for k in range(3))
