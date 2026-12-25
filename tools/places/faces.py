"""Faces for the people of the built places: every person's baked face pair, made from the player's own files.

Skyrim draws a person's face from two baked files named by the plugin that defines the record and its form id
(`facegeom/<plugin>/<id>.nif`, the head; `facetint/<plugin>/<id>.dds`, the skin tones). The place builder makes each
person by copying a source mod's person under a new form id (People.cs), keeping everything the face is made from
(the build refuses a copy that changes it). So each person's face is one of:

  copy       the person draws its own face: our pair is the source person's baked pair, read from the player's copy
             of the source mod (loose or in its archive), with the tint path inside the head mesh made ours
  template   the person's template chain passes Traits: the game draws the template's pair, which the source mod
             ships; nothing is made, the check proves that pair is there

The made files are derived files (decision 0014): written under `<derived>/argonia-faces/` (`ARGONIA_DERIVED`,
default ~/.argonia/derived), never committed, laid in game by stack.ps1 from `ours\\derived-NewWorld\\argonia-faces`,
where places_deploy.sh sends them. A stamp per file keys the source pair's bytes and this tool's version, so a rerun
makes only what is new or changed and removes what no person needs (resumable: each file is written whole, then
stamped).

Findings fail the deploy, each naming the place and the person:
  no_face        the source pair (copy) or the template's pair (template) is not in the player's files
  levelled       the face comes through a levelled list (picked at run time)
  row_mismatch   the built record's race or sex is not the people row's
  twin           two people of one place wear the same face (a place agent recasts one from another source person)
  near_face      two people's own looks read alike at walking distance (looks.face_distance under NEAR_FACE)
  not_built      check only: a copy's made pair is missing or stale (run build)

  python -m tools.places.faces plan [place ...]    the dry run: every person, the face it gets, the findings
  python -m tools.places.faces build               make what is missing or stale, remove what is not needed
  python -m tools.places.faces check               the made files alone (missing or stale); exit 1 on any. The
                                                   people's findings above are each place's own check (`faces` in
                                                   tools/places/check.py), judged at the place's landing
"""
from __future__ import annotations

import hashlib
from tools.places import plugin_places as PP
import json
import os
import re
import struct
import sys
from pathlib import Path

from tools.places import outlink

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(os.environ.get("ARGONIA_FACES_OUT") or outlink.plugin_out(ROOT))   # the place build read (its plugin and plans)
PLUGIN = "ArgoniaNWPlaces.esp"
FOLDER = "argonia-faces"
DERIVED = Path(os.environ.get("ARGONIA_DERIVED", Path.home() / ".argonia" / "derived"))
VERSION = 1
MESH_DIR = "meshes/actors/character/facegendata/facegeom"
TINT_DIR = "textures/actors/character/facegendata/facetint"


def pair(fk: str) -> tuple[str, str]:
    """The two baked files of the record `plugin:id` (lower case data paths)."""
    plugin, local = fk.rsplit(":", 1)
    name = "00" + local.upper()[-6:].rjust(6, "0")
    return (f"{MESH_DIR}/{plugin}/{name}.nif".lower(), f"{TINT_DIR}/{plugin}/{name}.dds".lower())


def _key(path: str) -> str:
    """The asset resolver's key of a data path."""
    return path.replace("/", "\\")


# ---- the head mesh's tint path ------------------------------------------------------------------------------------

def _header(nif: bytes) -> tuple[int, int, list[int]]:
    """(offset of the block-size array, offset of the first block, block sizes) of a Skyrim SE NIF (20.2.0.7)."""
    i = nif.index(b"\n") + 1
    version, = struct.unpack_from("<I", nif, i)
    if version != 0x14020007:
        raise ValueError(f"not a 20.2.0.7 NIF ({version:#x})")
    i += 4 + 1 + 4
    nblocks, bsver = struct.unpack_from("<II", nif, i)
    i += 8
    for _ in range(3 + (bsver >= 130)):   # author, process script, export script (and max filepath from 130)
        i += 1 + nif[i]
    ntypes, = struct.unpack_from("<H", nif, i)
    i += 2
    for _ in range(ntypes):
        i += 4 + struct.unpack_from("<I", nif, i)[0]
    i += 2 * nblocks
    sizes_at = i
    sizes = list(struct.unpack_from(f"<{nblocks}I", nif, i))
    i += 4 * nblocks
    nstr, _ = struct.unpack_from("<II", nif, i)
    i += 8
    for _ in range(nstr):
        i += 4 + struct.unpack_from("<I", nif, i)[0]
    ngroups, = struct.unpack_from("<I", nif, i)
    i += 4 + 4 * ngroups
    return sizes_at, i, sizes


TINT_RE = re.compile(rb"[^\x00-\x1f]*facetint[\\/][^\\/\x00-\x1f]+[\\/][0-9a-f]{8}\.dds", re.I)


def tint_paths(nif: bytes) -> list[str]:
    return [m.group().decode("latin-1") for m in TINT_RE.finditer(nif)]


def retint(nif: bytes, fk: str) -> bytes:
    """The head mesh with every tint path inside it (a length-prefixed string in a texture set) naming `fk`'s tint
    file, and the size of each block that holds one put right."""
    sizes_at, first, sizes = _header(nif)
    plugin, local = fk.rsplit(":", 1)
    new = f"data\\Textures\\Actors\\Character\\FaceGenData\\FaceTint\\{plugin}\\00{local.upper()[-6:].rjust(6, '0')}.dds".encode("latin-1")
    out, pos, sizes = bytearray(), 0, list(sizes)
    starts = [first]
    for s in sizes[:-1]:
        starts.append(starts[-1] + s)
    for m in TINT_RE.finditer(nif):
        a, b = m.span()
        # the string's own length prefix sits just before it; the match may have started inside a longer string
        while a - 4 >= pos and struct.unpack_from("<I", nif, a - 4)[0] != b - a:
            a += 1
            if a >= b:
                raise ValueError("a tint path with no length prefix")
        blk = max(k for k, st in enumerate(starts) if st <= a)
        sizes[blk] += len(new) - (b - a)
        out += nif[pos:a - 4] + struct.pack("<I", len(new)) + new
        pos = b
    out += nif[pos:]
    struct.pack_into(f"<{len(sizes)}I", out, sizes_at, *sizes)
    return bytes(out)


# ---- the plan -----------------------------------------------------------------------------------------------------

def plugin_of(out: Path) -> Path:
    """The places plugin whose people are read: FACES_ESP when the caller names one (an update names the checked game
    files' plugin, the one it bakes and lays, never the running tree's own build), else the build's under out."""
    return Path(os.environ.get("FACES_ESP") or out / "plugin" / PLUGIN)


def _dump(out: Path) -> dict:
    """The built plugin's read-back (check.py keeps it by the plugin's and the world file's hashes)."""
    from tools.places import build as B
    esp = plugin_of(out)
    B.build_tool()   # the answer is kept under the tool's own bytes: a fresh worktree builds its copy first
    kept = B.tool_cache("dump", [B.file_sha(esp), B.file_sha(B.WORLD_ESM)])
    if not kept.exists():
        tmp = out / "tmp" / "faces"
        tmp.mkdir(parents=True, exist_ok=True)
        B.tool("dump", str(esp), str(B.WORLD_ESM), str(tmp / "dump.json"))
        B.kept_answer(tmp / "dump.json", kept)
    return json.loads(kept.read_text())


def _rows(pid: str) -> dict[str, dict]:
    f = ROOT / "newworld" / "sources" / "people" / f"{pid}.json"
    return {r["id"]: r for r in json.loads(f.read_text())["people"]} if f.exists() else {}


HEAD_SLOTS = 0x3    # biped slots Head (30) and Hair (31): a piece holding both covers the whole head


def full_head_of(records):
    """`full_head` for `plan` from a stock Records read: a worn piece whose biped slots hold head and hair."""
    def f(key: str) -> bool:
        it = records.item(key)
        return bool(it) and (it.get("slots") or 0) & HEAD_SLOTS == HEAD_SLOTS
    return f


def dress_findings(pl: dict, dump_npcs: dict[str, dict], full_head) -> list[tuple]:
    """`same_dress`: two people of one place whose outfits hold the same items (but a set worn by guards alone, by
    their people row's role: the place's uniform); `hidden_face`: full-head headgear on
    more than half of a place's people (the faces the bake made are then not seen)."""
    out, by_dress, covered, n_all = [], {}, [], 0
    for n in pl["npcs"]:
        items = (dump_npcs.get(n["fk"]) or {}).get("outfit_items")
        if not items:
            continue
        n_all += 1
        by_dress.setdefault(tuple(sorted(items)), []).append(n)
        if any(full_head(k) for k in items):
            covered.append(n)
    for ns in by_dress.values():
        # a place's guards in their one uniform, as Skyrim gives each hold's guards one outfit: not a fault
        if len(ns) > 1 and not all(x.get("role") == "guard" for x in ns):
            out.append(("same_dress", pl["id"], ", ".join(f"{x.get('name')} ({x['id']})" for x in ns),
                        f"{len(ns)} people wear one set of clothes"))
    if len(covered) * 2 > n_all:
        out.append(("hidden_face", pl["id"], f"{len(covered)} of {n_all} people",
                    "full-head headgear on more than half of the place's people"))
    return out


def plan(places: list[dict], dump_npcs: dict[str, dict], rows: dict[str, dict], exists,
         full_head=None) -> tuple[list[dict], list[tuple]]:
    """`places`: [{"id", "npcs": the plan's people npcs}]; `exists(path)`: whether the player's files hold a data
    path; `full_head(item key)`: whether a worn piece covers the whole head (default: none does). Returns (one entry per person: place, id, name, fk, kind, face (the record whose pair is drawn), src and dst
    pairs for a copy), findings (class, place, person, detail)."""
    people, findings = [], []
    for pl in places:
        seen: dict[str, list[dict]] = {}
        for n in pl["npcs"]:
            d = dump_npcs.get(n["fk"])
            who = f"{n.get('name')} ({n['id']}, {n['fk']})"
            if d is None:
                findings.append(("not_built", pl["id"], who, "not in the built plugin"))
                continue
            ff = d.get("face_from") or n["fk"]
            e = {"place": pl["id"], "id": n["id"], "name": n.get("name"), "fk": n["fk"], "from": n.get("from")}
            if ff.startswith(("levelled:", "unresolved:")):
                findings.append(("levelled", pl["id"], who, ff))
                continue
            if ff == n["fk"]:
                e.update(kind="copy", face=n["from"], src=pair(n["from"]), dst=pair(n["fk"]))
            else:
                e.update(kind="template", face=ff, src=pair(ff), dst=None)
            missing = [p for p in e["src"] if not exists(p)]
            baked = n["fk"] if e["kind"] == "copy" else ff
            if n.get("look"):
                # their own look (tools/places/looks.py), written into the record: baked, and their face is their own
                e.update(kind="bake", bake=n["fk"], sig=d.get("face_sig"), src=None, dst=pair(n["fk"]), face=n["fk"])
            elif missing and baked.rsplit(":", 1)[0] == PLUGIN:
                # no baked pair to copy: the record of ours is baked by the Creation Kit on the play machine
                sig = (dump_npcs.get(baked) or {}).get("face_sig")
                e.update(kind="bake", bake=baked, sig=sig, src=None, dst=pair(baked))
            elif missing:
                findings.append(("no_face", pl["id"], who, f"{e['kind']} of {e['face']}: none of {', '.join(missing)}"))
            r = rows.get(n["id"])
            if r:
                bad = []
                if r.get("race") and d.get("race_edid") and r["race"] != d["race_edid"]:
                    bad.append(f"race {d['race_edid']}, row {r['race']}")
                if r.get("sex") in ("male", "female") and "female" in d and (r["sex"] == "female") != bool(d["female"]):
                    bad.append(f"sex {'female' if d['female'] else 'male'}, row {r['sex']}")
                if bad:
                    findings.append(("row_mismatch", pl["id"], who, "; ".join(bad)))
            seen.setdefault(e["face"], []).append(e)
            people.append(e)
        from tools.places.looks import look_key
        by_look: dict[str, list[dict]] = {}
        for n in pl["npcs"]:
            if n.get("look"):
                by_look.setdefault(look_key(n["look"]), []).append(n)
        for ns in by_look.values():
            if len(ns) > 1:
                findings.append(("same_look", pl["id"], ", ".join(f"{x.get('name')} ({x['id']})" for x in ns), "one look for several people"))
        findings += dress_findings(pl, dump_npcs, full_head or (lambda k: False))
        for face, es in sorted(seen.items()):
            if len(es) > 1:
                names = ", ".join(f"{x['name']} ({x['id']})" for x in es)
                findings.append(("twin", pl["id"], names, f"{len(es)} people wear the face of {face}"))
    return people, findings


def _full_head(dump: dict):
    """The full-head test read from the plugins that hold the worn pieces; None where they are not on this machine."""
    keys = {k for n in dump.values() for k in (n.get("outfit_items") or [])}
    plugins = ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"]
    plugins += sorted({k.rsplit(":", 1)[0] for k in keys} - set(plugins) - {PLUGIN})
    try:
        from tools.places.stock.records import Records
        return full_head_of(Records.load(plugins))
    except FileNotFoundError:
        return None


def place_findings(pid: str, npcs: list[dict], dump_npcs: dict[str, dict], resolver=None, full_head=None) -> tuple[list[dict], list[tuple]]:
    """One place's people and findings over its built plugin: the place's own check (tools/places/check.py `faces`),
    run at its landing and in its draft check; `gather` gives every place's for the deploy's build of the files."""
    rows = _rows(pid)
    if resolver is None:
        from tools.places.assets.resolve import Resolver
        resolver = Resolver(derived=None)   # the player's mods as laid, never our own outputs
    people, findings = plan([{"id": pid, "npcs": npcs}], dump_npcs, rows, lambda p: resolver.ident(_key(p)) is not None,
                            full_head or _full_head(dump_npcs))
    from tools.places import looks
    lk = {n["id"]: n["look"] for n in npcs if n.get("look") and n["id"] in rows}
    if lk:
        findings += [(c, pid, who, why) for c, who, why in looks.look_findings(looks.load_parts(), rows, lk)
                     if c in ("outside_race", "near_face")]
    return people, findings


def with_faces(pl: dict) -> list[dict]:
    """Everyone of a place's plan with a face to lay: its people, and those of its own foes a man's or mer's face shows
    on (tools/places/foes.py)."""
    from tools.places import foes
    return [*(pl.get("people") or {}).get("npcs", []), *foes.faced(pl)]


def gather(out: Path = OUT, only: list[str] | None = None, resolver=None):
    b = json.loads((out / "plugin" / "build.json").read_text())
    # every place the plugin holds (build.json held), not only those the last build rebuilt (places): a build of one
    # place left the rest out, and the faces of every other person were removed (2026-12-06)
    pids = sorted(p for p in PP.all_places(b) if not only or p in only)
    dump = {n["fk"]: n for n in _dump(out)["npcs"]}
    if resolver is None:
        from tools.places.assets.resolve import Resolver
        resolver = Resolver(derived=None)
    people, findings = [], []
    full_head = _full_head(dump)      # the worn pieces' records read once, never again for each place (4 s each)
    for pid in pids:
        pl = json.loads((out / "shards" / pid / "plan.json").read_text())
        pp, ff = place_findings(pid, with_faces(pl), dump, resolver, full_head)
        people += pp
        findings += ff
    return people, findings, resolver


# ---- making the files ---------------------------------------------------------------------------------------------

def folder(root: Path | None = None) -> Path:
    return (root or DERIVED) / FOLDER


def _stamps(f: Path) -> dict:
    s = f / "stamps.json"
    return json.loads(s.read_text()) if s.exists() else {}


def stamp_of(nif: bytes, dds: bytes, fk: str) -> str:
    return hashlib.sha256(nif + dds + fk.encode() + f"v{VERSION}".encode() + Path(__file__).read_bytes()).hexdigest()[:24]


def _baked_ok(e: dict, f: Path, stamps: dict) -> bool:
    return bool(e.get("sig")) and stamps.get("bake:" + e["bake"]) == e["sig"] and all((f / p).exists() for p in e["dst"])


PRUNE_MAX_SHARE = 25   # percent of the folder one build may remove
BAKE_AFTER_MAX_SHARE = 10   # percent of the people a sealed build may leave to bake after its lay


def whole(people: list[dict], root: Path | None = None) -> dict:
    """What a lay needs of the faces folder: every person's pair present, but those on the bake list (baked after the
    lay). {people, have, to_bake, missing: [form key]}."""
    f = folder(root)
    todo = bake_list(people, root)
    missing = [e["fk"] for e in people if e.get("dst") and not all((f / p).exists() for p in e["dst"])
               and e.get("bake") not in todo]
    return {"people": len(people), "have": len(people) - len(missing), "to_bake": len(todo), "missing": missing}


def whole_rc(w: dict, npcs: int, fast: bool = False) -> int:
    """0 when the faces folder may go with the plugin. A fast update carries a whole new place, whose people are all
    new: they are baked on the play machine by the update itself, straight after the plugins are laid, so their share
    is said and stops nothing (2026-12-23, Gideon: 70 of 194)."""
    if w["missing"] or w["people"] < npcs:
        return 1
    if w["to_bake"] * 100 > w["people"] * BAKE_AFTER_MAX_SHARE:
        print(f"faces: {w['to_bake']} of {w['people']} people have no baked face yet: the update bakes them on the play "
              f"machine after the plugins are laid{'' if fast else ': over the share a full update allows'}", file=sys.stderr)
        return 0 if fast else 1
    return 0


def build(people: list[dict], resolver, root: Path | None = None) -> dict:
    """Make every copy's pair that is missing or stale, keep every current bake, remove what no person needs."""
    f = folder(root)
    f.mkdir(parents=True, exist_ok=True)
    stamps, made, kept = _stamps(f), 0, 0
    want, live = set(), set()
    for e in people:
        if e["kind"] == "bake" and _baked_ok(e, f, stamps):
            want.update(e["dst"])
            live.add("bake:" + e["bake"])
        if e["kind"] != "copy":
            continue
        nif, dds = resolver.read(_key(e["src"][0])), resolver.read(_key(e["src"][1]))
        if nif is None or dds is None:
            continue   # a no_face finding: check fails on it
        st = stamp_of(nif, dds, e["fk"])
        want.update(e["dst"])
        live.add(e["fk"])
        if stamps.get(e["fk"]) == st and all((f / p).exists() for p in e["dst"]):
            kept += 1
            continue
        for p, data in zip(e["dst"], (retint(nif, e["fk"]), dds)):
            _write(f / p, data)
        stamps[e["fk"]] = st
        _write(f / "stamps.json", json.dumps(stamps, indent=1, sort_keys=True).encode())
        made += 1
    gone = 0
    have = [p for p in f.rglob("*") if p.is_file() and p.relative_to(f).as_posix() not in ("stamps.json", "bake.json")]
    drop = [p for p in have if p.relative_to(f).as_posix() not in want]
    if len(have) >= 20 and len(drop) * 100 > len(have) * PRUNE_MAX_SHARE and not os.environ.get("FACES_ALLOW_PRUNE"):
        raise SystemExit(f"faces build refused: it would remove {len(drop)} of {len(have)} face files for "
                         f"{len(people)} people (over {PRUNE_MAX_SHARE}%): is the people list whole? FACES_ALLOW_PRUNE=1 if so")
    for p in sorted(f.rglob("*")):
        rel = p.relative_to(f).as_posix()
        if p.is_file() and rel not in ("stamps.json", "bake.json") and rel not in want:
            p.unlink()
            gone += 1
    _write(f / "stamps.json", json.dumps({k: v for k, v in stamps.items() if k in live}, indent=1, sort_keys=True).encode())
    todo = bake_list(people, root)
    _write(f / "bake.json", json.dumps(todo, indent=1, sort_keys=True).encode())
    return {"made": made, "kept": kept, "removed": gone, "to_bake": len(todo), "folder": str(f)}


def _write(p: Path, data: bytes) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".part")
    tmp.write_bytes(data)
    tmp.replace(p)


def bake_list(people: list[dict], root: Path | None = None) -> dict[str, str]:
    """The records the Creation Kit must bake: {form key: face signature}, only those with no current baked pair."""
    f = folder(root)
    stamps = _stamps(f)
    return {e["bake"]: e["sig"] for e in people if e["kind"] == "bake" and not _baked_ok(e, f, stamps)}


def take_baked(src: Path, people: list[dict], root: Path | None = None) -> dict:
    """Take the Creation Kit's output folder (its meshes/ and textures/ under facegendata) into ours: each listed
    record whose two files came back is stamped with its face signature; the rest stay on the bake list."""
    f = folder(root)
    stamps, taken, missing = _stamps(f), 0, []
    files = {p.relative_to(src).as_posix().lower(): p for p in src.rglob("*") if p.is_file()}
    for e in people:
        if e["kind"] != "bake" or _baked_ok(e, f, stamps):
            continue
        got = [files.get(p) for p in e["dst"]]
        if not all(got):
            missing.append(e["bake"])
            continue
        for p, g in zip(e["dst"], got):
            _write(f / p, g.read_bytes())
        stamps["bake:" + e["bake"]] = e["sig"]
        taken += 1
    _write(f / "stamps.json", json.dumps(stamps, indent=1, sort_keys=True).encode())
    return {"taken": taken, "still_missing": sorted(set(missing))}



def share_baked(src: Path, dst: Path) -> list[str]:
    """Every baked face of src (stamped "bake:<form key>" with its signature) into dst, with its stamp, where dst
    lacks it or holds another signature: a bake made during an update (into the checked game files' copy) goes back
    to the folder the next game-files check builds from. Returns the form keys copied."""
    ss, ds = _stamps(src), _stamps(dst)
    done = []
    for k, sig in sorted(ss.items()):
        if not k.startswith("bake:") or ds.get(k) == sig:
            continue
        fk = k[len("bake:"):]
        files = pair(fk)
        if not all((src / p).exists() for p in files):
            continue
        for p in files:
            _write(dst / p, (src / p).read_bytes())
        ds[k] = sig
        done.append(fk)
    if done:
        _write(dst / "stamps.json", json.dumps(ds, indent=1, sort_keys=True).encode())
    return done

def built_findings(people: list[dict], resolver, root: Path | None = None) -> list[tuple]:
    f, out = folder(root), []
    stamps = _stamps(f)
    for e in people:
        who = f"{e['name']} ({e['id']}, {e['fk']})"
        if e["kind"] == "bake":
            if not _baked_ok(e, f, stamps):
                out.append(("not_baked", e["place"], who, f"{e['bake']} has no current Creation Kit bake: infra/gpu-box/records_jobs.sh facegen"))
            continue
        if e["kind"] != "copy":
            continue
        nif, dds = resolver.read(_key(e["src"][0])), resolver.read(_key(e["src"][1]))
        if nif is None or dds is None:
            continue
        mine = f / e["dst"][0]
        ok = all((f / p).exists() for p in e["dst"]) and stamps.get(e["fk"]) == stamp_of(nif, dds, e["fk"])
        if ok:
            want = pair(e["fk"])[1].split("facetint/", 1)[1]
            got = [t.replace("\\", "/").lower().split("facetint/", 1)[1] for t in tint_paths(mine.read_bytes())]
            ok = bool(got) and all(g == want for g in got)
        if not ok:
            out.append(("not_built", e["place"], who, "run python -m tools.places.faces build"))
    return out


KINDS = {"copy": "made from the source's face", "template": "drawn from a template", "bake": "baked by the Creation Kit"}


# what the faces step takes of the places plugin, by record type: the dump's people (Dump.cs `npcs`: the race's editor
# id, the end of the template chain, the outfit's items, the face signature) and what the bake's dry copy keeps and
# follows (Faces.cs Copy). Of a levelled person only that the record is there (People.cs FaceFrom)
FACE_RECORDS = {b"NPC_", b"RACE", b"HDPT", b"TXST", b"CLFM", b"FLST", b"CLAS", b"ARMO", b"ARMA", b"VTYP", b"OTFT", b"LVLN"}
# the fields of a person neither reads: the ones Faces.cs clears before it looks at a link (scripts, factions, death
# item, voice, spells, the package lists, perks, inventory, packages, keywords, combat style, gifts, sounds, sleep
# outfit, crime faction, attacks). The dump holds some of them for the place checks, and faces.py reads none. Any other field, one unknown here among
# them, moves the key
NOT_A_FACE = {b"VMAD", b"SNAM", b"INAM", b"VTCK", b"SPCT", b"SPLO", b"SPOR", b"OCOR", b"GWOR", b"ECOR", b"PRKZ", b"PRKR",
              b"COCT", b"CNTO", b"COED", b"PKID", b"KSIZ", b"KWDA", b"ZNAM", b"GNAM", b"CSDT", b"CSDI", b"CSDC", b"CSCR",
              b"SOFT", b"DPLT", b"CRIF", b"ATKR", b"ATKD", b"ATKE"}
# what plan(), place_findings() and dress_findings() read of a person's row in the plan
PERSON_READ = ("id", "fk", "from", "name", "role", "look")


def face_records(esp: Path) -> str:
    """A digest of what the faces take of the places plugin: its masters and the records of FACE_RECORDS, a person's
    without NOT_A_FACE. A thing placed, a door, the ground, a package or a quest leaves it standing."""
    import zlib

    from tools.places.plugin_parts import _subs
    if not esp.exists():
        return "missing"       # as every key says it (deploy_keys.sh input_key)
    blob = esp.read_bytes()
    if blob[:4] != b"TES4":
        raise ValueError(f"{esp}: not a plugin")
    at = 24 + struct.unpack_from("<I", blob, 4)[0]
    h = hashlib.sha256(b"\0".join(v for s, v in _subs(blob[24:at]) if s == b"MAST"))
    while at < len(blob):      # the top groups, each of one record type: the ones no face reads are passed over whole
        size, kind = struct.unpack_from("<I", blob, at + 4)[0], blob[at + 8:at + 12]
        if blob[at:at + 4] != b"GRUP" or size < 24:
            raise ValueError(f"{esp}: no group at {at:#x}")
        i, at = at + 24, at + size
        while kind in FACE_RECORDS and i < at:
            sig, n, fl, fid = struct.unpack_from("<4sIII", blob, i)
            body, i = blob[i + 24:i + 24 + n], i + 24 + n
            h.update(sig + struct.pack("<II", fl, fid))
            if sig == b"LVLN":
                continue
            body = zlib.decompress(body[4:]) if fl & 0x40000 else body
            if sig == b"NPC_":
                for s, v in _subs(body):
                    if s not in NOT_A_FACE:
                        h.update(s + struct.pack("<I", len(v)) + v)
            else:
                h.update(struct.pack("<I", len(body)) + body)
    return h.hexdigest()[:16]


def inputs(out: Path = OUT) -> list[str]:
    """What the faces step reads beside the world file, one line each, for its key: the plugin's records of people and
    faces, the places the plugin holds, each place's people as far as a face reads their plan rows, and each place's
    people rows. A place's other files (its refs, ledgers, owed lists, form ids) and the plugin's other records never
    reach a face, so they are not here."""
    b = json.loads((out / "plugin" / "build.json").read_text())
    lines = [f"plugin {face_records(plugin_of(out))}"]
    for pid in sorted(PP.all_places(b)):
        pl = json.loads((out / "shards" / pid / "plan.json").read_text())
        npcs = json.dumps([{k: n.get(k) for k in PERSON_READ} for n in with_faces(pl)], sort_keys=True).encode()
        f = ROOT / "newworld" / "sources" / "people" / f"{pid}.json"
        own = sorted([r["id"], r.get("race"), r.get("sex")] for r in _rows(pid).values())   # all plan() reads of a row
        rows = hashlib.sha256(json.dumps(own).encode()).hexdigest()[:16] if f.exists() else "none"
        lines.append(f"{pid} people {hashlib.sha256(npcs).hexdigest()[:16]} rows {rows}")
    return lines


def whole_said(people: list[dict]) -> tuple[dict, int]:
    """(`whole`'s answer as the seal keeps it, its return code)."""
    b = json.loads((OUT / "plugin" / "build.json").read_text())
    npcs = sum(len(with_faces(json.loads((OUT / "shards" / pid / "plan.json").read_text())))
               for pid in PP.all_places(b))
    w = dict(whole(people), plugin_people=npcs)
    # a few new people baked after the lay are its normal course; most of them unbaked is a lost folder
    return w | {"missing": w["missing"][:10]}, whole_rc(w, npcs, bool(os.environ.get("FACES_FAST")))


def main(argv: list[str]) -> int:
    cmd, rest = (argv[0] if argv else "plan"), argv[1:]
    if cmd == "inputs":   # the faces step's key reads this (infra/gpu-box/places_deploy.sh faces_in)
        print("\n".join(inputs(OUT)))
        return 0
    if cmd == "share":   # faces share <from folder> <into folder>: the update's bake back to the check's folder
        got = share_baked(Path(rest[0]), Path(rest[1]))
        print(f"faces: {len(got)} baked face(s) kept for the next game files ({', '.join(got[:8])})")
        return 0
    whole_to = None
    if cmd == "build" and rest[:1] == ["--whole"]:   # build --whole <file>: `whole`'s answer written there
        whole_to, rest = rest[1], rest[2:]
    if cmd == "take":
        src, rest = Path(rest[0]), rest[1:]
    before_bake = "--before-bake" in rest   # check: a missing bake is the deploy's own next step, not a finding yet
    rest = [a for a in rest if a != "--before-bake"]
    people, findings, res = gather(OUT, only=rest or None)
    if cmd == "check":
        # the people's own findings are each place's check (tools/places/check.py `faces`), judged at its landing and
        # read by the deploy; this check judges only the files this tool made
        findings = []
    if cmd == "plan":
        for e in people:
            print(f"{e['place']}\t{e['name']}\t{e['fk']}\t{e['kind']}\t{e['face']}")
        by: dict[str, dict] = {}
        for e in people:
            by.setdefault(e["place"], dict.fromkeys(KINDS, 0))[e["kind"]] += 1
        for pid, c in sorted(by.items()):
            print(f"# {pid}: {sum(c.values())} people, " + ", ".join(f"{c[k]} {v}" for k, v in KINDS.items()))
    elif cmd == "build":
        print(json.dumps(build(people, res)))
        if whole_to is not None:       # and the seal's test of what was made, from the same reading
            w, rc = whole_said(people)
            Path(whole_to).write_text(json.dumps(w) + "\n")
            if rc:
                return rc
    elif cmd == "take":
        print(json.dumps(take_baked(src, people)))
    elif cmd == "whole":
        # the seal's test: every person of every place the plugin holds has its face, but those to bake after the lay
        w, rc = whole_said(people)
        print(json.dumps(w))
        return rc
    elif cmd == "check":
        findings += [f for f in built_findings(people, res) if not (before_bake and f[0] == "not_baked")]
    else:
        print(__doc__)
        return 2
    for f in findings:
        print("FINDING", *f, sep="\t")
    print(f"faces: {len(people)} people, {len(findings)} findings")
    return 1 if findings and cmd not in ("plan", "build", "take") else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
