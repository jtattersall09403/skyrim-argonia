"""Sheets of minor places, the form in which a place is authored whole before it is written into its record and its design:
JSON files {"places": [sheet, ...]} in ~/.argonia/state/minor-sheets/ (the fields: newworld/sources/research/FORMAT.md).

    P=~/.argonia/venv/bin/python
    $P -m tools.newworld.place_sheets check FILE...      every fault of the sheets in FILE, against the province and every other sheet
    $P -m tools.newworld.place_sheets apply FILE...      write them into the records and designs (after check)
    $P -m tools.newworld.place_sheets tricks             every trick so far, all sheets
    $P -m tools.newworld.place_sheets page FILE OUT.md   the sheets as a person reads them
    $P -m tools.newworld.place_sheets draw FILE OUT.jpg  their outlines on one sheet, to look at
"""
import json
import os
import re
import sys
from pathlib import Path

from tools.newworld import build_db, discovery as D, outlines as O, place_designs as PD, prose_lint

WT = Path(__file__).resolve().parents[2]
SH = Path.home() / ".argonia/state/minor-sheets"

RP = WT / "newworld/sources/research/places"
GK = set(re.findall(r'"id": *"([\w-]+)"', (WT / "newworld/sources/research/give_kinds.json").read_text()))
GIVES = {k["id"]: k for k in build_db.load_give_kinds()}
KINDS = {json.loads(l)["id"] for l in open(WT / "newworld/story/data/db/place_kind.jsonl")} - {"city", "town"}
TEXT = ("name what overworld odd made_of summary silhouette approach form water plants ground why custom now surprise sense take "
        "residents history economy faith dangers apart use materials interiors held_by crown stance").split()
NEED = TEXT + "id people family shape outline status importance under gives trick kits lore".split()
STATUS = {"inhabited", "garrisoned", "abandoned", "ruined", "occupied", "sunken", "seasonal"}
BAN = [(re.compile("[\u2013\u2014]"), "dash"),
       (re.compile(r"\b(nobody|somebody|someone|no one|no-one|everybody|everyone|anyone|anybody|rather than|instead of|draugr)\b", re.I), "banned word")]


def load():
    recs = {}
    for f in sorted(RP.glob("*.json")):
        for r in json.load(open(f))["records"]:
            recs[r["id"]] = (f, r)
    return recs


def sheets():
    out = {}
    for f in sorted(SH.glob("*.json")):
        try:
            ps = json.load(open(f))["places"]
        except Exception as e:
            print(f"{f.name}: not JSON: {e}")
            continue
        for s in ps:
            out[s["id"]] = (f.name, s)
    return out


def alltext(s):
    for k in TEXT:
        yield k, str(s.get(k) or "")
    yield "under", (s.get("under") or {}).get("text", "")
    for i, g in enumerate(s.get("gives") or []):
        yield f"give {i}", g.get("detail", "")
    for i, h in enumerate(s.get("hooks") or []):
        yield f"hook {i}", h


def check(files):
    recs, al = load(), sheets()
    names = [s["name"] for _, s in al.values()] + [r["name"] for _, r in recs.values()]
    pat, lint, bad = D.name_pattern(names), prose_lint._lint(), []
    mine = {s["id"]: s for f in files for s in json.load(open(f))["places"]}
    from functools import lru_cache
    say = lru_cache(None)(lambda t: D.words(t, pat))
    des, where = {d["place_id"]: d for d in PD.rows()}, PD.places()
    near = PD.neighbours({i: where[i] for i in des if i in where})
    lines = {i: d["outline"] for i, d in des.items()} | {i: s["outline"] for i, (_, s) in al.items() if s.get("outline")}
    for i, s in mine.items():
        def e(t):
            bad.append(f"{i} ({s.get('name')}): {t}")
        if i not in recs:
            e("no such place")
            continue
        for k in NEED:
            if s.get(k) in (None, "", [], {}):
                e(f"{k} is missing")
        if s.get("population") is None:
            e("population is missing (0 where there are none)")
        if s.get("kind") and s["kind"] not in KINDS:
            e(f"kind {s['kind']} is not a kind")
        if s.get("status") not in STATUS:
            e("status is not in the list")
        if s.get("shape") not in PD.SHAPES:
            e(f"shape {s.get('shape')} is not in place_designs.SHAPES")
        if not 2 <= len(str(s.get("what")).split()) <= 7:
            e("what wants 2 to 7 words")
        if len(str(s.get("odd")).split()) > 30:
            e("odd is longer than 30 words")
        u = s.get("under") or {}
        if u.get("scale") not in PD.UNDER or not u.get("text"):
            e("under wants a scale and a text")
        for k in PD.TRICK:
            if not (s.get("trick") or {}).get(k):
                e(f"trick.{k} is missing")
        gs = s.get("gives") or []
        try:
            build_db.place_gives(s["id"], s, GIVES)      # what the database asks of a give, said here before it is applied
        except (ValueError, KeyError) as x:
            e(str(x))
        have = {x.get("kind") for x in gs}
        if sum(bool(g.get("sharp")) for g in gs) != 1:
            e("exactly one give is marked sharp")
        for k, t in alltext(s):
            if m := re.search(r"\b(draugr|crouch\w*|crawl\w*|squeez\w*|ladders?|rungs?)\b", t, re.I):
                e(f"{k}: {m.group(0)!r}: no draugr, no crouching gap, and no ladder on a way that people use (engine facts 3, 7)")
        for g in gs:   # which of the dead of docs/design/ecology.md, "The walking dead"
            t = g.get("detail", "")
            if g.get("kind", "").startswith("combat") and re.search(r"\b(dead|shades?|spirits?|risen|corpses?|drowned|undead|dried)\b", t, re.I) \
                    and not re.search(r"\b(skelet\w+|ghosts?|ghostly|bog blights?|wraiths?|spiders?|crocodiles?|dreugh|slaughterfish|snakes?)\b", t, re.I):
                e(f"gives: which of the dead is it: {t!r} (ghost, wraith, Bog Blight, or a skeleton of that people)")
        if (s["population"] == 0) != bool(re.match(r"(none|nobody|no one)", s["residents"], re.I)):
            e("residents and population disagree: with nobody living there, residents begins with None and population is 0")
        if len(s.get("owed") or []) > 1:
            e("more than one new block owed")
        for g in gs:
            if g.get("kind") not in GK:
                e(f"give kind {g.get('kind')} is unknown")
            if g.get("kind") == "follower":
                e("no followers")
            if str(g.get("kind")).startswith("combat") and not g.get("reward"):
                e(f"{g['kind']} needs a reward that the place also lists")
            if g.get("reward") and g["reward"] not in have:
                e(f"reward {g['reward']} is not a give of the place")
        for k, t in alltext(s):
            if m := D.OFFICE.search(t):
                e(f"{k}: office word {m.group(0)!r}")
            if m := D.MOVES.search(t):
                e(f"{k}: it moves: {m.group(0)!r}")
            for r, why in BAN:
                if m := r.search(t):
                    e(f"{k}: {why} {m.group(0)!r}")
            for h in lint.record_hits(t)[0]:
                e(f"{k}: prose: {h}")
        for j, (_, t) in al.items():
            if j == i:
                continue
            for k in ("summary", "silhouette", "odd"):
                v = D.alike(say(str(s.get(k))), say(str(t.get(k))))
                if v >= .5:
                    e(f"{k} is {v:.2f} like {t['name']}'s ({j})")
            for k in PD.TRICK:
                a, b = (say(str((x.get("trick") or {}).get(k, ""))) for x in (s, t))
                if a and b and a != {"none"} and D.alike(a, b) >= .67:
                    e(f"trick.{k} is also {t['name']}'s ({j}): {t['trick'][k]}")
        if D.FORMULA.match(str(s.get("summary"))):
            e("the summary opens 'X is a ...'")
        try:
            if O.floating(s["outline"]) > 1:
                e("part of the outline hangs in the air")
            top = against(s["outline"], {j: t for j, t in lines.items() if j != i})
            for j, v in sorted(top.items(), key=lambda q: -q[1])[:6]:
                n = tuple(sorted((i, j))) in near
                if v > (PD.NEAR_ALIKE if n else PD.ALIKE):
                    e(f"outline {v:.2f} like {j}{' next to it' if n else ''}")
        except Exception as x:
            e(f"outline: {x}")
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
    """The sheets of a file as a person reads them."""
    t = []
    for s in json.load(open(f))["places"]:
        t += [f"## {s['name']}: {s['what']}", f"*{s['id']}. {s['people']}. Above ground {s['overworld']}. {s['residents']}*", "", f"**{s['odd']}**", "", s["summary"], ""]
        t += [f"- **{n}.** {s[k]}" for n, k in (("Silhouette", "silhouette"), ("Coming to it", "approach"), ("How it is built", "form"), ("Made of", "made_of"), ("Water", "water"),
              ("Plants", "plants"), ("Ground", "ground"), ("Why", "why"), ("Custom", "custom"), ("Now", "now"), ("Surprise", "surprise"), ("Sense", "sense"), ("Carried away", "take"),
              ("History", "history"), ("Trade", "economy"), ("Faith", "faith"), ("Dangers", "dangers"), ("Use to a player", "use"), ("Told apart from", "apart"))]
        t += [f"- **Under it, {s['under']['scale']}.** {s['under']['text']}", "- **What it gives.** " + "; ".join(g["detail"] for g in s["gives"]),
              "- **Stories begun.** " + " ".join(s.get("hooks") or []), "- **Lore.** " + "; ".join(s["lore"]), ""]
    Path(out).write_text("\n".join(t))


def cite(s):
    out = []
    for l in s["lore"]:
        if m := re.match(r"((?:story|newworld|docs)/[\w./-]+)", l):
            c = {"kind": "dossier", "title": m.group(1), "locator": m.group(1)}
        elif m := re.match(r"(Lore:[^,;.:\"]+)", l):
            c = {"kind": "uesp", "title": m.group(1), "locator": m.group(1), "url": "https://en.uesp.net/wiki/" + m.group(1).strip().replace(" ", "_")}
        else:
            c = {"kind": "extrapolation", "title": l}
        if (c["kind"], c["title"]) not in {(y["kind"], y["title"]) for y in out}:
            out.append(c)
    return out


def apply(files):
    recs = load()
    mine = {s["id"]: s for f in files for s in json.load(open(f))["places"]}
    des = PD.joined([json.loads(l) for l in open(PD.DESIGNS)], p.read_text() if (p := PD.DESIGNS.with_name(PD.CHECKS)).exists() else "")
    at, touched = {d["place_id"]: n for n, d in enumerate(des)}, set()
    for i, s in mine.items():
        f, r = recs[i]
        c, T = cite(s), s.get("tier", "EXTRAPOLATED")
        r["name"] = s["name"]
        for k in ("status", "held_by", "population", "importance", "summary"):
            r[k] = s[k]
        if s.get("radius"):
            r["footprint_radius_m"] = s["radius"]
        if s.get("kind"):
            r["place_kind_id"] = s["kind"]
        r["statement_tier_id"] = T
        over = s["overworld"].rstrip(".") + "."
        said = (("overview", s["odd"] + " " + over[0].upper() + over[1:]), ("history", s["history"]), ("present", s["now"] + " " + s["custom"]),
                ("people", s["residents"]), ("economy", s["economy"]), ("faith", s["faith"]), ("dangers", s["dangers"]),
                ("hooks", " ".join(s.get("hooks") or [s["now"]])))
        made = {"kind": "reasoning", "title": "authored in the overhaul of the minor places (owner, 2026-12-24)"}   # once a place
        r["notes"] = [{"aspect": a, "text": t, "tier": T, "sources": [made, *c] if a == "overview" else c} for a, t in said]
        r["gives"] = [{"kind": g["kind"], "detail": g["detail"], "count": g.get("count", 1),
                       **{k: v for k, v in g.items() if k not in ("kind", "detail", "count")}} for g in s["gives"]]
        r.pop("discovery", None)
        if not s["population"]:
            r.pop("demographics", None)
        elif s.get("demographics"):
            r["demographics"] = s["demographics"]
        old = des[at[i]] if i in at else {}
        d = {"place_id": i, "method": "kit", "family": s["family"], "shape": s["shape"], "crown": s["crown"], "stance": s["stance"],
             "tradition": s["people"], "what": s["what"], "landmark": s["odd"], "overworld": s["overworld"], "under": s["under"],
             "silhouette": s["silhouette"], "approach": s["approach"], "form": s["form"], "water": s["water"], "plants": s["plants"],
             "ground": s["ground"], "reason": s["why"], "custom": s["custom"], "now": s["now"], "surprise": s["surprise"],
             "sense": s["sense"], "offers": s["take"], "role": s["use"], "apart": s["apart"], "trick": s["trick"],
             "grounding": "; ".join(s["lore"]), "builds": s["made_of"], "materials": s["materials"], "kit": ", ".join(s["kits"]),
             "new_pieces": s.get("new") or [], **({"blocks_owed": s["owed"]} if s.get("owed") else {}), "outline": s["outline"], "interiors": s["interiors"]}
        if s.get("quest_needs"):
            d["quest_needs"] = s["quest_needs"]
        if old.get("story_needs"):
            d["story_needs"] = old["story_needs"]
        if old.get("method") == "source" and not s.get("kit_built"):
            d["method"], d["source_note"] = "source", old["source_note"]
        if i in at:
            des[at[i]] = d
        else:
            des.append(d)
        touched.add(f)
    for f in touched:
        raw = open(f).read()
        doc = json.loads(raw)
        doc["records"] = [recs[r["id"]][1] for r in doc["records"]]
        m = re.match(r"\{\n( +)", raw)
        open(f, "w").write(json.dumps(doc, ensure_ascii=False, indent=len(m.group(1)) if m else None) + ("\n" if raw.endswith("\n") else ""))
    PD.write(des)
    print(len(mine), "written")


def main(a):
    if a[0] == "check":
        return check(a[1:])
    if a[0] == "apply":
        apply(a[1:])
    elif a[0] == "tricks":
        for i, (_, s) in sheets().items():
            if s.get("trick"):
                print(i, "|", s["name"], "|", " | ".join(str(s["trick"].get(k)) for k in PD.TRICK))
    elif a[0] == "draw":
        print(O.sheet([(s["name"], s["outline"]) for s in json.load(open(a[1]))["places"]], Path(a[1]).stem, Path(a[2])))
    elif a[0] == "page":
        page(a[1], a[2])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
