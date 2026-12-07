"""The like-for-like swap pass's eyes on the asset pool (place-adapt, The swap pass): what a drafted space holds, by
base, with the culture its pieces read as; and for one piece, the held pieces that could stand in its place, ranked by
function, size and culture, with their thumbnails on one contact sheet beside the original. The tool proposes; the
drafter looks at each candidate and at the piece in place, and swaps by hand (`look <place> swap <piece> <base>`).

  python -m tools.places swap <place> survey [--space S] [--sheet]
        every base in the space: count, kind, culture, size (m), editor id; --sheet draws the foreign-culture ones
  python -m tools.places swap <place> candidates <piece id | base key | editor id> [--space S] [--text "<words>"]
        [--n 12] [--tol 0.45] [--wealth rich|middle|poor] [--sheet]
        the held pieces of the same function and like size, native first, never Nordic or of another foreign culture;
        for a bed, also the beds without fur graded by wealth (own_bases.BEDS), the household's band and the bed's
        size first

The size here is the catalogue's model bounds: a first reject only. The swap itself measures the two meshes (the
look verb's footprint and seat), and the eye judges the fit in place.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter

UNITS_PER_M = 70.0
# The plugins whose pieces read as the marsh's own, best first (tools/places/draft/io.py STYLE_ORDER without Skyrim).
NATIVE = ("Black Marsh.esm", "Black Marsh North.esp", "King of the Murkmire.esp", "XanmeerResources.esp",
          "Here There Be Monsters - Curse of Cipactli.esp", "Here There Be Monsters.esp")
# Cultures a piece can plainly read as, from its model folder and editor id (a guess for the survey; the eye decides).
CULTURES = (
    ("imperial", re.compile(r"imperial|/imp[a-z]*\d|^Imp[A-Z]|legion|/fort/|castle", re.I)),
    ("orcish", re.compile(r"orcfurniture|/orc[a-z]*\d|^Orc[A-Z]|orclonghouse|stronghold", re.I)),
    ("dwemer", re.compile(r"dwemer|/dwe[a-z]*\d|^Dw[ea][A-Z]|dwarf", re.I)),
    ("nordic", re.compile(r"^HH[A-Z]|highhrothgar", re.I)),
    ("fur", re.compile(r"fur(?!n)|pelt|hide(?!out)|^Bedroll\d|clutter/bedroll", re.I)),
)
FOREIGN = {"nordic", "imperial", "orcish", "dwemer"}
SKIP_KINDS = {"marker", "other", "light", "plant", "actor", "npc"}


def culture(row: dict) -> str:
    """nordic, imperial, orcish, dwemer, fur (a fur or hide piece: Nordic in look wherever it comes from), native (one
    of the marsh's own plugins) or neutral."""
    from tools.places.check import is_nordic
    from tools.places.own_bases import BEDS, FUR_BED_MODELS
    model, edid = str(row.get("model") or ""), str(row.get("edid") or "")
    if row.get("nordic") or is_nordic(model, edid):
        return "nordic"
    if model.lower().replace("\\", "/") in FUR_BED_MODELS and row.get("key") not in BEDS:
        return "fur"   # a held bed whose cover is pelt parts; ours of the same model wear cloth
    for name, rx in CULTURES:
        if rx.search(model) or rx.search(edid):
            return name
    if row.get("plugin") in NATIVE:
        return "native"
    return "neutral"


def size(row: dict) -> list[float]:
    """Width, depth and height in metres from the catalogue's model bounds (largest plan side first)."""
    b = row.get("bounds") or [[0, 0, 0], [0, 0, 0]]
    w, d, h = (abs(b[1][i] - b[0][i]) for i in range(3))
    w, d = max(w, d), min(w, d)
    return [round(w / UNITS_PER_M, 2), round(d / UNITS_PER_M, 2), round(h / UNITS_PER_M, 2)]


def size_gap(a: dict, b: dict) -> float:
    """How far b's size is from a's: the largest relative difference of width, depth and height (0 is the same)."""
    sa, sb = size(a), size(b)
    return max(abs(x - y) / max(x, y, 0.05) for x, y in zip(sa, sb))


FAMILIES = (   # what a piece is for, read from its editor id and in-game name: a swap stays in its family
    ("bed", r"bed|hammock|hay ?pile|mat\b"), ("light", r"lantern|lamp|candle|torch|sconce|brazier|chandelier"),
    ("seat", r"chair|stool|bench|throne"), ("table", r"table|counter|desk"), ("shelf", r"shelf|shelves|rack"),
    ("store", r"chest|dresser|wardrobe|cupboard|cabinet"), ("basket", r"basket"), ("barrel", r"barrel|keg"),
    ("crate", r"crate|box"), ("sack", r"sack|bag"), ("pot", r"pot|urn|jar|vase"), ("rug", r"rug|carpet|pelt"),
    ("banner", r"banner|tapestry"), ("tent", r"tent"), ("door", r"door|gate"),
)
FUNCTION_KEYWORDS = re.compile(r"^(Furniture|Crafting|WICrafting|isCooking)")


def family(row: dict) -> str | None:
    """The family a piece belongs to (FAMILIES), or None."""
    t = re.sub(r"([a-z])([A-Z])", r"\1 \2", f"{row.get('edid') or ''} {row.get('name') or ''}").lower()
    for name, rx in FAMILIES:
        if re.search(rx, t):
            return name
    return None


def same_function(a: dict, b: dict) -> bool:
    """b does what a does. Furniture keeps its furniture keyword (a bed for a bed, a bedroll for a bedroll: the game
    keys lying and sitting on it); a light record is swapped only for a light record, and a lantern static for a
    lantern static (the swap carries its light with it); anything else stays in its family (a basket for a basket),
    or its record type when it has none; a piece people walk on keeps its walking top (io.keeps_function)."""
    from tools.places.draft.io import keeps_function
    ka = {k for k in a.get("keywords") or [] if FUNCTION_KEYWORDS.match(k)}
    kb = {k for k in b.get("keywords") or [] if FUNCTION_KEYWORDS.match(k)}
    if (ka or kb) and (not (ka & kb) or a.get("type") != b.get("type")):
        return False
    if (a.get("type") == "LIGH") != (b.get("type") == "LIGH"):
        return False
    fa, fb = family(a), family(b)
    if fa and fa != fb:
        return False
    if not fa and (a.get("type") or "") != (b.get("type") or ""):
        return False
    return keeps_function(a, b)


def rank(orig: dict, pool: list[dict], tol: float = 0.45, n: int = 12) -> list[dict]:
    """The candidates for orig out of pool (catalogue rows, best search hits first): same function, within tol of its
    size, never Nordic or of another foreign culture; native plugins first, then the closer size, then search order.
    Each row carries its culture, size, size_gap and why it ranks where it does."""
    out = []
    for i, r in enumerate(pool):
        if r.get("key") == orig.get("key") or ((r.get("model") or "").lower() == (orig.get("model") or "").lower()
                                               and r.get("alt_tex") == orig.get("alt_tex")):
            continue
        c = culture(r)
        if c in FOREIGN or c == "fur" or not same_function(orig, r):
            continue
        g = size_gap(orig, r)
        if g > tol:
            continue
        out.append(dict(r, culture=c, size=size(r), size_gap=round(g, 2), _order=(0 if c == "native" else 1, round(g, 1), i)))
    out.sort(key=lambda r: r["_order"])
    got, models = [], set()
    for r in out:   # one candidate per look: a bedroll's left, right and muddy copies are one look
        r.pop("_order")
        m = ((r.get("model") or r["key"]).lower(), json.dumps(r.get("alt_tex"), sort_keys=True))
        if m not in models:
            models.add(m)
            got.append(r)
    return got[:n]


BANDS = ("rich", "middle", "poor")


def bed_size(row: dict) -> str:
    """single or double, from the bed's width across its foot (the model's x extent: 1.7 to 2.5 m a single, 3.3 m
    and more a double)."""
    b = row.get("bounds") or [[0, 0, 0], [0, 0, 0]]
    return "double" if abs(b[1][0] - b[0][0]) >= 200 else "single"


def graded_beds(orig: dict, bases: dict, wealth: str | None = None) -> list[dict]:
    """The marsh's beds without fur, graded by wealth (own_bases.BEDS and HELD_BEDS), for a bed being swapped: those of
    the asked band (every band when none), the original's size first (a double for a double), then rich to poor."""
    from tools.places.own_bases import BEDS, HELD_BEDS
    want = bed_size(orig)
    out = []
    for k, g in {**BEDS, **HELD_BEDS}.items():
        if k not in bases or (wealth and g["wealth"] != wealth):
            continue
        out.append(dict(bases[k], culture=culture(bases[k]), size=size(bases[k]), wealth=g["wealth"], bed=g["size"],
                        cloth=g.get("cloth"), _o=(g["size"] != want, BANDS.index(g["wealth"]))))
    out.sort(key=lambda r: r.pop("_o"))
    return out


MARKER_KINDS = {1: "sit", 2: "sleep", 4: "lean"}


def markers(model: str | None, read=None) -> list[dict] | None:
    """The furniture markers in a model (its BSFurnitureMarkerNode): what a person does there (sit, sleep, lean), the
    heading and the entry sides as a bit field; [] for a model with none, None when the model cannot be read. A bed
    or bedroll swapped in must keep a sleep marker, a chair a sit marker: without one nobody can use it."""
    import struct
    from tools.navmesh.nif import Nif
    if read is None:
        from tools.places.assets import resolve
        r = resolve.default()

        def read(m):
            return r.read(m) or r.read("meshes/" + m)
    try:
        b = read(str(model or "").replace("\\", "/").lower())
        n = Nif(b) if b else None
    except (ValueError, struct.error, OSError):
        n = None
    if n is None:
        return None
    out = []
    for i, t in enumerate(n.types):
        if t == "BSFurnitureMarkerNode":
            o = n.offsets[i]
            for j in range(n.u32(o + 4)):
                at = o + 8 + 20 * j
                kind, entry = struct.unpack_from("<HH", b, at + 16)
                out.append({"kind": MARKER_KINDS.get(kind, str(kind)), "heading": round(n.f(at + 12), 3), "entry": entry})
    return out


def keeps_markers(old: list | None, new: list | None) -> bool | None:
    """Whether a swapped-in model still lets a person do what the old one did: every kind of marker the old model
    had, the new has. None when either cannot be read."""
    if old is None or new is None:
        return None
    return {m["kind"] for m in old} <= {m["kind"] for m in new}


def _bases() -> dict:
    from tools.places.draft_bundle import catalogue
    return catalogue()


def _scene(place: str, space: str):
    from tools.places.look.scene import Scene
    return Scene(place, space=space)


def survey_rows(pieces: list[dict], bases: dict) -> list[dict]:
    """Every base the pieces use, once: count, kind, culture, size, editor id, foreign cultures first."""
    n = Counter(p["base"] for p in pieces if p.get("base"))
    rows = []
    for k, c in n.items():
        b = bases.get(k) or {"key": k}
        kind = b.get("kind") or next((p.get("kind") for p in pieces if p.get("base") == k), None)
        if kind in SKIP_KINDS:
            continue
        rows.append({"key": k, "edid": b.get("edid"), "kind": kind, "count": c, "culture": culture(b),
                     "size": size(b), "model": b.get("model")})
    rank_c = {"nordic": 0, "fur": 1, "imperial": 2, "orcish": 3, "dwemer": 4, "neutral": 5, "native": 6}
    rows.sort(key=lambda r: (rank_c.get(r["culture"], 9), -r["count"], r["edid"] or ""))
    return rows


def resolve_orig(name: str, pieces: list[dict], bases: dict) -> dict:
    """A piece id (or its last characters), a base key or an editor id, to its catalogue row."""
    if name in bases:
        return bases[name]
    for p in pieces:
        if p["id"] == name or p["id"].endswith(name):
            return bases.get(p["base"]) or {"key": p["base"], "edid": p.get("edid"), "model": p.get("model")}
    hit = [b for b in bases.values() if b.get("edid") == name]
    if hit:
        return hit[0]
    raise SystemExit(f"{name!r} is no piece of the space, base key or editor id")


@__import__("tools.places.heavy_lock", fromlist=["heavy_main"]).heavy_main("swap")
def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places swap")
    ap.add_argument("place")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("survey")
    s.add_argument("--space", default="exterior")
    s.add_argument("--sheet", action="store_true")
    c = sub.add_parser("candidates")
    c.add_argument("piece")
    c.add_argument("--space", default="exterior")
    c.add_argument("--text")
    c.add_argument("--n", type=int, default=12)
    c.add_argument("--tol", type=float, default=0.45)
    c.add_argument("--wealth", choices=BANDS, help="for a bed: the household's wealth band (place-people)")
    c.add_argument("--sheet", action="store_true")
    a = ap.parse_args(argv)
    bases = _bases()
    sc = _scene(a.place, a.space)
    if a.cmd == "survey":
        rows = survey_rows(sc.pieces, bases)
        for r in rows:
            print(f"{r['culture']:8} {r['count']:3}  {r['kind'] or '':10} {r['size']}  {r['key']}  {r['edid']}")
        if a.sheet:
            from tools.places.search import sheet
            keys = [r["key"] for r in rows if r["culture"] not in ("native", "neutral")][:48]
            if keys:
                print(sheet.make(None, keys, len(keys), None))
        return 0
    orig = resolve_orig(a.piece, sc.pieces, bases)
    from tools.places.search.index import Index
    text = a.text or " ".join(x for x in (family(orig), orig.get("name"), orig.get("edid")) if x)
    hits = Index.open().query(text, limit=600)
    pool = [dict(bases.get(h["key"]) or h, look=h.get("look")) for h in hits]
    kw = {k for k in orig.get("keywords") or [] if FUNCTION_KEYWORDS.match(k)}
    if kw:   # furniture: every held base with its keyword is a candidate, found or not by the words
        seen = {p["key"] for p in pool}
        from tools.places.search.sheet import hits_for_keys
        more = [b["key"] for b in bases.values() if b["key"] not in seen and kw & set(b.get("keywords") or [])]
        pool += [dict(bases[k], look=h.get("look")) for k, h in zip(more, hits_for_keys(more))]
    got = rank(orig, pool, a.tol, a.n)
    print(json.dumps({"original": {"key": orig.get("key"), "edid": orig.get("edid"), "culture": culture(orig),
                                   "size": size(orig)}, "query": text}))
    for r in got:
        print(f"{r['culture']:8} gap {r['size_gap']:.2f} {r['size']}  {r['key']}  {r.get('edid')}  {r.get('look') or ''}")
    beds = graded_beds(orig, bases, a.wealth) if family(orig) == "bed" else []
    if beds:   # a bed: the graded beds without fur, the household's band first (place-adapt, the swap pass)
        print(f"beds without fur{' for a ' + a.wealth + ' household' if a.wealth else ''} (a {bed_size(orig)} first):")
        for r in beds:
            print(f"{r['wealth']:6} {r['bed']:6} {r['size']}  {r['key']}  {r.get('edid')}")
    if a.sheet and (got or beds):
        from tools.places.search import sheet
        keys = [orig["key"]] + [r["key"] for r in got] + [r["key"] for r in beds if r["key"] not in {x["key"] for x in got}]
        print(sheet.make(None, keys, len(keys), None))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
