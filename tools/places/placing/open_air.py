"""An outdoor space furnished by who built it, taken in as a room is (furnish.py): his rows by relation, posed on the real triangles,
their goods laid, every way through proved, the rows written.

    python -m tools.places.placing space <place> <space> --from <the city's draft>/outdoors/<space> --draft <ProjectDraft> [--out <folder>]

What differs from a room: `room.json` says where in the world its zero is; the furniture its builder made stands in the city's
own refs already (`in_refs`), so it is known by its place there and goods are laid on it; and the ways, doors and neighbours are the city's
(outdoors.py reads them from the draft's spaces.json).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

from .furnish import HERE, MOVED, MUST, Drawn, asked_for, goods, kit_put, said_wrong, standing_as, things, varied

UNITS = 70.0
PACE = 1.0


class Shifted:
    """Rays asked in the folder's own metres of triangles held about another zero."""

    def __init__(self, rays, by):
        self.rays, self.by = rays, np.asarray(by, float)

    def cast(self, o, d, most=30.0):
        return self.rays.cast(np.asarray(o, float).reshape(-1, 3) + self.by, d, most)


def moved(rows: list, by) -> list:
    """The things' poses, and the cords they hang by, told about the space's zero instead of the folder's."""
    by = np.asarray(by, float)
    for r in rows:
        at = r.get("put_at") or {}
        if at.get("pose"):
            at["pose"] = [*(np.asarray(at["pose"][:3], float) + by).tolist(), at["pose"][3]]
        if at.get("cord"):
            at["cord"] = [at["cord"][0], (np.asarray(at["cord"][1], float) + by).tolist()]
    return rows


def refs_of(place: str, space: str, draft: Path, ids: list) -> dict:
    """{his row: our ref} of the furniture that stands in the city's refs, which say of each `what` it is."""
    from tools.places.draft.io import mint
    from tools.places.kit_intake import kit_refs
    by = {r.get("what") or r["id"]: r["id"] for r in kit_refs(draft)}
    lost = [i for i in ids if f"yard/{space}/{i}" not in by]
    if lost:
        raise SystemExit(f"space: {space}: {', '.join(lost)} are said to stand in the city's refs and do not: export the city again")
    return {i: mint(place, "kit", by[f"yard/{space}/{i}"]) for i in ids}


def ground_of(record: dict, rows=()) -> list:
    """The parts of the space as its builder wrote them, [x0, y0, x1, y1] in the world, and a pace about each thing he stood: his ground goes
    under a roof and up to a house wall where the city's outline of the space stops short."""
    at = record["world"]
    return [[at[0] + (r["pose"][0] + a) * UNITS if k % 2 == 0 else at[1] + (r["pose"][1] + a) * UNITS for k, a in enumerate((-PACE, -PACE, PACE, PACE))]
            for r in rows if r.get("pose")] + [[q[0] * UNITS + at[0], q[1] * UNITS + at[1], r[0] * UNITS + at[0], r[1] * UNITS + at[1]]
            for q, r in ((z["lo"], z["hi"]) for z in record.get("zones") or [])]


def size_of(piece: dict) -> list:
    """Its length, depth and height, of its real outlines."""
    p = np.concatenate([np.asarray(o, float) for q in piece["layers"] for o in q["outlines"]])
    return [*np.ptp(p, axis=0).round(3).tolist(), round(max(q["z"][1] for q in piece["layers"]), 3)]


def take(place: str, space: str, folder: Path, draft: Path, out: Path, look=None, eyes: bool = True) -> dict:
    from tools.places.ware import key_of

    from . import compose, household, outdoors, picture, run
    t0 = time.time()
    put = kit_put(folder)
    furnish = json.loads((folder / "furnish.json").read_text())
    record = json.loads((folder / "room.json").read_text())
    if record.get("turn"):
        raise SystemExit(f"space: {space} is written about axes turned {record['turn']} against ours: write it about the world's own")
    own = folder.parent / "pieces.json"          # what the city modelled for its spaces, where it did
    table = {**put.table()["pieces"], **(json.loads(own.read_text())["pieces"] if own.exists() else {})}
    back = said_wrong(furnish["things"], table)
    rows = [r for r in furnish["things"] if r["id"] not in back]
    rows, pieces, stale, key = standing_as(rows, table, back)
    pieces = {**{r["piece"]: table[r["piece"]] for r in rows if r.get("piece")}, **pieces}
    stands = refs_of(place, space, draft, furnish.get("in_refs") or [])
    asked = dict(space=space, name=space, zones=[space], draft=str(draft), standing=stands, ground=ground_of(record, rows), sizes={i: size_of(pieces[r["piece"]]) for r in rows if (i := r["id"]) in stands}, palette=next(p["palette"] for p in json.loads((HERE / "homes.json").read_text())["palettes"]
                                                                                                          if household.holds(p.get("when"), dict(place=place, builder=str((record.get("built") or {}).get("by")).lower(), wealth=2, race="Argonian"))),
                 things=[dict(id=i, fills=i, role=next(r.get("role") for r in rows if r["id"] == i)) for i in stands])
    sc = outdoors.gather(place, asked, look=look)
    poses = {r["id"]: r["pose"] for r in rows if r["id"] in stands}
    sp = outdoors.read(sc)
    by = (np.asarray(record["world"], float) - sc.origin) / UNITS
    solids = [(r[:3], r[3:6], np.reshape(r[6:], (3, 3))) for r in json.loads((folder / "solids.json").read_text())]
    laid, why = put.lay(record, rows, Drawn(Shifted(sp.fab_rays, by), put.Boxes(solids)), pieces, standing=poses)
    back.update({i: w for i, w in why.items() if i not in stands})
    new = [r for r in things(record, dict(furnish, things=rows), laid, key) if r["id"] not in stands]
    for r in new:
        r.pop("takes", None)
    roles = {**json.loads((HERE / "goods.json").read_text())["roles"], **compose.palette(asked["palette"])}
    named, lost = asked_for(rows)
    roles.update(named)
    lay, built, odd = goods(dict(furnish, things=rows), laid, roles)
    varied(new, space)
    for t in built:
        t.pop("takes", None)
    for t in [*new, *built]:
        t["base"] = key_of(t["base"][5:]) if t["base"].startswith("ware:") else t["base"]
    asked["things"] = [*asked["things"], *moved([*new, *built], by)]
    for t in asked["things"]:
        if t["id"] in lay:
            t["lay"] = lay[t["id"]]
    asked["cast"] = roles
    out.mkdir(parents=True, exist_ok=True)
    (out / "space.json").write_text(json.dumps(asked, indent=1))
    drawn = {}

    def after(area, refs, boxes, full):
        if eyes:
            drawn["shots"] = picture.shots(area, refs, boxes)
    full = run.place_layout(place, "exterior", asked, out, after=after)
    was, was_put = {r["id"]: r for r in rows}, {t["id"]: t["put_at"]["pose"] for t in new}
    slid = {}
    for r in full["things"]:
        i = r["id"]
        if i in was and i not in stands and r["result"] != "PLACED":
            back[i] = ("left out: " if r["result"] == "OPTIONAL_OMITTED" else "") + "; ".join(q["text"] for q in r["reasons"])[:300]
        elif i in was_put and r.get("position"):
            d = float(np.linalg.norm(np.array(r["position"][:2]) - was_put[i][:2]))
            if d > MOVED:
                slid[i] = round(d, 3)
    need = {r["id"] for r in furnish["things"] if r.get("role") in MUST}
    owed = [r["id"] for r in furnish["things"] if r.get("must") and r["id"] in back and r["id"] not in need]
    must = [i for i in back if i in need]
    his_eyes = [dict(eye=(np.asarray(v[0], float) * UNITS + record["world"]).round(1).tolist(), to=(np.asarray(v[1], float) * UNITS + record["world"]).round(1).tolist())
            for v in (record.get("views") or {}).values()]
    # with nothing new on the ground there is no walk to prove: what stands is the city's
    still = all(r["result"] == "OPTIONAL_OMITTED" or r["id"] in stands and r["result"] in ("PLACED", "UNVERIFIED") for r in full["things"])
    got = dict(place=place, space=space, verdict="to mend" if must else "clear" if still else full["verdict"], back=back, owed=owed, moved=slid, stale=stale, goods_said=odd + lost + full["stood_up"],
               counts=full["counts"], walking=full["walking"].get("own") or [], seconds=round(time.time() - t0, 1), solve=full["seconds"], peak_gb=full["peak_gb"],
               containers={r["id"]: {k: r.get(k) for k in ("owner", "contents", "lock")} for r in rows if r.get("role") == "container"},
               people=[dict(q, at=q["at"]) for q in record.get("people") or []], shots=drawn.get("shots") or [], eyes=his_eyes,
               loose=sorted(r["id"] for r in full["things"] if r["result"] == "PLACED" and r["id"] not in was and not r["id"].endswith(".cord")))
    if must:
        (out / "ops.json").unlink(missing_ok=True)
    (out / "taken.json").write_text(json.dumps(got, indent=1))
    return got


def main(argv: list[str]) -> int:
    place, space = argv[:2]
    folder, draft = Path(argv[argv.index("--from") + 1]), Path(argv[argv.index("--draft") + 1])
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else Path.home() / ".argonia/scratch/furnish" / place / "outdoors" / space
    got = take(place, space, folder, draft, out)
    for i, w in [*got["back"].items(), *((i, f"stands {d * 100:.0f} cm from where its relation put it") for i, d in got["moved"].items())]:
        print(f"{i}: {w}")
    for w in [*got["walking"], *got["goods_said"]]:
        print(w)
    print(f"{place} {space}: {got['verdict']}, {got['counts']}, {len(got['loose'])} loose, {got['seconds']} s, {got['peak_gb']} GB; {out}")
    return 0 if got["verdict"] == "clear" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
