"""`draft <stage> <place_id>`: one step of the draft alone, on the place files as they stand.

A place is changed narrowly. Each stage applies its own rule to the standing files, changes only the rows it owns
and leaves every other row byte for byte as it was; the run prints the rows changed, added and removed per file.
A row a hand placed (a committed agent edit or the owner's finalised studio save: moved, turned, sunk, dropped,
added or edited) stands as the hand left it, whatever the stage would write (tools/places/hands.py `keep_placed`,
run after every stage); the run logs each such row and what the stage would have done. A stage that would write outside what it
owns changes nothing and fails.

  fit        each piece in the cluster the source gives it (a light in its fixture's), standing where that cluster
             stands now; where a cluster sits on our land is the whole draft's search and is never run again here
  pieces     `draft.replace` and `draft.drop` as place.json has them: a row of another base than they give goes
             back to its source's piece or takes its replacement; a piece no longer dropped comes back
  ground     the source's ground carried under the place's footprint as land rows `by` "ground", blended into ours
             at the footprint's edge (tools/places/draft/ground.py); `draft ground <place> --dry` prints what it would do
  seating    each source piece's seat rule as measured in the source (a light `on` its fixture), then its height
  clearance  the world's plants cleared by the source's own measure round the standing buildings, doors, streets and
             the road ways in (approaches.json)
  streets    the build's network: flights, joins, arrivals, streets and patrols (`draft join`)
  people     each person's services as the record promises them (kind, detail, the network's destinations),
             promises a resident keeps, and names, from the people source
  lights     the lights of what we added (a forge's fire); each copied room's lights on the source's own bases
  stations   each promised crafting station the standing files lack, by the person who works it
  jail       the crime faction's jail: the jail room, the cell the player is put in, the prison markers both sides,
             the evidence chests (tools/places/draft/jail.py)
  primitives each copied ref's primitive by its class: a collision box kept with the piece it belongs to, one on
             the source's ground and a trigger that reaches nothing of ours dropped
             (tools/places/draft/primitives.py)
  hang       rope lanterns on the place's Hist and the trees round it, each on a hang point of its tree's own limbs
             (tools/places/draft/hang.py)
  sap        a pool of Hist sap at the roots of each living Hist (tools/places/draft/sap.py)
  bare       grassless ground (the streets' texture) painted under each deck, stair, fire set, bedroll and sap
             pool low enough for grass to stand up through it, from its mesh's real footprint
             (tools/places/draft/bare.py)
  add        the things the agent adds by hand (`draft.add`), outside or in a room (tools/places/draft/adds.py)
  names      each room's name, the one its door and the room show, from what the place data holds
             (tools/places/draft/names.py)
  quests     a first spot for every quest placement at the place that has none, drafted from the placement's words
             on the place's rows and walking mesh; the owner's spots are never changed (tools/places/quest_draft.py)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from tools.places import edits, formids
from tools.places.draft import geom, interiors, io, lights, seating
from tools.places.seat import Ground, seat_all

ANY = None
# what each stage owns: {file pattern: the fields of a standing row it may change (ANY: the whole row), and whether
# it may add or remove rows, and optionally the one `by` of land rows it may touch}
OWNS: dict[str, dict[str, tuple]] = {
    "fit": {"spaces/exterior/refs.jsonl": ({"pos", "rot", "cluster"}, True), "ledger.jsonl": (ANY, False)},
    "pieces": {"spaces/*/refs.jsonl": ({"base", "pos", "rot", "align", "seat", "linked"}, True), "spaces/*/space.json": (ANY, True),
               "ledger.jsonl": (ANY, True)},
    "ground": {"land.jsonl": (ANY, True, "ground")},
    "seating": {"spaces/exterior/refs.jsonl": ({"seat", "pos"}, False)},
    "clearance": {"clear.jsonl": (ANY, True)},
    "streets": {"spaces/*/refs.jsonl": (ANY, True), "spaces/*/space.json": (ANY, True), "paths.jsonl": (ANY, True),
                "people.jsonl": (ANY, True), "clear.jsonl": (ANY, True), "ledger.jsonl": (ANY, True),
                "place.json": (ANY, True)},
    "people": {"people.jsonl": ({"name", "base_from", "services", "work", "routine", "household", "identity"}, True)},
    "lights": {"spaces/*/refs.jsonl": (ANY, True), "place.json": ({"lights"}, False), "ledger.jsonl": (ANY, False)},
    "stations": {"spaces/*/refs.jsonl": (ANY, True), "people.jsonl": ({"work", "routine"}, False),
                 "place.json": ({"stations"}, False)},
    "jail": {"spaces/*/refs.jsonl": (ANY, True), "place.json": ({"factions"}, False)},
    "primitives": {"spaces/exterior/refs.jsonl": ({"primitive", "pos", "rot", "seat", "cluster"}, True), "spaces/*/refs.jsonl": (ANY, True),
                   "ledger.jsonl": (ANY, True)},
    "hang": {"spaces/exterior/refs.jsonl": (ANY, True), "place.json": ({"hang"}, False)},
    "sap": {"spaces/exterior/refs.jsonl": (ANY, True), "place.json": ({"sap"}, False), "land.jsonl": (ANY, True)},
    "bare": {"paint.jsonl": (ANY, True)},
    "add": {"spaces/*/refs.jsonl": (ANY, True), "spaces/*/space.json": (ANY, True), "paths.jsonl": (ANY, True),
            "place.json": ({"draft"}, False)},
    "names": {"spaces/*/space.json": ({"name"}, False)},
    "quests": {"quests.jsonl": (ANY, True)},
}
STAGES = tuple(OWNS)
BUILT = "formids.json"      # the build's own file in the place folder: no stage's, and no stage is judged by it


class StageError(RuntimeError):
    pass


# --- the standing files ---
class Standing:
    def __init__(self, place_id: str, places: Path = io.PLACES, bundles: Path = io.BUNDLES):
        self.place_id, self.pdir, self.bundles = place_id, places / place_id, bundles
        self.files = edits.load_place(self.pdir)
        self.place = self.files["place"]
        self.src = io.load(f"src.{self.place['source_id']}", bundles)
        self.grd = io.load(f"ground.{place_id}", bundles)
        self.bases = io.place_bases(self.src, self.grd, self.place)
        self.G = Ground.load(self.grd.path)
        self.G.apply_patches(self.files["land"])
        self.S = self.src.ground
        self.ext: list[dict] = self.files["spaces"]["exterior"]["refs"]
        # a piece a hand placed from the whole pool (look place, the studio) is known to every stage by its catalogue
        # row, in every space (a cooking pot is the place's cooking pot)
        placed = {r["base"] for sp in self.files["spaces"].values() for r in sp.get("refs") or [] if r.get("base")}
        self.bases.update(io.catalogue_bases(placed - set(self.bases)))
        lp = self.pdir / "ledger.jsonl"
        self.ledger = io.read_jsonl(lp) if lp.exists() else []
        self.src_ext = [r for r in self.src.exterior.refs]
        self.by_src = {r["id"]: r for r in self.src_ext}
        self.bound = lights.fixtures(self.src_ext, self.bases)
        self._clusters = None

    @property
    def clusters(self):
        if self._clusters is None:
            from tools.places.draft.cluster import decompose
            self._clusters = decompose(self.src_ext, self.bases, self.S)
        return self._clusters

    def turn(self, cid) -> float:
        from tools.places.draft.lights import turn_of
        return turn_of(self.place)(cid)

    def ours(self) -> dict[str, dict]:
        return {r["src"]: r for r in self.ext if r.get("src")}

    def led(self) -> dict[str, dict]:
        return {lr["src"]: lr for lr in self.ledger if lr.get("space") == "exterior" and "copy" not in lr}

    def stand(self, r: dict, cid: str) -> tuple[float, float, list[float]]:
        """Where source ref r stands in cluster cid as that cluster stands now: at its source offset, turned with the
        cluster, from the cluster's nearest piece that stands as the fit put it."""
        turn = self.turn(cid)
        nudged = {lr["src"] for lr in self.ledger if lr.get("space") == "exterior" and lr.get("nudge")}
        cand = [o for o in self.ext if o.get("cluster") == cid and o.get("src") in self.by_src and o["src"] != r["id"]
                and not o.get("align") and o["src"] not in nudged and o["src"] not in self.bound]
        if not cand:
            raise StageError(f"cluster {cid} has no standing piece to place {r['id']} by")
        a = min(cand, key=lambda o: (math.dist(self.by_src[o["src"]]["pos"][:2], r["pos"][:2]), o["id"]))
        ox, oy = lights.offset(r, self.by_src[a["src"]], turn)
        return round(a["pos"][0] + ox, 2), round(a["pos"][1] + oy, 2), geom.Xf((0, 0), (0, 0), turn).rot3(r.get("rot"))

    def seat_rule(self, r: dict, cid: str, ours: dict[str, dict]) -> dict:
        """Source ref r's seat rule as the draft gives it, naming our rows."""
        if r["id"] in self.bound and self.bound[r["id"]] in ours:
            f = self.by_src[self.bound[r["id"]]]
            return {**lights.seat(r, f), "on": ours[f["id"]]["id"]}
        members = next((c.members for c in self.clusters[0] if c.id == cid), [])
        s = seating.infer(r, [self.by_src[i] for i in members], self.bases, self.S, False)
        if s.get("mode") == "on":
            if s["on"] in ours:
                s["on"] = ours[s["on"]]["id"]
            else:
                s = seating.floor_gone(r, self.by_src.get(s["on"]), self.bases, self.S)
        return s

    def write(self) -> None:
        edits.write_place(self.pdir, self.files, keep_same=True)   # a file whose rows a stage left keeps its bytes
        if self.ledger or (self.pdir / "ledger.jsonl").exists():
            io.write_jsonl(self.pdir / "ledger.jsonl", sorted(self.ledger, key=lambda r: (r["space"], r["src"])))


def reseat(rows: list[dict], G) -> None:
    """Every row seated again (seat_all); a row whose height moves by less than its files' rounding keeps the height
    it stands at, so a stage that changed nothing under it leaves it byte for byte."""
    was = {id(r): list(r["pos"]) for r in rows if r.get("pos")}
    seat_all(rows, G)
    for r in rows:
        w = was.get(id(r))
        if w is not None and r.get("pos") and r["pos"][:2] == w[:2] and abs(r["pos"][2] - w[2]) < 0.05:
            r["pos"] = w


# --- the stages ---
def fit(st: Standing, log=print) -> None:
    _, of, _ = st.clusters
    ours, led = st.ours(), st.led()
    for row in [r for r in st.ext if r.get("src") in st.bound and st.bound[r["src"]] not in ours]:
        from tools.places.draft.run import lights_out
        st.ext.remove(row)
        lr = led.get(row["src"])
        if lr is not None:
            lr.update({"status": "dropped", "why": lights_out(st.bound[row["src"]])})
            lr.pop("as", None)
    for row in st.ext:
        sid = row.get("src")
        if sid not in of or row.get("cluster") == of[sid] or row.get("primitive"):
            continue  # a collision box travels with its piece (`primitives`)
        r = st.by_src[sid]
        if sid in st.bound:
            row["rot"] = geom.Xf((0, 0), (0, 0), st.turn(of[sid])).rot3(r.get("rot"))
        else:
            x, y, rot = st.stand(r, of[sid])
            row["pos"][0], row["pos"][1], row["rot"] = x, y, rot
        log(f"draft fit {st.place_id}: {row['id']} ({row.get('kind')}) from cluster {row.get('cluster')} to {of[sid]}")
        row["cluster"] = of[sid]
        if sid in led and "cluster" in led[sid]:
            led[sid]["cluster"] = of[sid]
    lights.follow(st.ext, st.by_src, st.bound, st.turn)
    reseat(st.ext, st.G)


def pieces(st: Standing, log=print) -> None:
    from tools.places.draft.run import replace_piece, src_outside
    dec = st.place.get("draft") or {}
    refused: list[str] = []
    replace = io.replacements(dec, st.bases, refused)
    for m in refused:
        log(f"draft pieces {st.place_id}: {m}")
    drop = dict(dec.get("drop") or {})
    cls, of, _ = st.clusters
    from tools.places.draft.run import place_record
    rec, gives = place_record(st.place_id)
    for did, why in interiors.unused_rooms(st.src, [r for r in st.src_ext if r.get("kind") == "door"],
                                           interiors.record_text(st.place_id, rec, gives)).items():
        for sid in interiors.mouth(st.by_src[did], cls, of, st.by_src):
            drop.setdefault(sid, why)
    from tools.places.draft import promised
    for sid, why in promised.drops(st.src_ext, st.bases, promised.record(st.place_id), dec.get("add")).items():
        drop.setdefault(sid, why)
    ours, led = st.ours(), st.led()
    # a piece dropped by this step's old verdict and no longer dropped comes back; one newly dropped goes
    for sid, lr in sorted(led.items()):
        r = st.by_src.get(sid)
        if r is None:
            continue
        if lr["status"] == "dropped" and sid not in drop and sid in of and (
                str(lr.get("why", "")).startswith("Nordic base") or lr.get("by") == "draft.drop"):
            x, y, rot = st.stand(r, of[sid])
            row = {"id": io.mint(st.place_id, "exterior", sid), "base": r["base"], "kind": r.get("kind"),
                   "pos": [x, y, r["pos"][2]], "rot": rot, "scale": r.get("scale", 1.0), "layer": "place",
                   "flags": r.get("flags") or [], "src": sid, "seat": {"mode": "free"}, "cluster": of[sid]}
            for k in io.CARRIED_KEYS:
                if r.get(k) is not None:
                    row[k] = r[k]
            if row.get("linked"):    # a link leads only to a thing the place carries
                row["linked"] = [{**lk, "ref": ours[lk["ref"]]["id"]} for lk in row["linked"] if lk.get("ref") in ours]
                if not row["linked"]:
                    row.pop("linked")
            st.ext.append(row)
            ours[sid] = row
            row["seat"] = st.seat_rule(r, of[sid], ours)
            lr.pop("why", None)
            lr.pop("by", None)
            lr.update({"status": "placed", "as": row["id"], "cluster": of[sid]})
            log(f"draft pieces {st.place_id}: {sid} ({(st.bases.get(r['base']) or {}).get('edid')}) is placed again")
        elif sid in drop and sid in ours:
            st.ext.remove(ours.pop(sid))
            lr.update({"status": "dropped", "why": drop[sid], "by": "draft.drop"})
            lr.pop("as", None)
            lr.pop("base", None)
    # every standing piece on the base the step gives it
    for sid, row in sorted(ours.items()):
        r = st.by_src.get(sid)
        if r is None or r.get("kind") == "actor":
            continue
        rep = replace.get(r["base"])
        want = rep["base"] if rep else r["base"]
        if row["base"] == want:
            continue
        cid = row.get("cluster") or of.get(sid)
        was = row["base"]
        x, y, rot = st.stand(r, cid)
        row.pop("align", None)
        row["base"], row["pos"], row["rot"] = r["base"], [x, y, row["pos"][2]], rot
        row["seat"] = st.seat_rule(r, cid, ours)
        if rep:
            xf_turn, at = st.turn(cid), (x, y)

            def outside(r=r, at=at, turn=xf_turn):
                o = src_outside(st.src, r)
                c, s = math.cos(turn), math.sin(turn)
                dx, dy = o[0] - r["pos"][0], o[1] - r["pos"][1]
                return at[0] + dx * c + dy * s, at[1] - dx * s + dy * c
            replace_piece(row, r, rep, st.bases, outside)
        lr = led.get(sid)
        if lr is not None:
            lr.pop("base", None)
            if rep:
                lr.update({"status": "replaced", "base": rep["base"]})
            elif lr["status"] == "replaced":
                lr["status"] = "placed"
        log(f"draft pieces {st.place_id}: {row['id']} ({row.get('kind')}) {was} -> {row['base']}")
    # the copied rooms: each override on the base the step gives it; a room's piece once removed stands again
    for sid, sp in sorted(st.files["spaces"].items()):
        info = sp.get("space") or {}
        if sid == "exterior" or not info.get("copy_of") or info.get("added"):   # an added room is the add stage's
            continue
        src_sp = st.src.spaces.get(info["copy_of"].split("/", 1)[1])
        by_id ={r["id"]: r for r in (src_sp.refs if src_sp else [])}
        keep = []
        for row in sp["refs"]:
            r = by_id.get(row.get("src"))
            if r is None:
                keep.append(row)
                continue
            rep = replace.get(r["base"])
            door = interiors.door_target(r)
            if row.get("removed"):
                other = any(lr.get("src") == r["id"] and lr.get("copy") == sid and lr.get("status") == "dropped"
                            and lr.get("by") != "draft.drop" and not str(lr.get("why", "")).startswith("Nordic base")
                            for lr in st.ledger)
                if door or other or interiors.nowhere(r):   # another room's way out, a door to nowhere, or
                    # another stage's verdict: not this step's
                    keep.append(row)
                else:
                    log(f"draft pieces {st.place_id}: {sid}/{r['id']} stands again")
                    _unledger(st, r["id"], sid)
                continue
            want = rep["base"] if rep else r["base"]
            if row.get("base") == want:
                keep.append(row)
                continue
            log(f"draft pieces {st.place_id}: {sid}/{r['id']} {row.get('base')} -> {want}")
            row.pop("align", None)
            row.update({"base": r["base"], "pos": list(r["pos"]), "rot": list(r.get("rot") or [0, 0, 0])})
            if rep:
                row.update(interiors.swap(r, st.bases, rep))
            else:
                _unledger(st, r["id"], sid)
            if rep or door:         # a door's row carries its pairing: kept, on the source's own piece
                keep.append(row)
        # a source piece of the room with no row yet: on the step's base, or removed when `draft.drop` names it
        have = {row.get("src") for row in keep}
        kept_ids = interiors.kept(info["copy_of"], info.get("room"), info.get("cut"))
        for r in sorted(by_id.values(), key=lambda r: r["id"]):
            if r["id"] in have or r.get("kind") == "actor" or (kept_ids is not None and r["id"] not in kept_ids):
                continue
            rid = io.mint(st.place_id, sid, r["id"])
            if r["id"] in drop:
                keep.append({"id": rid, "src": r["id"], "removed": True})
                st.ledger.append({"src": r["id"], "space": info["copy_of"].split("/", 1)[1],
                                  "copy": sid, "status": "dropped", "why": drop[r["id"]], "by": "draft.drop"})
                log(f"draft pieces {st.place_id}: {sid}/{r['id']} dropped")
            elif replace.get(r["base"]) and not interiors.door_target(r):
                keep.append({**r, **interiors.swap(r, st.bases, replace[r["base"]]), "id": rid, "src": r["id"],
                             "seat": {"mode": "free"}})
                log(f"draft pieces {st.place_id}: {sid}/{r['id']} {r['base']} -> {replace[r['base']]['base']}")
        sp["refs"] = keep
    # a carried room whose way in is gone goes with it, and the rooms behind it (an added room, by a row or by hand,
    # is never this stage's: its door may be still to come)
    ext_ids = {r["id"] for r in st.ext}
    while True:
        gone = [sid for sid, sp in st.files["spaces"].items() if sid != "exterior"
                and not (sp.get("space") or {}).get("added")
                and ((sp.get("space") or {}).get("parent") == "exterior" and (sp.get("space") or {}).get("door_from") not in ext_ids
                     or ((sp.get("space") or {}).get("parent") not in (None, "exterior")
                         and (sp.get("space") or {}).get("parent") not in st.files["spaces"]))]
        if not gone:
            break
        for sid in gone:
            info = st.files["spaces"].pop(sid).get("space") or {}
            src_sp = (info.get("copy_of") or "/").split("/", 1)[1]
            why = next((drop[k] for k in drop if (st.by_src.get(k) or {}).get("door", {}) and
                        interiors.door_target(st.by_src[k]) == src_sp), "its way in is gone")
            ours = [lr for lr in st.ledger if lr.get("space") == src_sp or lr.get("copy") == sid]
            # every source ref of the room stays accounted: dropped with it
            st.ledger = [lr for lr in st.ledger if lr not in ours] + [
                {"src": s, "space": src_sp, "status": "dropped", "why": why, "by": "draft.drop"}
                for s in sorted({lr["src"] for lr in ours} | {"*"})]
            log(f"draft pieces {st.place_id}: room {sid} taken out: {why}")
    # a link leads only to a thing the place carries: a link to a piece taken out goes with it
    ext_ids = {r["id"] for r in st.ext}
    for row in st.ext:
        if row.get("linked"):
            row["linked"] = [lk for lk in row["linked"] if lk.get("ref") in ext_ids]
            if not row["linked"]:
                row.pop("linked")
    reseat(st.ext, st.G)


def _unledger(st: Standing, src_id: str, copy_id: str) -> None:
    st.ledger[:] = [lr for lr in st.ledger if not (lr.get("src") == src_id and lr.get("copy") == copy_id)]


def seating_stage(st: Standing, log=print) -> None:
    from tools.places.draft import walk
    _, of, _ = st.clusters
    ours = st.ours()
    for sid, row in sorted(ours.items()):
        r = st.by_src.get(sid)
        if r is None or sid not in of or row.get("base") != r.get("base") or row.get("primitive"):
            continue    # a replaced piece keeps the seat its replacement was given; a collision box, its piece's
        rule = st.seat_rule(r, row.get("cluster") or of[sid], ours)
        if rule != row.get("seat"):
            row["seat"] = rule
    seating.levels(st.ext, st.by_src, st.bases, st.G)
    walk.flush_steps(st.ext, st.bases, log=lambda *_: None)
    was = {r["id"]: r["pos"][2] for r in st.ext}
    reseat(st.ext, st.G)
    seating.carry(st.ext, was)      # a row a hand placed is put back after the stage (hands.py `keep_placed`)


CLEAR_TOL = 64.0    # units: a clear row clears the world's ref of its base nearest it within this (build.CLEAR_TOL)


def standing(row: dict, by_base: dict[str, list]) -> bool:
    """Whether the world still places the plant a clear row names: a ref of its base within CLEAR_TOL of it
    (`by_base`: the world's refs' positions by base)."""
    x, y = row["pos"][0], row["pos"][1]
    return any(math.hypot(p[0] - x, p[1] - y) <= CLEAR_TOL for p in by_base.get(row["base"], ()))


def sightline(row: dict) -> bool:
    """A clear row that keeps a line of sight open (its reason says so): re-opened by its line after a world run
    (refresh.reopen_sightlines), never by its spot."""
    why = str(row.get("why") or "").lower()
    return why.startswith("sightline") or "in the line from" in why or "standing in the line" in why


def refill(row: dict, world: list[dict], bases: dict, cleared: set) -> list[dict]:
    """The rows that clear again the spot a hand clear row kept clear, its plant gone: each world thing now within the
    old plant's reach of its place (their footprints touching), by the row's own hand and reason."""
    from tools.places.draft.cluster import VEG
    reach = geom.radius({"base": row["base"], "pos": row["pos"]}, bases)
    out = []
    for w in world:
        if w.get("id") in cleared or "pos" not in w or (w.get("kind") not in VEG and w.get("base") != row["base"]):
            continue
        if math.dist(w["pos"][:2], row["pos"][:2]) <= reach + geom.radius(w, bases):
            out.append({"base": w["base"], "pos": list(w["pos"]), "by": row.get("by"), "ref": w.get("id"),
                        "why": f"{row.get('why') or 'a hand edit'} (its plant placed again by the world: this one now "
                               f"stands in the spot)"})
    return out


# a kit-built place has no source to measure how far its maker kept the world's plants: the kit staged its pieces on
# its own ground, so the world's plants are cleared where they stand inside a kit piece's footprint or in a doorway
KIT_MEASURE = {k: {"building": 0.0, "door": 0.0, "street": -1.0, "samples": 0} for k in ("tree", "low")}


def measure_of(place: dict) -> dict | None:
    """The place's clearance measure: its source's (place.json `clearance`), a kit place's KIT_MEASURE."""
    return place.get("clearance") or (KIT_MEASURE if place.get("kind") == "kit" else None)


def clearance(st: Standing, log=print) -> None:
    from tools.places.draft import clear as clearmod
    from tools.places.draft.cluster import VEG
    measure = measure_of(st.place)
    if not measure:
        raise StageError("place.json holds no clearance measure: the whole draft measures it from the source")
    world = [r for r in (st.grd.exterior.refs if st.grd.exterior else []) if r.get("layer", "world") == "world"]
    doors = [tuple(r["door"]["arrival"][:2]) for r in st.ext if (r.get("door") or {}).get("arrival")]
    doors += [tuple(p["points"][k][:2]) for p in st.files["paths"] for k in (0, -1) if p.get("points")]
    paths = st.files["paths"] + road_ways(st)   # the road in is kept clear like a street
    buildings = [r for r in st.ext if r.get("kind") == "building"]
    feet = [r for r in st.ext if geom.foot(r, st.bases) and (r.get("kind") not in VEG or r.get("kind") in geom.SOLID_KINDS)]
    rows = clearmod.apply(world, measure, buildings, st.bases, paths, doors, feet)
    got = {r.get("ref") for r in rows}
    rows += clearmod.along(world, measure, [p for p in paths if "re-laid" in str(p.get("laid"))], got)
    rows += clearmod.squares(world, (st.place.get("draft") or {}).get("squares") or [], {r.get("ref") for r in rows})
    from tools.places.draft import bodies
    solid = bodies.load(st.bases)
    if solid is None:
        log(f"draft clearance {st.place_id}: no world land is built here: the world's things are cleared by their roots alone")
    else:
        rows += clearmod.across(world, {r.get("ref") for r in rows}, paths, doors, solid)
    from tools.places.draft import doorplants
    rows += doorplants.clear_rows(st.ext, world, {r.get("ref") for r in rows}, st.bases)
    # a plant already cleared keeps its row as it stands (the reason first given); the stage owns which plants go.
    # A row is that plant's only while the world still has it there: a re-scattered world reuses its refs' ids
    was = {r.get("ref"): r for r in st.files["clear"] if r.get("by") == "draft"}

    def kept(r: dict) -> dict:
        o = was.get(r.get("ref"))
        same = o is not None and o.get("base") == r.get("base") and math.dist(o["pos"], r["pos"]) <= 1.0
        return o if same else r
    # a plant any other row already clears (the owner's, an agent's hand edit, another step's draft row such as the
    # ways check's off the world's road) is kept and not cleared a second time
    held = [r for r in st.files["clear"] if r.get("by") != "draft" or r.get("why") not in clearmod.STAGE_WHYS]
    # a row that clears a plant the world no longer places (plants placed again) clears nothing and is let go; the
    # owner's rows stay his
    by_base: dict[str, list] = {}
    for w in world:
        if "pos" in w:
            by_base.setdefault(w.get("base"), []).append(w["pos"])
    gone = [r for r in held if r.get("by") != "owner" and not standing(r, by_base)]
    held = [r for r in held if r not in gone]
    # a hand row keeps a spot clear (a sightline, a view, a doorway): its plant gone, it clears whatever the world now
    # places in that spot, for the same reason; a draft row of another step is that step's to make again
    refs = {r.get("ref") for r in held if r.get("ref")} | {r.get("ref") for r in rows}
    for r in gone:
        again = refill(r, world, st.bases, refs) if r.get("by") != "draft" and not sightline(r) else []
        refs |= {a["ref"] for a in again}
        held += again
        log(f"draft clearance {st.place_id}: let go: the world no longer places {r['base']} at "
            f"{r['pos'][0]:.0f},{r['pos'][1]:.0f} ({r.get('by')}: {r.get('why') or 'a hand edit'})"
            + (f"; its spot cleared again of {len(again)} the world placed there: "
               + ", ".join(f"{a['base']} at {a['pos'][0]:.0f},{a['pos'][1]:.0f}" for a in again) if again else ""))
    refs = {r.get("ref") for r in held if r.get("ref")}

    def cleared(r: dict) -> bool:
        return r.get("ref") in refs or any(h["base"] == r["base"] and math.dist(h["pos"], r["pos"]) <= 1.0 for h in held)
    st.files["clear"] = held + [kept(r) for r in rows if not cleared(r)]


ROAD_WIDTH = 256.0     # a road's way in, kept clear as wide as a town's road street (approach.STREET_W)
ROAD_JOIN = 60 * 70.0  # the road in runs on to the place's nearest street when one is this near its threshold


def road_ways(st: Standing) -> list[dict]:
    """A place's road ways in (approaches.json, `kind: road`) as lines the clearance keeps clear: the way's route (from
    300 m out, when designed) to its threshold, then on to the nearest point of the place's own streets."""
    f = st.pdir / "approaches.json"
    if not f.exists():
        return []
    out = []
    for w in json.loads(f.read_text(encoding="utf-8")).get("ways") or []:
        if w.get("kind") != "road" or not w.get("threshold"):
            continue
        t = [float(v) for v in w["threshold"][:2]]
        pts = [[float(q[0]), float(q[1])] for q in w.get("route") or [] if isinstance(q, (list, tuple))] + [t]
        near = min((q[:2] for p in st.files["paths"] for q in p.get("points") or []),
                   key=lambda q: math.dist(q, t), default=None)
        if near is not None and 1.0 < math.dist(near, t) <= ROAD_JOIN:
            pts.append([float(near[0]), float(near[1])])
        if len(pts) >= 2:
            out.append({"id": f"{st.place_id}.way.{w['id']}", "kind": "road", "width": ROAD_WIDTH, "points": pts})
    return out


def streets(place_id: str, places: Path, log=print) -> None:
    from tools.places.draft import walk
    walk.join(place_id, places, log=log, first=False)


def home_beds(st: Standing) -> dict[str, list[str]]:
    """{home space: its bed refs, one per sleeper} of the place's homes: the rooms opening off the exterior that copy
    a house cell the place uses for more than one home (the whole draft's houses: one family to a roof)."""
    rooms = {sid: sp.get("space") or {} for sid, sp in st.files["spaces"].items() if sid != "exterior"}
    uses: dict[str, int] = {}
    for info in rooms.values():
        uses[info.get("copy_of")] = uses.get(info.get("copy_of"), 0) + 1
    out: dict[str, list[str]] = {}
    for sid, info in sorted(rooms.items()):
        if info.get("parent") != "exterior" or uses.get(info.get("copy_of"), 0) < 2:
            continue
        sp = io.copied_space(info["copy_of"], st.src, st.src.path.parent)
        if sp is None:
            continue
        known = {**io.catalogue_bases({r["base"] for r in sp.refs} - set(st.bases)), **st.bases}
        for b in interiors.beds_in(sp.refs, known, info.get("room"), info["copy_of"], info.get("cut")):
            out.setdefault(sid, []).extend([b["ref"]] * b["sleeps"])
    return out


def days_guard(st: Standing, set_: dict, inside) -> None:
    """The day and evening stops the people stage wrote stand in the place's footprint and no nearer a hostile of
    the place's quests than the spacing rule (tools/places/spacing.py); else the stage fails."""
    from tools.places import quest_spots, spacing
    from tools.places.draft import people
    _, _, where = people.footprint(st.place, st.ext)
    kind = spacing.place_kind(st.place_id)
    need = spacing.HOSTILE_M.get(kind, spacing.DEFAULT_M) * spacing.M
    pl = spacing.placements(quest_spots.records())
    hostiles = [q["pos"][:2] for q in st.files.get("quests") or []
                if (q.get("space") or "exterior") == "exterior" and q.get("pos")
                and (pl.get((q.get("quest"), q.get("ref"))) or {}).get("hostile")
                and (pl.get((q.get("quest"), q.get("ref"))) or {}).get("enabled") is not False]
    bad = []
    for p in st.files["people"]:
        if p["id"] not in set_:
            continue
        day, evening = set_[p["id"]]
        last = max(p.get("routine") or [], key=lambda s: s["start"])
        wrote = [s for s in p.get("routine") or [] if s.get("kind") == "wander" and s.get("start") == 8 and day]
        for s_ in wrote + ([last] if evening else []):
            if not inside(s_.get("at")):
                bad.append(f"{p['id']} {s_['start']}:00 stands outside the place's footprint")
            q = where(s_.get("at"))
            if q and any(math.dist(q, h) < need for h in hostiles):
                bad.append(f"{p['id']} {s_['start']}:00 stands within {need / spacing.M:.0f} m of a hostile")
    if bad:
        raise StageError(f"draft people {st.place_id}: " + "; ".join(bad[:8]))


def room_refs(st: Standing, sid: str) -> list[dict]:
    """A copied room's pieces as they stand: the source cell's, with the place's own rows over them (a row of ours
    names the source piece it replaces by `src`; `removed` takes it out), and the pieces the place added."""
    sp = st.files["spaces"].get(sid) or {}
    src = io.copied_space((sp.get("space") or {}).get("copy_of") or "", st.src, st.bundles)
    own = {r.get("src") or r["id"]: r for r in sp.get("refs") or []}
    out = []
    for r in (src.refs if src else []):
        o = own.pop(r["id"], None)
        out.append({**r, **(o or {})})
    out += list(own.values())
    return [r for r in out if not r.get("removed")]


def hearths(st: Standing) -> list[str]:
    """The place's hearths for the evening: every room an innkeeper works in, then place.json `draft.hearths`."""
    out = []
    for p in st.files["people"]:
        sp = (p.get("work") or {}).get("space")
        if p.get("role") == "innkeeper" and sp not in (None, "exterior") and sp not in out:
            out.append(sp)
    for sp in (st.place.get("draft") or {}).get("hearths") or []:
        if sp not in out:
            out.append(sp)
    return out


def venues(st: Standing) -> dict[str, dict]:
    """{space: what it holds} for every hearth that reads as one (`venue`)."""
    return {sp: h for sp in hearths(st) for h in [venue(st, sp)] if h}


def door_spots(st: Standing):
    """space -> (x, y) of the outside side of its way in (the exterior door leading into it), or None."""
    at = {}
    for r in st.ext:
        to = (r.get("door") or {}).get("to_space")
        if to and to != "exterior" and r.get("pos") and not r.get("removed"):
            at.setdefault(to, (float(r["pos"][0]), float(r["pos"][1])))
    return lambda sp: at.get(sp)


def venue(st: Standing, inn: str | None = None) -> dict | None:
    """What the place's inn or lodge (or the hearth `inn`) holds (`people.venue_holds`), counted round its way in;
    None with no venue."""
    from tools.places.draft import people
    if inn is None:
        inn = next(iter(hearths(st)), None)
    if inn is None:
        return None
    refs = room_refs(st, inn)
    door = next((r["pos"] for r in refs if (r.get("door") or {}).get("to_space") == "exterior" and r.get("pos")), None)
    bases = dict(st.bases)
    bases.update(io.catalogue_bases({r["base"] for r in refs if r.get("base")} - set(bases)))
    holds = people.venue_holds(refs, bases, door)
    if not holds["seats"] + holds["idles"]:
        return None      # nothing read as a seat or a spot (pieces with no known base): not measured, so no cap
    return {"space": inn, **holds}


def given_back(st: Standing, start: dict[str, dict]) -> set[str]:
    """The people whose rows a hand holds and this stage has changed in more than their day: the hands give each back
    whole as the hand left it (hands.keep_placed, rest_moved), so the rest plan counts them where they lie now."""
    from tools.places import hands
    held = {k for (rel, k) in hands.placed(st.pdir) if rel == "people.jsonl"}

    def rest_of(r):
        return {k: v for k, v in r.items() if k != "routine"}
    return {p["id"] for p in st.files["people"]
            if p["id"] in held and p["id"] in start and rest_of(p) != rest_of(start[p["id"]])}


def people_stage(st: Standing, log=print) -> None:
    from tools.places import identities
    from tools.places.draft import people
    from tools.places.draft.run import place_record
    who = identities.read(st.place_id, st.pdir.parent)
    start = {p["id"]: json.loads(json.dumps(p)) for p in st.files["people"]}   # the rows as the stage found them
    hist = next(iter(((st.place.get("stations") or {}).get("found") or {}).get("shrine") or []), None)
    gives = place_record(st.place_id)[1]
    routes = people.routes_of(st.place_id)
    changed = people.refresh_services(st.files["people"], gives, routes)
    if changed:
        log(f"draft people {st.place_id}: services re-read from the record for {', '.join(changed)}")
    dec = st.place.get("draft") or {}
    keep_free = set(dec.get("free_beds") or []) | {((st.place.get("stations") or {}).get("rent_bed") or {}).get("ref")}
    homed = people.fill_homes(st.place_id, st.files["people"], home_beds(st),
                              place_record(st.place_id)[0].get("population"), keep_free)
    if homed:
        log(f"draft people {st.place_id}: {len(homed)} residents in the homes' free beds")
    gone, added, short = people.fill_to_record(st.place_id, st.files["people"], st.ext, st.bases,
                                               place_record(st.place_id)[0].get("population"), dec.get("guards"),
                                               keep_free, {i for i, r in who.items() if r.get("cast")})
    if gone or added:
        log(f"draft people {st.place_id}: {len(gone)} taken out (draft.guards, or past the record's population), "
            f"{len(added)} residents in the open beds, to the record's population")
    if short:
        log(f"draft people {st.place_id}: {short} people short of a bed: add beds (draft.add) and run add, then people")
    pool, npcs, _ = people.base_pool(st.src, dec, lambda sid: io.load(f"src.{sid}", st.src.path.parent))
    rebased = people.rebase(st.files["people"], st.src.npcs, pool, npcs, who)
    if rebased:
        log(f"draft people {st.place_id}: a person's base given for {', '.join(rebased)}")
    people.give_to_residents(st.files["people"], gives, who, hist, routes)
    moved = people.stop_spots(st.files["people"], people.spots_of(st.place_id, st.place))
    if moved:
        log(f"draft people {st.place_id}: works at the stop's own spot: {', '.join(moved)}")
    moved = people.work_at(st.files["people"], people.work_spots(st.place_id, st.place))
    if moved:
        log(f"draft people {st.place_id}: works where a placed thing names them: {', '.join(moved)}")
    from tools.places import hands             # a day a hand set is a hand-set day: only its bedtime may move
    held = {k for (rel, k), h in hands.placed(st.pdir).items()
            if rel == "people.jsonl" and (h["fields"] is None or "routine" in h["fields"])}
    lent = [p for p in st.files["people"] if p["id"] in held and not p.get("routine_hand")]
    for p in lent:
        p["routine_hand"] = True
    moved = people.work_stops([p for p in st.files["people"] if p not in lent])
    if moved:
        log(f"draft people {st.place_id}: the work hours at the work stop for {', '.join(moved)}")
    spots, inside = people.public_spots(st.place, st.ext)
    kind = place_record(st.place_id)[0].get("place_kind_id")
    holds = venues(st)
    ages = {i: r.get("age_band") for i, r in who.items() if r.get("age_band")}
    got = people.days(st.files["people"], kind, spots=spots, inside=inside, holds=holds, hearths=hearths(st),
                      where=door_spots(st), ages=ages)
    log(f"draft people {st.place_id}: the day and the late evening by the kind of place ({kind}): "
        f"{len(got['set'])} set, {len(got['hand'])} kept as hand-set (routine_hand), {len(got['left'])} with no "
        f"wander to set; outdoors at {len(spots)} public spots; indoors at 13:00 {got['shares']['13']:.0%} "
        f"(measure {got['shares']['measure13']:.0%}), at 21:00 {got['shares']['21']:.0%} "
        f"(measure {got['shares']['measure21']:.0%})")
    for v in got.get("venues") or []:
        h = v.get("holds")
        log(f"draft people {st.place_id}: the evening's guests at {v['space']}: {v['guests']} of the kind's share "
            f"{v['wanted']}" + (f" (it takes {v['cap']}: {h['seats']} seats and {h['idles']} standing spots, half of "
                                f"them, less its {v['staff']} own people)" if h else ""))
    days_guard(st, got["set"], inside)
    from tools.places import life                # each a day of their own and a spot of their own (rules 31, 32, 34)
    retimed = people.stagger(st.files["people"], ages, kept=given_back(st, start))
    P = {"place": st.place, "folk": st.files["people"], "bases": st.bases,
         "refs": [dict(r, space=r.get("space") or "exterior") for r in st.ext]}
    moved = people.spread(st.files["people"], life.spots(P))
    for p in lent:
        p.pop("routine_hand", None)
    log(f"draft people {st.place_id}: own hours for {len(retimed)}, a spot of their own for {len(moved)}")
    bad = people.venue_faults(st.files["people"], holds)
    if bad:
        raise SystemExit("draft people " + st.place_id + ": " + "; ".join(bad))
    people.apply_identities(st.files["people"], who)


def lights_stage(st: Standing, log=print) -> None:
    rec = st.place.get("lights") or {}
    led = st.led()
    for row in lights.orphans(st.ext, st.bound):
        from tools.places.draft.run import lights_out
        st.ext.remove(row)
        lr = led.get(row["src"])
        if lr is not None:
            lr.update({"status": "dropped", "why": lights_out(st.bound[row["src"]])})
            lr.pop("as", None)
        log(f"draft lights {st.place_id}: {row['id']} dropped, its fixture {st.bound[row['src']]} is left out")
    want = lights.station_lights(st.place_id, st.ext, st.place.get("stations"), {a["id"] for a in rec.get("added") or []})
    have = {r["id"]: r for r in st.ext}
    for old in rec.get("added") or []:
        if old["id"] in have and old["id"] not in {r["id"] for r in want}:
            st.ext.remove(have[old["id"]])
    for r in want:
        if r["id"] in have:
            have[r["id"]].update({k: r[k] for k in ("base", "pos", "seat")})
        else:
            st.ext.append(r)
            log(f"draft lights {st.place_id}: {r['why']} at {[round(v) for v in r['pos']]}")
    for sid, sp in sorted(st.files["spaces"].items()):
        info = sp.get("space") or {}
        src_sp = st.src.spaces.get(info["copy_of"].split("/", 1)[1]) if sid != "exterior" and info.get("copy_of") else None
        if src_sp is None:
            continue
        sp["refs"], back, gone = interiors.own_lights(src_sp.refs, sp["refs"])
        if back or gone:
            log(f"draft lights {st.place_id}: room {sid}: {back + gone} lights back on the source's own base")
    st.place["lights"] = {"added": [{"id": r["id"], "base": r["base"], "on": r["seat"]["on"]} for r in want]}
    st.bases.update({k: b for k, b in lights.light_bases().items() if k in {r["base"] for r in want}})
    reseat(st.ext, st.G)


def outdoor_station(st: Standing, kind: str, found: dict, added: list, folk: list) -> list[str]:
    """The place's own station of `kind` outdoors (its base's editor id, io.STATION_EDID): when one stands, a station
    of that kind this stage added in a room is taken out, and its worker's work, and the work and wander stops of
    their day in that room, move to the outdoor one (a room's station is the last resort: its room may be one only
    the player reaches). Returns the workers moved."""
    import re
    pat = re.compile(io.STATION_EDID[kind], re.I)
    ours = {a["id"] for a in added}
    own = sorted(r["id"] for r in st.ext if r["id"] not in ours and not r.get("removed")
                 and pat.search(str((st.bases.get(r["base"]) or {}).get("edid", ""))))
    gone = [a for a in added if a["station"] == kind and a["space"] != "exterior"]
    if not own or not gone:
        return []
    out = []
    for a in gone:
        sp = st.files["spaces"].get(a["space"])
        if sp is not None:
            sp["refs"][:] = [r for r in sp["refs"] if r["id"] != a["id"]]
        added.remove(a)
        p = next((x for x in folk if x["id"] == a["by"]), None)
        if p is not None and (p.get("work") or {}).get("space") == a["space"]:
            new = {"space": "exterior", "ref": own[0], "radius": 384}
            for s_ in p.get("routine") or []:
                if (s_.get("at") or {}).get("space") == a["space"] and s_.get("kind") in ("work", "wander"):
                    s_["at"] = dict(new) if s_.get("kind") == "work" else {**new, "radius": 1024}
            p["work"] = new
            out.append(p["id"])
    found[kind] = own
    return out


def stations(st: Standing, log=print) -> None:
    from tools.places.draft import people
    from tools.places.draft import run as R
    gives = R.place_record(st.place_id)[1]
    need = sorted({g["give_kind_id"] for g in gives if g["give_kind_id"] in people.STATIONS})
    stn = st.place.setdefault("stations", {})
    every = {r["id"] for sp in st.files["spaces"].values() for r in sp["refs"]}
    found = {k: [i for i in v if i in every] for k, v in (stn.get("found") or {}).items()}
    added = [a for a in stn.get("added") or [] if a["id"] in every]
    mine = {a["id"] for a in added}
    for kind in need:   # a station standing in the place (the source's own, or one placed by hand) is the place's
        kw = io.STATION_KEYWORD.get(kind)
        hand = sorted(r["id"] for sp in st.files["spaces"].values() for r in sp["refs"]
                      if kw and r["id"] not in mine and not r.get("removed")
                      and kw in ((st.bases.get(r.get("base")) or {}).get("keywords") or []))
        if hand:
            found[kind] = hand + [i for i in found.get(kind) or [] if i not in hand and i not in mine]
            for a in [a for a in added if a["station"] == kind]:   # the stage's own copy is no longer needed
                added.remove(a)
                for sp in st.files["spaces"].values():
                    sp["refs"][:] = [r for r in sp["refs"] if r["id"] != a["id"] and r["id"] not in (a.get("set") or ())]
                log(f"draft stations {st.place_id}: {kind} stands in the place ({hand[0]}); the added {a['id']} taken out")
    folk = st.files["people"]
    for kind in need:   # the place's own station outdoors is worked before one added in a room
        moved = outdoor_station(st, kind, found, added, folk)
        if moved:
            log(f"draft stations {st.place_id}: {kind} worked at the place's own {found[kind][0]} outdoors by "
                f"{', '.join(moved)}; the one added in a room taken out")
    import re
    for kind in sorted(need, key=lambda x: (x != "forge", x)):
        if found.get(kind):
            continue
        own = sorted(r["id"] for r in st.ext if not r.get("removed") and r["id"] not in {a["id"] for a in added}
                     and re.search(io.STATION_EDID[kind], str((st.bases.get(r["base"]) or {}).get("edid", "")), re.I)
                     and not re.search(io.STATION_SKIP, str((st.bases.get(r["base"]) or {}).get("edid", ""))))
        if own:          # the place's own station outdoors (the source's, or one a hand placed) is the one worked
            found[kind] = own
            continue
        same = next((o for o in need if o != kind and found.get(o)
                     and io.STATION_KEYWORD.get(o) == io.STATION_KEYWORD.get(kind) and io.STATION_KEYWORD.get(o)), None)
        if same:
            found[kind] = list(found[same])
            continue
        role = people.STATION_OWNER.get(kind)
        owner = next((p for p in folk if p["role"] == role), None) or next((p for p in folk if p["role"] != "guard"), None)
        b = io.station_base(kind)
        if owner is None or b is None:
            continue
        st.bases[b["key"]] = b
        w = owner["work"]
        k = sum(1 for a in added if a["by"] == owner["id"])
        if w.get("space", "exterior") == "exterior":
            c = w.get("pos") or next(r["pos"] for r in st.ext if r["id"] == w.get("ref"))
            row = R.yard_place(st.place_id, kind, b, st.bases, st.ext, st.files["paths"], st.G, c, found, owner, added)
            if row is None:
                continue
            st.ext.append(row)
            space = "exterior"
            fire_set = cook_fire_under(st, row, owner) if kind == "cooking-pot" else []
            if kind == "forge":
                w.pop("pos", None)
                w["ref"] = row["id"]
        else:
            space = w["space"]
            sp = st.files["spaces"][space]
            info = sp["space"]
            src_refs = st.src.spaces[info["copy_of"].split("/", 1)[1]].refs
            beds = interiors.beds_in(src_refs, st.bases, info.get("room"), info["copy_of"], info.get("cut"))
            anchor = {b_["ref"] for b_ in beds} or {info.get("room")}
            pts = [r["pos"] for r in src_refs if r["id"] in anchor] or [src_refs[0]["pos"]]
            into = next(((r.get("door") or {}).get("to_pos") for s2 in st.files["spaces"].values() for r in s2["refs"]
                         if r["id"] == info.get("door_from")), None)
            row = R.room_station(st.place_id, kind, b, st.bases, src_refs, sp["refs"], pts, into, k, owner)
            sp["refs"].append(row)
        added.append({"station": kind, "id": row["id"], "base": b["key"], "space": space, "by": owner["id"],
                      **({"set": fire_set} if space == "exterior" and fire_set else {})})
        found.setdefault(kind, []).append(row["id"])
        log(f"draft stations {st.place_id}: {kind} added in {space} for {owner['id']}")
    dec = st.place.get("draft") or {}
    found["shrine"] = shrine_carrier(st, dec, found.get("shrine") or [], {a["id"] for a in added}, every, log)
    if (dec.get("shrine") or {}).get("base"):
        st.bases.update(io.catalogue_bases({dec["shrine"]["base"]} - set(st.bases)))
        for a in [a for a in added if a["station"] == "shrine"]:
            row = next((r for r in st.ext if r["id"] == a["id"]), None)
            if row and R.shrine_swap(row, dec, st.bases):
                a["base"] = row["base"]
                log(f"draft stations {st.place_id}: shrine {row['id']} stands as {row['base']} (draft.shrine)")
    stn.update({"needed": sorted(set(need) | ({"shrine"} if "shrine" in (stn.get("needed") or []) else set())),
                "found": {**(stn.get("found") or {}), **found}, "added": added,
                "missing": [s for s in need if not found.get(s)]
                + [s for s in (stn.get("missing") or []) if s == "shrine"]})
    if not stn["found"].get("shrine"):
        stn["found"].pop("shrine", None)
    reseat(st.ext, st.G)
    from tools.places.draft import fires
    for f in fires.faults(st.ext, st.bases, st.G):
        log(f"draft stations {st.place_id}: {f}")


def cook_fire_under(st: Standing, pot: dict, owner: dict) -> list[str]:
    """An added cook pot outdoors is laid the Skyrim way where it was put (tools/places/draft/fires.py): on its stand,
    over a small fire in the stand's stones under its bowl, facing as it was given. Returns the ids of the rows laid
    beside the pot."""
    from tools.places.draft import fires
    st.bases.update(io.catalogue_bases({fires.COOK_FLAME, fires.EMBERS, fires.STAND} - set(st.bases)))
    heading = float((pot.get("rot") or [0, 0, 0])[2])
    g = st.G.height(pot["pos"][0], pot["pos"][1])
    rows = fires.cook_fire(st.place_id, owner["id"].split(".")[-1].upper(), pot["pos"],
                           pot["pos"][2] if g is None else g, heading, st.bases, pot["base"])
    put = rows.pop()                                   # the pot on the stand: the station row keeps its own id
    pot["pos"], pot["rot"], pot["seat"] = put["pos"], put["rot"], put["seat"]
    st.ext.extend(rows)
    return [r["id"] for r in rows]




def shrine_carrier(st: Standing, dec: dict, had: list[str], added: set[str], every: set[str], log=print) -> list[str]:
    """The one thing that carries the place's promised shrine blessing (the build makes it the blessing's activator):
    the drafter's choice, `draft.shrine.ref` (a Hist's tap where its minder kneels, the one ref standing in each of the
    tree's living states), else what the place held that is a living Hist or a shrine itself (`run.SHRINE_EDID`; a
    gland growth, its roots or a dead twin is none) or the young Hist this stage added. Returns the ids, one when
    chosen."""
    from tools.places.draft import run as R
    pick = (dec.get("shrine") or {}).get("ref")
    if pick:
        if pick in every:
            if had != [pick]:
                log(f"draft stations {st.place_id}: the shrine blessing is carried by {pick} (draft.shrine.ref)"
                    + (f"; {len(had)} other rows no longer listed as shrines" if had else ""))
            return [pick]
        log(f"draft stations {st.place_id}: draft.shrine.ref {pick} is no ref of the place; the shrine is chosen by rule")
    edid = {r["id"]: str((st.bases.get(r.get("base")) or {}).get("edid", ""))
            for sp in st.files["spaces"].values() for r in sp["refs"]}
    keep = [i for i in had if i in added or R.SHRINE_EDID.search(edid.get(i, ""))]
    gone = [i for i in had if i not in keep]
    if gone:
        log(f"draft stations {st.place_id}: {len(gone)} rows no longer listed as shrines (no Hist or shrine itself): "
            + ", ".join(gone))
    return keep


def jail_stage(st: Standing, log=print) -> None:
    from tools.places.draft import jail
    jail.apply(st, log)


def primitives_stage(st: Standing, log=print) -> None:
    from tools.places.draft import primitives
    primitives.apply(st, log)


def hang_stage(st: Standing, log=print) -> None:
    from tools.places.draft import hang
    hang.apply(st, log)


def sap_stage(st: Standing, log=print) -> None:
    from tools.places.draft import sap
    sap.apply(st, log)


def bare_stage(st: Standing, log=print) -> None:
    from tools.places.draft import bare
    bare.apply(st, log)


def add_stage(st: Standing, log=print) -> None:
    from tools.places.draft import adds
    adds.apply(st, log)


def names_stage(st: Standing, log=print) -> None:
    from tools.places.draft import names
    names.apply(st, log)


def ground_stage(st: Standing, log=print) -> None:
    from tools.places.draft import ground
    ground.apply(st, log)


RUN = {"fit": fit, "ground": ground_stage, "pieces": pieces, "seating": seating_stage, "clearance": clearance, "people": people_stage,
       "lights": lights_stage, "stations": stations, "jail": jail_stage, "primitives": primitives_stage,
       "hang": hang_stage, "sap": sap_stage, "bare": bare_stage, "add": add_stage, "names": names_stage}


# --- the run: snapshot, stage, proof of ownership, counts ---
def snapshot(pdir: Path) -> dict[str, str]:
    return {str(p.relative_to(pdir)): p.read_text(encoding="utf-8") for p in sorted(pdir.rglob("*"))
            if p.is_file() and p.suffix in (".json", ".jsonl") and "edits" not in p.relative_to(pdir).parts
            and not formids.is_part(p.name)}


def restore(pdir: Path, snap: dict[str, str]) -> None:
    for rel in set(snapshot(pdir)) - set(snap):
        (pdir / rel).unlink()
    for rel, text in snap.items():
        p = pdir / rel
        if not p.exists() or p.read_text(encoding="utf-8") != text:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")


def _rows(rel: str, text: str) -> dict:
    if rel.endswith(".json"):
        return json.loads(text) if text.strip() else {}
    out = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        key = (f"land|{r.get('by')}|{r['cell'][0]},{r['cell'][1]}" if "verts" in r and "cell" in r else None) or r.get("id") or r.get("ref") or (f"{r.get('space')}|{r.get('src')}|{r.get('copy')}" if "status" in r else None) or line
        out[key] = r
    return out


def owner_rows(pdir: Path) -> set[str]:
    """The ids of the rows the owner's finalised studio saves touched."""
    ids = set()
    for p in sorted((pdir / "edits").glob("*.json")) if (pdir / "edits").exists() else []:
        save = json.loads(p.read_text(encoding="utf-8"))
        if save.get("final"):
            ids |= {op["id"] for op in save.get("ops") or [] if op.get("id")}
    return ids


def owner_touches(pdir: Path) -> dict[str, list[dict]]:
    """{row id: [{save, at, notes: {note id: words}}]} over the owner's finalised studio saves, in save order: which of
    his saves touched each row, when, and the notes that save carries (an agent's answering stroke names one)."""
    out: dict = {}
    for p in sorted((pdir / "edits").glob("*.json")) if (pdir / "edits").exists() else []:
        save = json.loads(p.read_text(encoding="utf-8"))
        if not save.get("final"):
            continue
        notes = {x["id"]: x.get("text", "") for x in save.get("notes") or [] if isinstance(x, dict) and x.get("id")}
        for op in save.get("ops") or []:
            rid = op.get("id") or (op.get("ref") or {}).get("id")
            if rid:
                rows = out.setdefault(rid, [])
                if not rows or rows[-1]["save"] != save["save_id"]:
                    rows.append({"save": save["save_id"], "at": save.get("at"), "notes": notes})
    return out


def owner_saves(pdir: Path) -> list[str]:
    """The owner's finalised studio saves of a place (edits/*.json with `final`)."""
    out = []
    for p in sorted((pdir / "edits").glob("*.json")) if (pdir / "edits").exists() else []:
        if json.loads(p.read_text(encoding="utf-8")).get("final"):
            out.append(p.stem)
    return out


def diff(before: dict[str, str], after: dict[str, str], owns: dict | None = None,
         hands: dict | None = None) -> tuple[dict, list[str]]:
    """({file: {changed, added, removed}} for the files that differ, [what was written outside `owns`]). `hands`:
    {file: the keys of the rows the hands changed beside the run, or None for a whole file}, left out of both."""
    import fnmatch
    counts, bad = {}, []
    hands = hands or {}
    for rel in sorted(set(before) | set(after)):
        a, b = before.get(rel, ""), after.get(rel, "")
        if a == b or (rel in hands and hands[rel] is None):
            continue
        ra, rb = _rows(rel, a), _rows(rel, b)
        for k in hands.get(rel) or ():
            if k in ra and k in rb:
                rb[k] = ra[k]
            elif k in rb:
                rb.pop(k)
            elif k in ra:
                rb[k] = ra[k]
        if ra == rb:
            continue
        ch = sorted(k for k in ra if k in rb and ra[k] != rb[k])
        ad, rm = sorted(set(rb) - set(ra)), sorted(set(ra) - set(rb))
        counts[rel] = {"changed": len(ch), "added": len(ad), "removed": len(rm)}
        if owns is None:
            continue
        rule = next((v for pat, v in owns.items() if fnmatch.fnmatch(rel, pat)), None)
        if rule is None:
            bad.append(f"{rel}: not a file this stage owns")
            continue
        fields, adds = rule[:2]
        if len(rule) > 2:
            off = [k for k in set(ch) | set(ad) | set(rm) if not str(k).startswith(f"land|{rule[2]}|")]
            if off:
                bad.append(f"{rel}: rows not `by` {rule[2]} ({sorted(off)[:3]})")
        if (ad or rm) and not adds and not (rel.endswith(".json") and fields is not ANY):
            bad.append(f"{rel}: rows added or removed ({(ad + rm)[:3]})")
        if rel.endswith(".json"):
            touched = set(ch) | set(ad) | set(rm)
            if fields is not ANY and not touched <= fields:
                bad.append(f"{rel}: keys {sorted(touched - fields)} are not this stage's")
            continue
        if fields is not ANY:
            for k in ch:
                off = {f for f in set(ra[k]) | set(rb[k]) if ra[k].get(f) != rb[k].get(f)} - fields
                if off:
                    bad.append(f"{rel}: row {k}: fields {sorted(off)} are not this stage's")
    return counts, bad


OWN_PROOF = ("add", "quests")   # stages that prove what they made themselves (adds.py) or own their file whole
GATE_ADDS = ("land.jsonl",)               # a file where a new row beside a kept one would seam: new rows are asked for too


def edited(pdir: Path) -> bool:
    """Whether hands have worked on the place (an agent's look commit or an owner's studio save): then a stage is
    narrow unless told otherwise. A place no hand has touched (a first draft) takes each stage whole."""
    pdir = Path(pdir)
    return any(any((pdir / d).glob("*.json")) for d in ("agent-edits", "edits") if (pdir / d).is_dir())


def _lines(rel: str, text: str) -> dict:
    """{row key: its line} of a jsonl file, keyed as `_rows` keys them."""
    out = {}
    for line in text.splitlines():
        if line.strip():
            out[next(iter(_rows(rel, line)))] = line
    return out


def narrow(pdir: Path, before: dict[str, str], only: set[str], kept: dict, tag: str, log=print) -> dict[str, list]:
    """A narrow run over a place hands have worked on: every row that stood before the run and that the stage changed
    or took out goes back byte for byte, unless its id is named in `only`; new rows stay (in `GATE_ADDS` files they
    go too, unless named). A room's space.json the stage changed goes back. Each file keeps its bytes when nothing of
    the stage's is left in it. Returns {file: [the rows it would have changed]} and logs one line per file."""
    pdir = Path(pdir)
    after = snapshot(pdir)
    would: dict[str, list] = {}
    for rel in sorted(set(before) | set(after)):
        a, b = before.get(rel), after.get(rel)
        if a == b or rel == "place.json" or (rel in kept and kept[rel] is None):
            continue
        p = pdir / rel
        hand = set(kept.get(rel) or ())
        if rel.endswith(".json"):
            if a is not None and rel.split("/")[-2] not in only:
                would.setdefault(rel, []).append(rel.split("/")[-2])
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(a, encoding="utf-8")
            continue
        la, lb = _lines(rel, a or ""), _lines(rel, b or "")
        out, off = [], []
        for k, line in la.items():
            if k in hand:                     # a hand's write beside the run stands, a removal too
                if k in lb:
                    out.append(lb[k])
                continue
            if k in lb and lb[k] == line:
                out.append(line)
                continue
            if str(k) in only:
                if k in lb:
                    out.append(lb[k])
                continue
            off.append(k)
            out.append(line)
        for k, line in lb.items():
            if k in la:
                continue
            if rel in GATE_ADDS and str(k) not in only and k not in hand:
                off.append(k)
                continue
            out.append(line)
        if not off:
            continue
        would[rel] = off
        if a is not None and out == list(la.values()):
            p.write_text(a, encoding="utf-8")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("".join(x + "\n" for x in out), encoding="utf-8")
    if would and before.get("place.json") is not None and after.get("place.json") != before["place.json"]:
        # the stage's record in place.json speaks of the rows it was not let change: it stays as it stood
        (pdir / "place.json").write_text(before["place.json"], encoding="utf-8")
    for rel, ks in would.items():
        log(f"{tag}: narrow (hands have worked on the place): {len(ks)} standing rows of {rel} left as they stand, "
            f"which the stage would change: {', '.join(map(str, ks[:6]))}{' ...' if len(ks) > 6 else ''}; "
            f"name them with --only, or --whole for the whole pass")
    return would


def run(stage: str, place_id: str, places: Path = io.PLACES, bundles: Path = io.BUNDLES, log=print,
        only: set[str] | None = None, whole: bool | None = None) -> dict:
    """Run one stage on the standing files of a place. Returns {file: {changed, added, removed}}.

    On a place hands have worked on (`edited`) a stage is narrow by default (`narrow`): it adds what is new and
    changes or removes a standing row only when `only` names its id; `whole` gives the first-draft pass over every
    row (a row a hand placed still stands as the hand left it: `hands.keep_placed`)."""
    if stage not in OWNS:
        raise StageError(f"no stage {stage}: one of {', '.join(STAGES)}")
    from tools.places import hands
    pdir = places / place_id
    before = snapshot(pdir)
    guard = hands.beside_hands(pdir)
    g = guard.__enter__()
    try:
        if stage == "streets":
            streets(place_id, places, log)
        elif stage == "quests":
            from tools.places import quest_draft
            r = quest_draft.draft(place_id, places)
            log(f"draft quests {place_id}: {len(r['drafted'])} drafted, {len(r['unresolved'])} on no named anchor")
        else:
            st = Standing(place_id, places, bundles)
            st.only = set(only or ())       # rows a stage is asked about by name
            RUN[stage](st, log)
            st.write()
        hands.keep_placed(pdir, before, f"draft {stage} {place_id}", log, set(only or ()))   # a hand's placement is authoritative
    except BaseException:
        g.revert(before)
        guard.__exit__(None, None, None)
        raise
    kept = g.settle()
    guard.__exit__(None, None, None)
    if stage not in OWN_PROOF and not (whole if whole is not None else not edited(pdir)):
        narrow(pdir, before, set(only or ()), kept, f"draft {stage} {place_id}", log)
    counts, bad = diff(before, snapshot(pdir), OWNS[stage], kept)
    if bad:
        g.revert(before)
        raise StageError(f"draft {stage} {place_id} wrote outside what it owns; nothing is changed: " + "; ".join(bad[:8]))
    return counts
