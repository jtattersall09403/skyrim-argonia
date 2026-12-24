"""Sheets of places: a record in the one form (docs/design/place-record.md; FORMAT.md) while it is being written, before it is
put into newworld/sources/research/places. A file is {"places": [sheet, ...]} in ~/.argonia/state/minor-sheets/; a sheet has the
place's `id` and every field that it changes, each whole. A field that it leaves out stays as the record has it.

    P=~/.argonia/venv/bin/python
    $P -m tools.newworld.place_sheets check FILE...      every fault of the places as they would stand, against the province and every other sheet
    $P -m tools.newworld.place_sheets apply FILE...      write them into the records (after check)
    $P -m tools.newworld.place_sheets page FILE OUT.md   the places as a person reads them
    $P -m tools.newworld.place_sheets draw FILE OUT.jpg  their outlines on one sheet, to look at
"""
import json
import os
import re
import sys
from pathlib import Path

from tools.newworld import build_db, discovery as D, outlines as O, place_designs as PD, place_names, place_record as R, prose_lint

SH = Path.home() / ".argonia/state/minor-sheets"
RP = R.ROOT / R.RECORDS
GIVES = {k["id"]: k for k in build_db.load_give_kinds()}
KINDS = {json.loads(l)["id"] for l in open(R.ROOT / "newworld/story/data/db/place_kind.jsonl")}
STATUS = {"inhabited", "garrisoned", "abandoned", "ruined", "occupied", "sunken", "seasonal"}
BAN = [(re.compile("[\u2013\u2014]"), "dash"),
       (re.compile(r"\b(rather than|instead of|draugr)\b", re.I), "banned word"),
       (re.compile(r"\b(crouch\w*|crawl\w*|squeez\w*|ladders?|rungs?)\b", re.I), "no crouching gap, and no ladder on a way that people use (engine facts 3, 7)")]
DEAD = re.compile(r"\b(dead|shades?|spirits?|risen|corpses?|drowned|undead|dried)\b", re.I)
WHICH = re.compile(r"\b(skelet\w+|ghosts?|ghostly|bog blights?|wraiths?|spiders?|crocodiles?|dreugh|slaughterfish|snakes?)\b", re.I)


def read(files) -> dict[str, dict]:
    out = {}
    for f in files:
        try:
            out |= {s["id"]: s for s in json.load(open(f))["places"]}
        except (ValueError, KeyError, TypeError) as e:       # another writer's half-written file stops nobody
            print(f"{f}: not a file of sheets: {e!r}")
    return out


def stand(rec: dict, sheet: dict) -> dict:
    """The record with the sheet's fields in it, in the form's order; what follows from another field is left out."""
    r = rec | sheet
    if r.get("demographics") and r.get("population") and "population" not in sheet:
        r.pop("population", None)
    if sheet.get("population") is not None and "demographics" not in sheet:
        r.pop("demographics", None)
    if R.governor(r):
        r.pop("held_by", None)
    order = [*rec, *(k for k in (*R.NEED, *R.MAY) if k not in rec), *r]
    return {k: r[k] for k in dict.fromkeys(order) if k in r and r[k] is not None or k == "lore_page"}


def check(files):
    mine, recs, at = read(files), R.records(), R.places()
    every = {i: s for i, s in read(sorted(SH.glob("*.json"))).items() if set(s) <= {*R.NEED, *R.MAY}} | mine
    now = {i: stand(r, every[i]) if i in every else r for i, r in recs.items()}
    (kits, quests), stands = R._known(), R.kept()
    lint, bad = prose_lint._lint(), []
    minor = {i: r for i, r in now.items() if i in at and i not in R.NOT_PLACES and D.kind(r, at[i]) not in D.MAJOR}
    names = [r["name"] for r in now.values()]
    des = {i: r["made"]["outline"] for i, r in now.items() if (r.get("made") or {}).get("outline")}
    near = PD.neighbours({i: at[i] for i in des if i in at})
    for i in mine:
        if i not in recs:
            bad.append(f"{i}: no such place")
            continue
        r, major = now[i], D.kind(now[i], at[i]) in D.MAJOR

        def e(t):
            bad.append(f"{i} ({r.get('name')}): {t}")
        for t in R.faults(r, D.kind(r, at[i]), kits, quests, stands=stands) + (R.signed(recs[i], r) if i in stands else R.written(r, major)):
            e(t)
        if D.kind(r, at[i]) not in KINDS:
            e(f"kind {r['place_kind_id']} is not a kind")
        if r.get("status") not in STATUS:
            e("status is not in the list")
        try:
            build_db.place_gives(i, r, GIVES)      # what the database asks of a give, said here before it is applied
        except (ValueError, KeyError) as x:
            e(str(x))
        if sum(bool(g.get("sharp")) for g in r["gives"]) != 1:
            e("exactly one give is marked sharp")
        for g in r["gives"]:
            if str(g.get("kind")).startswith("combat") and DEAD.search(g.get("detail", "")) and not WHICH.search(g["detail"]):
                e(f"gives: which of the dead is it: {g['detail']!r} (ghost, wraith, Bog Blight, or a skeleton of that people)")
        for k, t in prose_lint.record_fields(r):
            for x in prose_lint.hits(lint, k, t, True)[0]:
                e(f"{k}: prose: {x}")
            if not k.startswith(prose_lint.LISTING):
                for q, why in BAN:
                    if m := q.search(t):
                        e(f"{k}: {m.group(0)!r}: {why}")
        m = r.get("made") or {}
        for k in ("method", "family", "shape", "crown", "outline", "materials", "kits", "interiors"):
            if not m.get(k) and not (k == "kits" and m.get("method") != "kit"):
                e(f"made.{k} is missing")
        if m.get("shape") not in PD.SHAPES:
            e(f"shape {m.get('shape')} is not in place_designs.SHAPES")
        if not m.get("outline"):
            continue
        try:
            if O.floating(m["outline"]) > 1:
                e("part of the outline hangs in the air")
            top = against(m["outline"], {j: t for j, t in des.items() if j != i})
            for j, v in sorted(top.items(), key=lambda q: -q[1])[:6]:
                n = tuple(sorted((i, j))) in near
                if v > (PD.NEAR_ALIKE if n else PD.ALIKE):
                    e(f"outline {v:.2f} like {j}{' next to it' if n else ''}")
        except Exception as x:
            e(f"outline: {x}")
    bad += D.faults(minor, at, names, set(mine) & set(minor)) + place_names.check(minor, at, set(mine) & set(minor))
    print("\n".join(bad))
    print(f"{len(mine)} sheets, {len(bad)} faults")
    return bool(bad)


CACHE = SH / ".shapes"


def shape(text, band=False):
    """outlines._compared, each outline worked out once and stored for every later run."""
    import hashlib
    import numpy as np
    f = CACHE / (hashlib.sha1(f"{int(band)}{text}".encode()).hexdigest() + ".npy")
    if f.exists():
        try:
            return np.load(f)
        except Exception:
            pass
    a = O._compared(text, band)
    CACHE.mkdir(exist_ok=True)
    t = f.with_suffix(f".{os.getpid()}.npy")
    np.save(t, a)
    os.replace(t, f)
    return a


PACKED = {}


def packed(text, band=False):
    """An outline as bits and its count, once a run."""
    import numpy as np
    k = (text, band)
    if k not in PACKED:
        a = shape(text, band)
        PACKED[k] = (np.packbits(a.ravel()).view(np.uint64), int(a.sum()))
    return PACKED[k]


def against(text, others):
    """outlines.against on bits: each compared both ways, the greater likeness stands."""
    import numpy as np
    one = shape(text).astype(bool)
    size = int(one.sum())
    turned = [np.packbits(np.roll(m, dx, 1).ravel()).view(np.uint64)
              for m in (one, one[:, ::-1]) for dx in range(-O.SLIDE, O.SLIDE + 1, 2)]
    ids, best = [], None
    for i, t in others.items():   # another writer's half-written outline stops nobody
        try:
            packed(t), packed(t, True)
            ids.append(i)
        except Exception as x:
            print(f"skipped the outline of {i}, which cannot be drawn: {x}")
    for band in (False, True):
        g = np.stack([packed(others[i], band)[0] for i in ids])
        c = np.array([packed(others[i], band)[1] for i in ids])
        both = np.stack([np.bitwise_count(g & r).sum(1, dtype=np.int64) for r in turned])
        v = (both / (size + c[None] - both)).max(0)
        best = v if best is None else np.maximum(best, v)
    return dict(zip(ids, map(float, best)))


def page(f, out):
    """The places of a file as a person reads them."""
    recs = R.records()
    Path(out).write_text("\n\n".join(R.show(stand(recs[i], s)) for i, s in read([f]).items()) + "\n")


def apply(files):
    mine, n = read(files), 0
    for f in sorted(RP.glob("*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        here = [r["id"] for r in doc["records"] if r["id"] in mine]
        if here:
            doc["records"] = [stand(r, mine[r["id"]]) if r["id"] in mine else r for r in doc["records"]]
            f.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            n += len(here)
    print(n, "written")


def main(a):
    if a and a[0] == "check":
        return check(a[1:])
    if a and a[0] == "apply":
        apply(a[1:])
    elif a and a[0] == "draw":
        recs = R.records()
        rs = [stand(recs[i], s) for i, s in read([a[1]]).items()]
        print(O.sheet([(r["name"], r["made"]["outline"]) for r in rs], Path(a[1]).stem, Path(a[2])))
    elif a and a[0] == "page":
        page(a[1], a[2])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
