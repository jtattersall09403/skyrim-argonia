"""`python -m tools.places rulings <place> [words]`: a place's standing rulings and the ones for every place, short.
`python -m tools.places rulings --audit`: every owner item or ruling section that names a drafted place is cited by
a rulings row (the gate's coverage check).

The rows. `newworld/places/<place>/rulings.jsonl` holds the owner's standing rulings about that place, and
`newworld/places/rulings.jsonl` those for every place, one JSON row each:

  id       a short name
  words    the owner's words, or the ruling as recorded
  source   where it was said: "#118 item 41", "#80, 2026-11-20", "owner-rulings 2026-12-03"
  touches  the words of the pieces it is about ("stone", "gate", "arch"); a piece added or swapped whose words or
           material meet one is shown the row at once by the look verbs
  rule     optional, the machine rule the draft check and the built check hold every piece to:
           {"ban": {"material": "built-stone", "kinds": [...]}, "except": [model or id words], "space": "exterior"}
           {"ban": {"kit_named": "<pattern>"}}   a model a kit made whose own name matches (a kit's stand-in left standing)
           {"require": {"words": [...]}, "space": "exterior"}

A piece's material comes from the textures it is drawn with (its model's, after the base's own swaps), read from the
asset converter's record of the model; its name only where no texture can be read.
"""
from __future__ import annotations

import os
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld" / "places"
SHARED = PLACES / "rulings.jsonl"
MAPS = re.compile(r"_(n|m|g|s|e|p|sk|msn|em|rim|b)\.dds$", re.I)   # normal, glow, specular and the like: not a surface
NATURAL = re.compile(r"(^|/)(landscape|rocks?|caves?|mountains?|cliffs?)/|mountainslab|boulder", re.I)
KIT_MADE = re.compile(r"ArgoniaKit[A-Za-z0-9]+_(.+)$")   # kit_intake.statics: ArgoniaKit<Namespace>_<the kit's own name>
MATERIALS = {
    "built-stone": re.compile(r"stone|brick|cobble|masonry|marble|granite|flagstone|castlewall|stoneblock|ashlar", re.I),
}


def read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def load(place: str | None, places: Path = PLACES) -> list[dict]:
    """The place's rows (each marked `place`) and then the shared rows (marked `place: "*"`)."""
    own = [dict(r, place=place) for r in read(places / place / "rulings.jsonl")] if place else []
    return own + [dict(r, place="*") for r in read(places / "rulings.jsonl")]


def diffuse(model: str | None, key: str | None = None) -> list[str] | None:
    """The surface textures a base is drawn with (its swaps applied), or None when they cannot be read here."""
    if not model:
        return None
    try:
        from tools.places import assets
        alt = key if key and assets.swap_of(key) else None
        tex = assets.mesh_info(model, alt=alt).get("textures")
    except Exception:   # no converter on this machine (no numpy), or an unreadable model: fall back to the name
        return None
    return [t for t in tex or [] if not MAPS.search(t)]


def materials(model: str | None, key: str | None = None, edid: str | None = None, tex=diffuse) -> set[str]:
    """The materials a piece is made of: a material counts when one of its surface textures is of it (natural rock
    and ground textures are never built stone). With no readable texture, the model's path and editor id say."""
    got = tex(model, key) if callable(tex) else tex
    names = [t for t in got if not NATURAL.search(t)] if got is not None else [f"{model or ''} {edid or ''}"]
    return {m for m, rx in MATERIALS.items() if any(rx.search(n.rsplit("/", 1)[-1] if got is not None else n) for n in names)}


def _words(*s) -> str:
    return " ".join(str(x or "") for x in s).lower()


def breaks(rule: dict, piece: dict, mats: set[str]) -> bool:
    """Whether one piece {id, model, edid, kind, space} breaks a ban rule."""
    ban = rule.get("ban") or {}
    if not ban or (rule.get("space") and piece.get("space", "exterior") != rule["space"]):
        return False
    if ban.get("kinds") and piece.get("kind") not in ban["kinds"]:
        return False
    w = _words(piece.get("id"), piece.get("model"), piece.get("edid"))
    if any(x.lower() in w for x in rule.get("except") or []):
        return False
    if ban.get("kit_named"):
        made = KIT_MADE.match(piece.get("edid") or "")
        return bool(made and re.search(ban["kit_named"], made.group(1)))
    return ban.get("material") in mats if ban.get("material") else False


def faults(rows: list[dict], pieces: list[dict], tex=diffuse) -> list[str]:
    """Every piece that breaks a machine rule, and every required thing missing; pieces are
    {id, base, model, edid, kind, space}."""
    bad, cache = [], {}
    for r in rows:
        rule = r.get("rule") or {}
        if rule.get("ban"):
            for p in pieces:
                if rule["ban"].get("kit_named"):   # told by its name: no texture is read
                    if breaks(rule, p, set()):
                        bad.append(f"{p['id']}: breaks ruling {r['id']} ({r.get('source')}): {p.get('edid')} is a kit's "
                                   f"own model: {r['words']}")
                    continue
                k = (p.get("base"), p.get("model"))
                if k not in cache:
                    cache[k] = materials(p.get("model"), p.get("base"), p.get("edid"), tex)
                if breaks(rule, p, cache[k]):
                    bad.append(f"{p['id']}: breaks ruling {r['id']} ({r.get('source')}): {p.get('edid')} "
                               f"({p.get('model')}) is {', '.join(sorted(cache[k]))}")
        if rule.get("require"):
            want = [w.lower() for w in rule["require"].get("words") or []]
            if not any(all(w in _words(p.get("id"), p.get("model"), p.get("edid")) for w in want) for p in pieces
                       if not rule.get("space") or p.get("space", "exterior") == rule["space"]):
                bad.append(f"ruling {r['id']} ({r.get('source')}): nothing placed is {' '.join(want)}")
    return bad


def touching(rows: list[dict], piece: dict, tex=diffuse) -> list[dict]:
    """The rows a piece being added or swapped in touches: any it breaks first, then those whose words it meets."""
    mats = materials(piece.get("model"), piece.get("base"), piece.get("edid"), tex)
    w = _words(piece.get("id"), piece.get("model"), piece.get("edid"), piece.get("kind"), *mats)
    out = []
    for r in rows:
        if breaks(r.get("rule") or {}, piece, mats):
            out.append(dict(r, breaks=True))
        elif any(t.lower() in w for t in r.get("touches") or []):
            out.append(r)
    return sorted(out, key=lambda r: not r.get("breaks"))


def line(r: dict) -> str:
    return f"{'BREAKS ' if r.get('breaks') else ''}[{r['place']}] {r['id']}: {r['words']} ({r.get('source')})"


def catalogue(keys: set[str]) -> dict[str, dict]:
    from tools.places.draft import io
    return io.catalogue_bases(keys)


def place_pieces(place: str, places: Path = PLACES) -> list[dict]:
    """Every standing piece of a place's files, with its base's model, editor id and kind from the catalogue."""
    out = []
    for f in sorted((places / place / "spaces").glob("*/refs.jsonl")):
        out += [dict(r, space=f.parent.name) for r in read(f) if not r.get("removed") and r.get("base")]
    cat = catalogue({p["base"] for p in out})
    return [{"id": p["id"], "base": p["base"], "space": p["space"], "model": (cat.get(p["base"]) or {}).get("model"),
             "edid": (cat.get(p["base"]) or {}).get("edid"), "kind": p.get("kind") or (cat.get(p["base"]) or {}).get("kind")}
            for p in out]


def check_place(place: str, places: Path = PLACES, pieces: list[dict] | None = None, tex=diffuse,
                open_of=None) -> list[str]:
    rows = load(place, places)
    if not any((r.get("rule") or {}) for r in rows):
        return []
    bad = faults(rows, place_pieces(place, places) if pieces is None else pieces, tex)
    for r in rows:
        if (r.get("rule") or {}).get("open_glaze"):
            bad += glaze_faults(place, r, places, open_of)
    return bad


GLAZE_OWED = "glaze_owed.jsonl"


def _glaze_cached(place: str, space: str, places: Path, open_of) -> list[dict]:
    """room_open_glaze, kept per room by the room's own files and the measuring code, in one store every worktree
    shares (~/.argonia/state/glaze): a lane's check measures only the rooms its change touched (a room took 17 s, and
    a fresh worktree measured all 54 of Helstrom's, 15 minutes of every lane check)."""
    import hashlib
    sdir = places / place / "spaces" / space
    h = hashlib.sha256()
    for f in (sdir / "refs.jsonl", sdir / "space.json", Path(__file__).with_name("surfaces.py")):
        h.update(f.read_bytes() if f.exists() else b"-")
    key = h.hexdigest()[:20]
    store = Path(os.environ.get("ARGONIA_GLAZE_STORE") or Path.home() / ".argonia" / "state" / "glaze")
    cache = store / place / f"{space}.{key}.json"
    if open_of is None and cache.exists():
        try:
            return json.loads(cache.read_text())["open"]
        except (OSError, ValueError, KeyError):
            pass
    if open_of is None:
        from tools.places.interiors import room_open_glaze as open_of_room
    op = (open_of or open_of_room)(place, space)
    if open_of is None:
        cache.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps({"key": key, "open": op}))
        os.replace(tmp, cache)
    return op


def glaze_faults(place: str, row: dict, places: Path = PLACES, open_of=None) -> list[str]:
    """Every room of a place with a patch of plain glaze a player can see wider than the rule's limit (what a faced
    wall leaves at its edges stays under it), or any open glaze round a door (surfaces.by_doors: the first thing a
    player sees of a room, so a faced wall is boarded to its frames). A room in the place's glaze_owed.jsonl is owed
    to its cure and passes until it is faced, when its row must go; a room not listed fails."""
    lim = float(row["rule"]["open_glaze"].get("max_patch_m2", 1.5))
    owed = {r["space"]: r for r in read(places / place / GLAZE_OWED)}
    sdir = places / place / "spaces"
    bad = []
    for d in sorted(p for p in sdir.iterdir() if p.is_dir() and p.name != "exterior") if sdir.exists() else []:
        op = _glaze_cached(place, d.name, places, open_of)
        big = [p for p in op if p["m2"] > lim]
        tot = round(sum(p["m2"] for p in op), 2)
        o = owed.get(d.name)
        if o:                  # owed to its cure: the facing pass that deletes its row
            continue
        for p in [p for p in op if p.get("door") and p not in big][:1]:
            where = ", ".join(f"{k} {v[0]} to {v[1]}" for k, v in p.items() if k in "xyz" and isinstance(v, list))
            bad.append(f"room {d.name}: breaks ruling {row['id']} ({row.get('source')}): plain glaze round door "
                       f"{p['door']}, {p['m2']} m2 facing {p['faces']} at {p['at']} ({where}): board the wall up to "
                       f"the frame at both sides and over its head (place-interiors, Walls of one colour)")
        if big:
            p = big[0]
            where = ", ".join(f"{k} {v[0]} to {v[1]}" for k, v in p.items() if k in "xyz" and isinstance(v, list))
            bad.append(f"room {d.name}: breaks ruling {row['id']} ({row.get('source')}): {len(big)} patch(es) of plain "
                       f"glaze a player sees, {tot} m2 open; the largest {p['m2']} m2 facing {p['faces']} at {p['at']} "
                       f"({where}); face it (place-interiors, Walls of one colour)")
    return bad


def for_bases(place: str, bases: list[str], why_ids: list[str] | None = None) -> list[str]:
    """The lines the look verbs print for pieces added or swapped in: each row they break or touch, once."""
    rows = load(place)
    cat = catalogue(set(bases))
    seen, out = set(), []
    for i, b in enumerate(bases):
        c = cat.get(b) or {}
        piece = {"id": (why_ids or [""] * len(bases))[i], "base": b, "model": c.get("model"), "edid": c.get("edid"),
                 "kind": c.get("kind"), "space": "exterior"}
        for r in touching(rows, piece):
            k = (r["place"], r["id"], bool(r.get("breaks")))
            if k not in seen:
                seen.add(k)
                out.append(line(r) + (f" <- {c.get('edid') or b}" if r.get("breaks") else ""))
    return out


# ---------- the coverage audit ----------

def place_names(places: Path = PLACES) -> dict[str, list[str]]:
    """Each drafted place's id and the names prose uses for it (its STATE.md title, its rulings rows' `names`)."""
    from tools.places import variant
    out = {}
    for p in variant.game_places(places):
        names = {p}
        st = places / p / "STATE.md"
        if st.exists():
            m = re.match(r"#\s*([^(:\n]+?)\s*(\(|:)", st.read_text(encoding="utf-8"))
            if m and m.group(1).strip().lower() != p:
                names.add(m.group(1).strip())
        for r in read(places / p / "rulings.jsonl"):
            names |= set(r.get("names") or [])
        out[p] = sorted(names)
    return out


def _cites(rows: list[dict], issue: int, k: int | None = None, date: str | None = None) -> bool:
    for r in rows:
        s = str(r.get("source") or "")
        if k is not None and re.search(rf"#{issue}\b[^;]*\bitems? [\d, ]*\b{k}\b", s):
            return True
        if k is None and date and date in s:
            return True
        if any(c == f"#{issue}.{k}" for c in r.get("covers") or []) or (date and f"rulings {date}" in (r.get("covers") or [])):
            return True
    return False


SINCE = "2026-12-03"   # the audit holds what is recorded from the day the rulings rows began; earlier is the seed


def audit(places: Path = PLACES, items: Path = ROOT / "docs" / "owner-items.jsonl",
          rulings_md: Path = ROOT / "docs" / "owner-rulings.md", since: str = SINCE) -> list[str]:
    """An owner item marked done, or a dated ruling section, recorded on or after `since`, that names a drafted
    place by a whole name, and that no rulings row of that place or the shared file cites (`source` naming the issue
    and item or the section's date, or `covers` listing "#N.K" or "rulings <date>"). A one-off fault the owner
    reported is not a standing ruling: its ledger row is marked `one_off` (owner_inbox.py --item-add/--item-state
    --one-off) and needs no rulings row."""
    names = place_names(places)
    shared = read(places / "rulings.jsonl")
    rx = {p: re.compile(r"\b(" + "|".join(re.escape(n) for n in ns) + r")\b", re.I) for p, ns in names.items()}
    bad = []
    for it in read(items):
        if it.get("kind") != "item" or it.get("state") != "done" or it.get("one_off") or str(it.get("date") or "") < since:
            continue
        for p, r in rx.items():
            if r.search(it.get("item") or "") and not _cites(read(places / p / "rulings.jsonl") + shared, it["issue"], it["k"]):
                bad.append(f"#{it['issue']} item {it['k']} names {p} and no rulings row cites it "
                           f"(newworld/places/{p}/rulings.jsonl: source \"#{it['issue']} item {it['k']}\")")
    text = rulings_md.read_text(encoding="utf-8") if rulings_md.exists() else ""
    for m in re.finditer(r"^## (\d{4}-\d{2}-\d{2})[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M):
        date, body = m.group(1), m.group(2)
        if date < since:
            continue
        for p, r in rx.items():
            if r.search(body) and not _cites(read(places / p / "rulings.jsonl") + shared, 0, None, date):
                bad.append(f"the ruling section of {date} names {p} and no rulings row cites {date}")
    for f in [places / "rulings.jsonl", *sorted(places.glob("*/rulings.jsonl"))]:   # a machine rule is an object
        for r in read(f):
            if "rule" in r and not isinstance(r["rule"], dict):
                bad.append(f"{f.relative_to(places)}: {r.get('id')}: its rule is {type(r['rule']).__name__}, not an "
                           f"object ({{\"ban\": ...}} or {{\"require\": ...}}): a check that tests it is said in `note`")
    return sorted(set(bad))


def new_rule_faults(base: str, places: Path = PLACES) -> list[str]:
    """A machine rule a ruling row gains (new, or its rule changed since `base`) holds at once in every place it
    reaches, or the place's findings are owed in the same change: each place failing it is listed. 2026-12-08: a rule
    landed with places that broke it and nothing owing them."""
    import subprocess
    def at_base(rel: str) -> list[dict]:
        out = subprocess.run(["git", "-C", str(ROOT), "show", f"{base}:{rel}"], capture_output=True, text=True).stdout
        return [json.loads(x) for x in out.splitlines() if x.strip()]
    from tools.places import variant
    every = variant.game_places(places)
    bad = []
    for f in [places / "rulings.jsonl", *sorted(places.glob("*/rulings.jsonl"))]:
        rel = str(f.relative_to(ROOT))
        was = {r.get("id"): r.get("rule") for r in at_base(rel)}
        new = [r for r in read(f) if r.get("rule") and r.get("rule") != was.get(r.get("id"))]
        if not new:
            continue
        reach = every if f.parent == places else [f.parent.name]
        for pid in reach:
            rows = [dict(r, place=pid if f.parent != places else "*") for r in new]
            got = faults(rows, place_pieces(pid, places))
            for r in rows:
                if (r.get("rule") or {}).get("open_glaze"):
                    got += glaze_faults(pid, r, places)
            bad += [f"{pid}: {g}" for g in got]
    return bad


def main(argv: list[str]) -> int:
    if argv[:1] == ["--new-rules"] and len(argv) == 2:
        bad = new_rule_faults(argv[1])
        for b in bad:
            print("FAIL", b)
        if bad:
            print("rulings: a new machine rule lands with its places cured or their findings owed in this change "
                  "(a room rule: its glaze_owed.jsonl row), never with places that break it")
        return 1 if bad else 0
    if argv[:1] == ["--audit"]:
        bad = audit()
        sys.path.insert(0, str(ROOT / "tooling"))
        import rulings_recall  # every ruling is indexed for the recall hook the day it is recorded
        bad += rulings_recall.audit()
        for b in bad:
            print("FAIL", b)
        print(f"rulings audit: {'PASS' if not bad else f'{len(bad)} uncited'}")
        return 1 if bad else 0
    if argv[:1] == ["--check"] and len(argv) == 2:
        bad = check_place(argv[1])
        for b in bad:
            print("FAIL", b)
        print(f"rulings check {argv[1]}: {'PASS' if not bad else f'{len(bad)} pieces break a ruling'}")
        return 1 if bad else 0
    if not argv or argv[0] in ("-h", "--help"):
        print("usage: python -m tools.places rulings <place> [words] | --check <place> | --audit")
        return 0 if argv else 2
    place, words = argv[0], [w.lower() for w in argv[1:]]
    if place != "*" and not (PLACES / place).is_dir():
        print(f"no place {place!r}", file=sys.stderr)
        return 2
    rows = load(None if place == "*" else place)
    for r in rows:
        if all(w in _words(r["id"], r["words"], *(r.get("touches") or [])) for w in words):
            print(line(r) + ("  [machine rule]" if r.get("rule") else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
