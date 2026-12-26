"""People's looks (docs/design/appearances.md): the profile hierarchy, each person's own look (`person_look`, which
the place build puts into the plan and People.cs writes into the record; tools/places/faces.py has it baked) and its
check (`look_findings`). The pool resolver below (`resolve_place`, `template_look`) is kept for a look template a
place may share.

A person resolves from who they are, never from where they live: race, then their people (Naga, Paatru) or their
culture (`culture_id`, their origin), then their household, then themselves. The result is a look template: one of a
pool per (race, culture, sex), chosen by a stable hash of the person's id, never one another member of their
household holds, and never one another person of the same place holds while the pool has a free one. The template's
own look (head set, markings, palette, complexion, weight) is resolved from the merged profile by the template's own
seed, so the same template always looks the same and every person on it looks like it (they take it whole by Use
Traits: head, body, weight and baked face together).

    python -m tools.places.looks <place_id>     # each person's template and its look
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILES = ROOT / "newworld" / "sources" / "looks" / "profiles.json"
PEOPLE = ROOT / "newworld" / "sources" / "people"
KEYS = ("heads", "hair", "markings", "palette", "weight", "complexion", "age", "skin")


def load(path: Path = PROFILES) -> dict:
    return json.loads(path.read_text())


def _seed(*parts: str) -> int:
    return int(hashlib.sha256("|".join(parts).encode()).hexdigest()[:12], 16)


def _pick(choices: dict, seed: int) -> str:
    total = sum(choices.values())
    x = seed % total
    for name, w in sorted(choices.items()):
        if x < w:
            return name
        x -= w
    raise AssertionError


def _within(rng: list, seed: int) -> float:
    lo, hi = rng
    return round(lo + (hi - lo) * ((seed % 1000) / 999), 2)


def profile(cfg: dict, race: str, culture: str | None, people: str | None = None) -> dict:
    """The merged profile: province, then race, then culture, then a people (Naga) over it; each level names only what
    it changes."""
    out = {k: v for k, v in cfg["province"].items()}
    for level in (cfg["races"].get(race), cfg["cultures"].get(culture or "") if race == "ArgonianRace" else None,
                  cfg.get("peoples", {}).get(people or "")):
        for k, v in (level or {}).items():
            if k in KEYS or k == "unplaceable":
                out[k] = v
    return out


def template_look(cfg: dict, race: str, culture: str | None, sex: str, index: int, people: str | None = None) -> dict:
    """What look template `index` of a pool is: every choice drawn from the merged profile by the template's seed."""
    p = profile(cfg, race, culture, people)
    tid = f"{race}/{people or culture or '-'}/{sex}/{index}"
    look = {"template": tid, "race": race, "sex": sex}
    for k in ("heads", "hair", "markings", "palette", "age"):
        if k in p:
            look[k] = _pick(p[k], _seed(tid, k))
    for k in ("weight", "complexion"):
        look[k] = _within(p[k], _seed(tid, k))
    look["skin"] = p.get("skin")
    return look


def resolve_place(cfg: dict, persons: list[dict]) -> dict[str, dict]:
    """Each person's look template: {person id: look}. A person row: {id, race, sex, culture_id, household: {id},
    people?}. Deterministic; no two of a household share a template, nor two of the place while the pool has room."""
    size = cfg["pool"]["default"]
    used_place: dict[tuple, set] = {}
    used_house: dict[tuple, set] = {}
    out = {}
    for p in sorted(persons, key=lambda r: r["id"]):
        race, sex = p.get("race") or "ArgonianRace", p.get("sex") or "male"
        culture, people = p.get("culture_id"), p.get("people")
        pool = (race, people or culture, sex)
        hid = (p.get("household") or {}).get("id") or p["id"]
        taken_h = used_house.setdefault((hid,) + pool, set())
        taken_p = used_place.setdefault(pool, set())
        start = _seed(p["id"]) % size
        order = [(start + i) % size for i in range(size)]
        free = [i for i in order if i not in taken_h and i not in taken_p] or [i for i in order if i not in taken_h] or order
        i = free[0]
        taken_h.add(i)
        taken_p.add(i)
        out[p["id"]] = template_look(cfg, race, culture, sex, i, people)
    return out


PARTS = ROOT / "newworld" / "sources" / "looks" / "race_parts.json"
MARKING_MASKS = {"stripes": ("Paint",), "neck": ("Neck",), "brow": ("Forehead",), "warpaint": ("Paint",)}
MORPH_BAND = (0.2, 0.8)   # morphs drawn from the middle of what the race's own people span, never its extremes


def load_parts(path: Path = PARTS) -> dict:
    return json.loads(path.read_text())


def _u(seed: int) -> float:
    return (seed % 100003) / 100002


def _nearest(presets: list[dict], rgb: list[int]) -> dict:
    live = [p for p in presets if p.get("rgb") and p["value"] > 0]
    return min(live, key=lambda p: sum((a - b) ** 2 for a, b in zip(p["rgb"], rgb)))


def _hair_set(race: str, parts: list[dict], cats: list[str], cat: str) -> list[dict]:
    """The head parts of one of our head-set names: Argonian crests split in edid order into the race profile's
    sets; other races' hair by its edid (long, short), bald none."""
    if race == "ArgonianRace":
        n = len(cats)
        i = cats.index(cat) if cat in cats else 0
        chunk = parts[i * len(parts) // n:(i + 1) * len(parts) // n]
        return chunk or parts
    if cat == "bald":
        return []
    longs = [p for p in parts if "long" in (p["edid"] or "").lower()]
    shorts = [p for p in parts if p not in longs]
    return (longs if cat in ("long", "braids") else shorts) or parts


HEAVY_WORK = re.compile(r"smith|guard|warden|cutter|hunter|loader|porter|labour|fisher|boat|oar|miner|smelter|soldier", re.I)
LIGHT_WORK = re.compile(r"scribe|priest|scholar|healer|elder|seer|mystic|clerk|beggar", re.I)
WEALTH_BIAS = {"W1": -8, "W2": -4, "W4": 6, "W5": 10}


def build_bias(row: dict) -> float:
    """Weight follows the person: heavy work builds bulk, light work and old age leave a person slighter, wealth
    feeds them (added to the profile's draw, then held inside 0 to 100)."""
    t = f"{row.get('trade') or ''} {row.get('role') or ''}"
    return (15.0 * bool(HEAVY_WORK.search(t)) - 12.0 * bool(LIGHT_WORK.search(t))
            + WEALTH_BIAS.get(str(row.get("wealth") or ""), 0))


def person_look(cfg: dict, parts: dict, row: dict, salt: int = 0) -> dict:
    """A person's own look, from their race, sex, culture or people and their id (deterministic), as the record
    takes it: head parts, face morphs and parts, tint layers, skin tone and weight. A row's own `look` (a named or
    quest person's authored choices) wins over each drawn choice it names."""
    race, sex = row.get("race") or "ArgonianRace", row.get("sex") or "male"
    pid = row["id"] + (f"#{salt}" if salt else "")   # a redraw (place_looks) salts every choice
    rp = parts["races"][race]["sexes"][sex]
    p = profile(cfg, race, row.get("culture_id"), row.get("people"))
    own = row.get("look") or {}
    pick = {}
    for k in ("heads", "hair", "markings", "palette"):
        if k in own:
            pick[k] = own[k]
        elif k in p:
            pick[k] = _pick(p[k], _seed(pid, k))
    weight = float(own["weight"]) if "weight" in own else \
        max(0.0, min(100.0, _within(p["weight"], _seed(pid, "weight")) + build_bias(row)))
    by_type = rp["head_parts"]
    heads = []
    for d in rp["defaults"]:
        if d["type"] in ("Hair", "Eyes"):
            continue
        heads.append(d["fk"])
    eyes = by_type.get("Eyes") or []
    if eyes:
        heads.append(eyes[_seed(pid, "eyes") % len(eyes)]["fk"])
    cat = pick.get("hair") if race != "ArgonianRace" else pick.get("heads")
    hset = _hair_set(race, by_type.get("Hair") or [], list((p.get("heads") if race == "ArgonianRace" else p.get("hair")) or {}), cat or "")
    if hset:
        heads.append(hset[_seed(pid, "crest") % len(hset)]["fk"])
    lo_b, hi_b = MORPH_BAND
    morphs = [round(lo + (hi - lo) * (lo_b + (hi_b - lo_b) * _u(_seed(pid, "morph", str(i)))), 3)
              for i, (lo, hi) in enumerate(rp["morph_ranges"])]
    face_parts = [rp[k][_seed(pid, k) % len(rp[k])] if rp[k] else 0 for k in ("noses", "eyes", "mouths")]
    tints = []
    skin_mask = next(t for t in rp["tints"] if t["type"] == "SkinTone")
    target = cfg.get("palettes", {}).get(pick.get("palette") or "")
    live = [q for q in skin_mask["presets"] if q.get("rgb") and q["value"] > 0]
    sp = _nearest(live, target) if target else live[_seed(pid, "skin") % len(live)]
    sv = round(min(1.0, sp["value"] * (0.85 + 0.3 * _u(_seed(pid, "skinv")))), 3)
    tints.append({"index": skin_mask["index"], "preset": sp["index"], "rgb": sp["rgb"], "value": sv})
    mark = pick.get("markings") or "none"
    masks = [t for t in rp["tints"] if t["type"] in MARKING_MASKS.get(mark, ())]
    if masks:
        m = masks[_seed(pid, "mask") % len(masks)]
        ml = [q for q in m["presets"] if q.get("rgb") and q["value"] > 0]
        mp = ml[_seed(pid, "maskc") % len(ml)]
        tints.append({"index": m["index"], "preset": mp["index"], "rgb": mp["rgb"],
                      "value": round(0.4 + 0.5 * _u(_seed(pid, "maskv")), 3)})
    return {"choices": pick, "head_parts": heads, "morphs": morphs, "face_parts": face_parts, "tints": tints,
            "skin_rgb": sp["rgb"], "weight": weight,
            # height within what Bethesda gives its own townsfolk (0.95 to 1.05 of the race's)
            "height": float(own["height"]) if "height" in own else round(0.95 + 0.1 * _u(_seed(pid, "height")), 3)}


# how far apart two faces read at walking distance: the crest or horns and the skin first, then markings and eyes,
# then the face's shape (morphs, nose, eyes, mouth) and build. Two people of one place are never nearer than
# NEAR_FACE: place_looks redraws the later one, and look_findings fails a pair that is.
NEAR_FACE = 2.0


def face_distance(a: dict, b: dict) -> float:
    """What tells two faces apart at a glance (crest or horns 3, skin tone 2, markings 1.5, eyes 1); the face's
    shape (morphs, nose, eyes, mouth) and build only add to a glance difference, never stand in for one."""
    sa, sb = a["tints"][0], b["tints"][0]
    glance = (3.0 * (a["head_parts"][-1:] != b["head_parts"][-1:]) + 2.0 * (sa["preset"] != sb["preset"])
              + 1.5 * ({(t["index"], t["preset"]) for t in a["tints"][1:]} != {(t["index"], t["preset"]) for t in b["tints"][1:]})
              + 1.0 * (set(a["head_parts"][:-1]) != set(b["head_parts"][:-1])))
    shape = (min(1.0, 4 * abs(sa["value"] - sb["value"])) + 0.5 * sum(x != y for x, y in zip(a["face_parts"], b["face_parts"]))
             + min(1.5, 6 * sum(abs(x - y) for x, y in zip(a["morphs"], b["morphs"])) / max(1, len(a["morphs"])))
             + min(0.5, abs(a["weight"] - b["weight"]) / 100)
             + min(0.5, 10 * abs(a.get("height", 1.0) - b.get("height", 1.0))))
    return round(glance + (shape if glance else min(shape, NEAR_FACE - 0.01)), 3)


def place_looks(cfg: dict, parts: dict, rows: list[dict], tries: int = 40, made: dict[str, dict] | None = None) -> dict[str, dict]:
    """Every person's look in a place. `made`: the looks of people whose face is made (faces.made_looks), given again
    as they are; the rest in id order, each their own draw, redrawn with a salt while it is nearer than NEAR_FACE to a
    face already given (a row's own `look` choices still win); deterministic."""
    out: dict[str, dict] = dict(made or {})
    for r in sorted((r for r in rows if r["id"] not in out), key=lambda r: r["id"]):
        best, bd = None, -1.0
        for salt in range(tries):
            lk = person_look(cfg, parts, r, salt)
            near = min((face_distance(lk, o) for o in out.values()), default=99.0)
            if near >= NEAR_FACE:
                best = lk
                break
            if near > bd:
                best, bd = lk, near
        out[r["id"]] = best
    return out


def look_key(look: dict) -> str:
    """Two people with one key wear one face."""
    return json.dumps([look["head_parts"], [round(m, 2) for m in look["morphs"]], look["face_parts"],
                       [(t["index"], t["preset"], round(t["value"], 2)) for t in look["tints"]]], sort_keys=True)


def look_findings(parts: dict, rows: dict[str, dict], looks: dict[str, dict]) -> list[tuple[str, str, str]]:
    """(class, person, detail): `same_look` when two people share one look, `outside_race` when a part, preset or
    morph is not one the race allows (its playable parts, its tint presets, its own people's morph range)."""
    out, seen = [], {}
    for pid, lk in sorted(looks.items()):
        r = rows[pid]
        rp = parts["races"][r.get("race") or "ArgonianRace"]["sexes"][r.get("sex") or "male"]
        allowed = {h["fk"] for hs in rp["head_parts"].values() for h in hs} | {d["fk"] for d in rp["defaults"]}
        bad = [h for h in lk["head_parts"] if h not in allowed]
        for i, (v, (lo, hi)) in enumerate(zip(lk["morphs"], rp["morph_ranges"])):
            if not lo - 1e-6 <= v <= hi + 1e-6:
                bad.append(f"morph {i} {v} outside [{lo}, {hi}]")
        masks = {t["index"]: {q["index"] for q in t["presets"]} for t in rp["tints"]}
        bad += [f"tint {t['index']} preset {t['preset']}" for t in lk["tints"] if t["preset"] not in masks.get(t["index"], set())]
        if bad:
            out.append(("outside_race", pid, "; ".join(map(str, bad))))
        near = [(face_distance(lk, olk), o) for o, olk in sorted(looks.items()) if o < pid]
        if near and min(near)[0] < NEAR_FACE:
            out.append(("near_face", pid, f"reads like {min(near)[1]} at walking distance ({min(near)[0]})"))
        k = look_key(lk)
        if k in seen:
            out.append(("same_look", pid, f"the look of {seen[k]}"))
        seen.setdefault(k, pid)
    return out


def persons_of(place_id: str) -> list[dict]:
    return json.loads((PEOPLE / f"{place_id}.json").read_text())["people"]


FACE_KEYS = ("head_parts", "morphs", "face_parts", "tints", "head_texture", "texture_lighting")
MESH_DIR = "meshes/actors/character/facegendata/facegeom"
TINT_DIR = "textures/actors/character/facegendata/facetint"


def facegen_paths(defining_plugin: str, fk: str) -> tuple[str, str]:
    """The two baked files of a person: the folder is the plugin that defines the record (never the conflict
    winner), the name is 00 and the six hex digits of the local id."""
    name = "00" + fk.rsplit(":", 1)[1].upper()[-6:].rjust(6, "0")
    return (f"{MESH_DIR}/{defining_plugin}/{name}.nif", f"{TINT_DIR}/{defining_plugin}/{name}.dds")


def facegen_check(npcs: list[dict], files: dict) -> list[tuple[str, str, str]]:
    """Mechanical check of the baked FaceGen pairs: a list of (class, fk_or_path, detail), one finding per person
    per class. Classes: bake_absent, mesh_absent, tint_absent, split_bake, stale_bake, inert, orphan."""
    by_low = {k.lower(): (k, v) for k, v in files.items()}
    out: list[tuple[str, str, str]] = []
    known: set[str] = set()
    for n in npcs:
        mesh, tint = facegen_paths(n["defining_plugin"], n["fk"])
        known.update((mesh.lower(), tint.lower()))
        fm, ft = by_low.get(mesh.lower()), by_low.get(tint.lower())
        if n.get("traits_template") or not n.get("race_facegen_head", True) or n.get("chargen_preset"):
            if fm or ft:
                out.append(("inert", n["fk"], "a file is present but this person is not baked (template root, no FaceGen head or chargen preset)"))
            continue
        if not fm and not ft:
            out.append(("bake_absent", n["fk"], f"neither {mesh} nor {tint}"))
            continue
        if not fm:
            out.append(("mesh_absent", n["fk"], mesh))
        if not ft:
            out.append(("tint_absent", n["fk"], tint))
        if fm and ft and fm[1].get("source") != ft[1].get("source"):
            out.append(("split_bake", n["fk"], f"mesh from {fm[1].get('source')}, tint from {ft[1].get('source')}"))
        stamp = n["record_stamp"]
        old = [k for k, f in ((mesh, fm), (tint, ft)) if f and f[1]["stamp"] < stamp]
        diff = [k for k in FACE_KEYS if (n.get("baked_face") or {}).get(k) != (n.get("face") or {}).get(k)]
        if old or diff or n.get("baked_face") is None:
            out.append(("stale_bake", n["fk"], f"older than record: {old}; face differs in: {diff}"))
    for path in sorted(files):
        if path.lower() not in known:
            out.append(("orphan", path, "matches no person"))
    return out


def main(argv: list[str]) -> int:
    cfg = load()
    for pid, look in resolve_place(cfg, persons_of(argv[0])).items():
        print(pid, json.dumps(look))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
