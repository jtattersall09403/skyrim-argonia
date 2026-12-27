"""Faces for the people of the built places: every person's baked face pair, made from the player's own files.

Skyrim draws a person's face from two baked files named by the plugin that defines the record and its form id
(`facegeom/<plugin>/<id>.nif`, the head; `facetint/<plugin>/<id>.dds`, the skin tones). The place builder makes each
person by copying a source mod's person under a new form id (People.cs), keeping everything the face is made from
(the build refuses a copy that changes it). So each person's face is one of:

  copy       the person draws its own face: our pair is the source person's baked pair, read from the player's copy
             of the source mod (loose or in its archive), with the tint path inside the head mesh made ours
  template   the person's template chain passes Traits: the game draws the template's pair, which the source mod
             ships; nothing is made, the check proves that pair is there

A face is made once: when its person is made, or when an edit changes what shapes their face (ROW_SHAPES of their
people row). `accepted.json`, beside the files, records each made face: what it was made from and its two files' digests.
A recorded face is used as it is, whatever code, version, world file, mod or other person moved since; a file altered
without an edit fails `check`; every made file is stored in the private bucket under its digest (`store`, `restore`).
The files are derived files (decision 0014): written under `<derived>/argonia-faces/` (`ARGONIA_DERIVED`, default
~/.argonia/derived), never committed, laid in game by stack.ps1 from `ours\\derived-NewWorld\\argonia-faces`, where
places_deploy.sh sends them.

Findings of a place's people (`plan`, and the place's own check `faces` in tools/places/check.py), each by place and person:
  no_face        the source pair (copy) or the template's pair (template) is not in the player's files
  levelled       the face comes through a levelled list (picked at run time)
  row_mismatch   the built record's race or sex is not the people row's
  twin           two people of one place wear the same face (a place agent recasts one from another source person)
  near_face      two people's own looks read alike at walking distance (looks.face_distance under NEAR_FACE)
Findings of the made faces (`check`):
  altered, lost  a made face's file is not the one made, or not there
  unrecorded     a face file no record says was made
  moved          a person's record or look is not what their face was made from, and nobody edited them
  not_built      a copy still to make (`build`)
  not_baked      a person still to be baked by the Creation Kit

  python -m tools.places.faces plan [place ...]    every person, the face they get, the people's findings
  python -m tools.places.faces build               make the faces of new and edited people; list who is to be baked
  python -m tools.places.faces check               the made faces against their record; exit 1 on any finding
  python -m tools.places.faces edit <id> --why ..  order one person's face again with no change to their row
  python -m tools.places.faces store | restore     the made files into the bucket, or back from it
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


KINDS = {"copy": "made from the source's face", "template": "drawn from a template", "bake": "baked by the Creation Kit"}


# ---- what each person's face is made from -------------------------------------------------------------------------

# a person's own fields that shape their face, of their people row: an edit of one of these is an edit of the face. A
# trade, a household, a wealth band or a line of backstory is not one: the made face stays
ROW_SHAPES = ("race", "sex", "culture_id", "people", "look", "base_from")
# the fields of the built record the baked pair is made from (docs/design/appearances.md, section 1): race, head parts,
# hair colour, head texture, skin tone, weight, morphs, face parts, tint layers, template; and of ACBS the female flag
# and Use Traits. LINKS are form ids, read as `plugin:id`, so a new master in the plugin moves none of them
RECORD_SHAPES = (b"RNAM", b"PNAM", b"HCLF", b"FTST", b"QNAM", b"NAM7", b"NAM9", b"NAMA", b"TINI", b"TINC", b"TINV", b"TIAS", b"TPLT")
LINKS = {b"RNAM", b"PNAM", b"HCLF", b"FTST", b"TPLT"}


def built_people(esp: Path) -> dict[str, dict]:
    """{form key: {"rec": the digest of the face fields of the built record, "traits": it draws a template's face}} of
    every person the plugin itself defines or overrides, read from the plugin's own bytes."""
    import zlib

    from tools.places.plugin_parts import _subs
    blob = esp.read_bytes()
    if blob[:4] != b"TES4":
        raise ValueError(f"{esp}: not a plugin")
    at = 24 + struct.unpack_from("<I", blob, 4)[0]
    masters = [v.rstrip(b"\0").decode("latin-1") for s, v in _subs(blob[24:at]) if s == b"MAST"] + [esp.name]

    def link(v: bytes) -> str:
        fid, = struct.unpack("<I", v[:4])
        return f"{masters[min(fid >> 24, len(masters) - 1)]}:{fid & 0xFFFFFF:06X}" if fid else "none"
    out = {}
    while at < len(blob):
        size, kind = struct.unpack_from("<I", blob, at + 4)[0], blob[at + 8:at + 12]
        if blob[at:at + 4] != b"GRUP" or size < 24:
            raise ValueError(f"{esp}: no group at {at:#x}")
        i, at = at + 24, at + size
        while kind == b"NPC_" and i < at:
            _, n, fl, fid = struct.unpack_from("<4sIII", blob, i)
            body, i = blob[i + 24:i + 24 + n], i + 24 + n
            subs = _subs(zlib.decompress(body[4:]) if fl & 0x40000 else body)
            h, acbs = hashlib.sha256(), next((v for s, v in subs if s == b"ACBS"), b"").ljust(24, b"\0")
            female, traits = acbs[0] & 1, struct.unpack_from("<H", acbs, 18)[0] & 1
            h.update(bytes([female, traits]))
            for s, v in subs:
                if s in RECORD_SHAPES:
                    h.update(s + (link(v).encode() if s in LINKS else v))
            out[link(struct.pack("<I", fid))] = {"rec": h.hexdigest()[:16],
                                                 "traits": bool(traits) and any(s == b"TPLT" and any(v) for s, v in subs)}
    return out


def face_look(look: dict) -> dict:
    """What a look gives the face: all of it but the height, which only the body takes, and the names of its choices."""
    return {k: v for k, v in look.items() if k not in ("height", "choices")}


def _plan(out: Path, pid: str, sent: bool) -> dict:
    """The plan a place's people are read from. Of a plugin being sent (FACES_ESP) it is what is built of the place, which
    that plugin was written from; this tree's own last plan may be days older, with looks since changed."""
    if sent:
        from tools.places import built as T
        if rec := T.record(pid, T.PLACES):
            return T.whole(T.rows_of(rec))
    return json.loads((out / "shards" / pid / "plan.json").read_text())


def people_of(out: Path = OUT, only: list[str] | None = None, built: dict | None = None) -> list[dict]:
    """Everyone of the plugin's places with a face of their own files to lay: {place, id, name, fk, from, look, shape
    (what the face is made from: the look, or the source person), row (ROW_SHAPES of their people row), rec, traits}."""
    sent = Path(os.environ["FACES_ESP"]).parent / "build.json" if os.environ.get("FACES_ESP") and out == OUT else None
    b = json.loads((sent if sent and sent.exists() else out / "plugin" / "build.json").read_text())
    built = built_people(plugin_of(out)) if built is None else built
    res = []
    for pid in sorted(p for p in PP.all_places(b) if not only or p in only):
        rows = _rows(pid)
        for n in with_faces(_plan(out, pid, bool(sent))):
            got = built.get(n["fk"])
            row = rows.get(n["id"])
            res.append({"place": pid, "id": n["id"], "name": n.get("name"), "fk": n["fk"], "from": n.get("from"), "look": n.get("look"),
                        "shape": {"look": face_look(n["look"])} if n.get("look") else {"from": n.get("from")},
                        "row": {k: row[k] for k in ROW_SHAPES if row.get(k) is not None} if row else None,
                        "rec": got and got["rec"], "traits": bool(got and got["traits"])})
    return res


# ---- the made faces and their record ------------------------------------------------------------------------------

FEW = 8                      # files fetched one by one at a restore; more are fetched together
RECORD = "accepted.json"      # beside the files: {form key: what was made, from what, when, and the two files' digests}
STORE = "s3://argonia-private-050977237313/nw/faces/kept"      # every made pair, each file under its digest
PRUNE_MAX_SHARE = 25   # percent of the made faces one build may take out for people who are no longer there
BAKE_AFTER_MAX_SHARE = 10   # percent of the people a sealed build may leave to bake after its lay


def folder(root: Path | None = None) -> Path:
    return (root or DERIVED) / FOLDER


def accepted(f: Path) -> dict[str, dict]:
    s = f / RECORD
    return json.loads(s.read_text()) if s.exists() else {}


def _keep(f: Path, acc: dict) -> None:
    _write(f / RECORD, json.dumps(acc, indent=1, sort_keys=True).encode())


def _write(p: Path, data: bytes) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".part")
    tmp.write_bytes(data)
    tmp.replace(p)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _accept(acc: dict, f: Path, e: dict, kind: str, why: str) -> None:
    """Record the pair on disk as this person's made face."""
    import datetime
    acc[e["fk"]] = {"place": e["place"], "id": e["id"], "name": e["name"], "kind": kind, "shape": e["shape"], "look": e["look"],
                    "row": e["row"], "rec": e["rec"], "files": {p: _sha(f / p) for p in pair(e["fk"])}, "why": why,
                    "made": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="microseconds")}


def state_of(e: dict, r: dict | None) -> str:
    """`new` no face made yet; `made` the face stands; `edit` this person was edited in what shapes their face, or an
    agent ordered it (`edit`); `moved` their built record or look is other than the face was made from and nobody
    edited them: a fault of whatever moved it, never a reason to make the face again."""
    if r is None:
        return "new"
    if r.get("edit"):
        return "edit"
    if e["shape"] == r["shape"] and e["rec"] == r["rec"]:
        return "made"
    return "edit" if e["row"] != r["row"] or (e["row"] is None and e["shape"] != r["shape"]) else "moved"


def sort_people(people: list[dict], f: Path, dump=None, exists=None) -> dict:
    """{"bake": {form key: name}, "copy": [entry], "template": [entry], "made": [entry], "moved": [entry], "edit": {form
    keys edited}}. `dump()` and `exists(path)` are asked only for a person with no look of their own and no made face:
    where their source's baked pair or their template's is."""
    acc = accepted(f)
    out = {"bake": {}, "copy": [], "template": [], "made": [], "moved": [], "edit": set(), "no_face": []}
    for e in people:
        st = state_of(e, acc.get(e["fk"]))
        if st in ("made", "moved"):
            out[st].append(e)
            continue
        if st == "edit":
            out["edit"].add(e["fk"])
        if e["look"]:
            out["bake"][e["fk"]] = e["name"]
            continue
        ff = ((dump() if dump else {}).get(e["fk"]) or {}).get("face_from") if e["traits"] else e["fk"]
        if ff and ff != e["fk"]:
            out["template" if ff.startswith(PLUGIN + ":") or exists is None or all(map(exists, pair(ff))) else "no_face"].append(e)
        elif exists is None or all(map(exists, pair(e["from"]))):
            out["copy"].append(e)
        else:
            out["bake"][e["fk"]] = e["name"]       # no baked pair to copy: the record of ours is baked
    return out


def build(people: list[dict], resolver, root: Path | None = None, places: set[str] | None = None, dump=None) -> dict:
    """Make the face of everyone who has none, and of everyone edited: a copy's pair now, a bake's name onto the bake
    list. A made face is never written. Of `places` (the places the plugin holds, whole), the face of a person who is
    no longer there is taken out."""
    f = folder(root)
    f.mkdir(parents=True, exist_ok=True)
    acc, made = accepted(f), []
    if not acc and any((f / "meshes").rglob("*.nif")):
        raise SystemExit(f"faces build refused: {f} holds faces and no {RECORD}: put the record back first (python -m tools.places.faces restore)")
    s = sort_people(people, f, dump, lambda p: resolver.ident(_key(p)) is not None)
    for e in s["copy"]:
        nif, dds = (resolver.read(_key(p)) for p in pair(e["from"]))
        for p, data in zip(pair(e["fk"]), (retint(nif, e["fk"]), dds)):
            _write(f / p, data)
        _accept(acc, f, e, "copy", "edited" if e["fk"] in s["edit"] else "new")
        _keep(f, acc)
        made.append(e["fk"])
    here = {e["fk"] for e in people}
    gone = [k for k, r in acc.items() if places is not None and r["place"] in places and k not in here]
    if len(acc) >= 10 and len(gone) * 100 > len(acc) * PRUNE_MAX_SHARE and not os.environ.get("FACES_ALLOW_PRUNE"):
        raise SystemExit(f"faces build refused: it would remove {len(gone)} of {len(acc)} made faces for {len(people)} people "
                         f"(over {PRUNE_MAX_SHARE}%): is the people list whole? FACES_ALLOW_PRUNE=1 if so")
    for k in gone:
        for p in acc.pop(k)["files"]:
            (f / p).unlink(missing_ok=True)
    for e in s["made"]:          # an edit that left the face as it was is part of what the face was made from now on
        acc[e["fk"]]["row"] = e["row"]
    if acc != accepted(f):
        _keep(f, acc)
    _write(f / "bake.json", json.dumps(s["bake"], indent=1, sort_keys=True).encode())
    return {"made": made, "kept": len(s["made"]) + len(s["moved"]), "removed": gone, "to_bake": len(s["bake"]),
            "edited": sorted(s["edit"]), "folder": str(f)}


def bake_list(root: Path | None = None) -> dict[str, str]:
    """The people the Creation Kit must bake, {form key: name}, as the last build listed them."""
    b = folder(root) / "bake.json"
    return json.loads(b.read_text()) if b.exists() else {}


def take_baked(src: Path, people: list[dict], root: Path | None = None) -> dict:
    """Take the Creation Kit's output folder (its meshes/ and textures/ under facegendata) into ours: of the people on
    the bake list alone, each whose two files came back is recorded as made; the rest stay on the list. The kit bakes
    everyone of the plugin: what it gives for a person who has a made face is not taken."""
    f = folder(root)
    acc, todo, taken = accepted(f), bake_list(root), []
    files = {p.relative_to(src).as_posix().lower(): p for p in src.rglob("*") if p.is_file()}
    for e in people:
        got = [files.get(p) for p in pair(e["fk"])]
        if e["fk"] not in todo or not all(got):
            continue
        if e["fk"] in acc and [_sha(g) for g in got] == [acc[e["fk"]]["files"].get(p) for p in pair(e["fk"])]:
            continue        # an edited person's old face, lying where the kit writes: they are still to be made
        for p, g in zip(pair(e["fk"]), got):
            _write(f / p, g.read_bytes())
        _accept(acc, f, e, "bake", "edited" if e["fk"] in acc else "new")
        _keep(f, acc)
        taken.append(e["fk"])
    left = {k: v for k, v in todo.items() if k not in taken}
    _write(f / "bake.json", json.dumps(left, indent=1, sort_keys=True).encode())
    return {"taken": len(taken), "still_missing": sorted(left)}


def share_baked(src: Path, dst: Path) -> list[str]:
    """Every face made in src after dst's own (a bake made during an update goes into the checked game files' copy)
    into dst with its record, so the next game files carry it. Returns the form keys copied."""
    sa, da = accepted(src), accepted(dst)
    done = []
    for k, r in sorted(sa.items()):
        if (k in da and da[k]["made"] >= r["made"]) or any(not (src / p).exists() or _sha(src / p) != h for p, h in r["files"].items()):
            continue
        for p in r["files"]:
            _write(dst / p, (src / p).read_bytes())
        da[k] = r
        done.append(k)
    if done:
        _keep(dst, da)
    return done


def altered(root: Path | None = None) -> list[tuple]:
    """Every made face whose files are not the ones recorded, each named: the quick check that a face was not altered
    without an edit."""
    f, out = folder(root), []
    acc = accepted(f)
    for k, r in sorted(acc.items()):
        for p, h in r["files"].items():
            got = _sha(f / p) if (f / p).exists() else None
            if got != h:
                out.append(("altered" if got else "lost", r["place"], f"{r['name']} ({r['id']}, {k})",
                            f"{p} is {'not the file made' if got else 'not there'}: python -m tools.places.faces restore puts it back"))
    known = {p for r in acc.values() for p in r["files"]}
    for p in sorted(f.rglob("*")):
        rel = p.relative_to(f).as_posix()
        if p.is_file() and rel.startswith(("meshes/", "textures/")) and rel not in known:
            out.append(("unrecorded", "-", rel, "a face file no record says was made: made by hand or by an old tool"))
    return out


def findings_of(people: list[dict], root: Path | None = None, dump=None, exists=None) -> list[tuple]:
    f = folder(root)
    s = sort_people(people, f, dump, exists)
    out, who = altered(root), lambda e: f"{e['name']} ({e['id']}, {e['fk']})"
    out += [("moved", e["place"], who(e), "their built record or look is not what their face was made from, and nobody edited them: put "
             "back what moved it, or order the face again (python -m tools.places.faces edit <id> --why ...)") for e in s["moved"]]
    out += [("not_built", e["place"], who(e), "run python -m tools.places.faces build") for e in s["copy"]]
    out += [("no_face", e["place"], who(e), "their template's baked pair is not in the player's files") for e in s["no_face"]]
    by = {e["fk"]: e for e in people}
    return out + [("not_baked", by[k]["place"], who(by[k]), "no baked face yet: infra/gpu-box/records_jobs.sh facegen") for k in s["bake"]]


def whole(people: list[dict], root: Path | None = None, dump=None, exists=None) -> dict:
    """What a lay needs of the faces folder: every person's pair present, but those on the bake list (baked after the
    lay). {people, have, to_bake, missing: [form key]}."""
    f = folder(root)
    s = sort_people(people, f, dump, exists)
    missing = [e["fk"] for e in s["copy"] + s["no_face"]]
    missing += [e["fk"] for e in s["made"] + s["moved"] if not all((f / p).exists() for p in pair(e["fk"]))]
    missing += [e["fk"] for e in people if e["rec"] is None and e["fk"] not in missing]
    return {"people": len(people), "have": len(people) - len(missing), "to_bake": len(s["bake"]), "missing": missing}


def whole_rc(w: dict, fast: bool = False) -> int:
    """0 when the faces folder may go with the plugin. A fast update carries a whole new place, whose people are all
    new: they are baked on the play machine by the update itself, straight after the plugins are laid, so their share
    is said and stops nothing (2026-12-23, Gideon: 70 of 194)."""
    if w["missing"] or not w["people"]:
        return 1
    if w["to_bake"] * 100 > w["people"] * BAKE_AFTER_MAX_SHARE:
        print(f"faces: {w['to_bake']} of {w['people']} people have no baked face yet: the update bakes them on the play "
              f"machine after the plugins are laid{'' if fast else ': over the share a full update allows'}", file=sys.stderr)
        return 0 if fast else 1
    return 0


def order(ids: list[str], why: str, root: Path | None = None) -> list[str]:
    """Mark the named people's faces to be made again (`edit`), by person id or form key: the one way a face is made
    again without a change to the person's own row (a new horn mesh, a face the owner rejects)."""
    f = folder(root)
    acc, done = accepted(f), []
    for k, r in acc.items():
        if k in ids or r["id"] in ids:
            r["edit"] = why
            done.append(k)
    if len(done) != len(set(ids)):
        raise SystemExit(f"faces edit: {len(done)} of {len(set(ids))} of those have a made face; nothing marked")
    _keep(f, acc)
    return done


def made_looks(place_id: str, rows: list[dict], root: Path | None = None) -> dict[str, dict]:
    """{person id: look} of a place's people whose face is made and who were not edited since in what shapes it. The
    place's plan gives them this look again, whatever the drawing code, the profiles or a new neighbour would draw."""
    by = {r["id"]: {k: r[k] for k in ROW_SHAPES if r.get(k) is not None} for r in rows}
    return {r["id"]: r["look"] for r in accepted(folder(root)).values()
            if r["place"] == place_id and r["look"] and r["id"] in by and by[r["id"]] == r["row"]}


# ---- the store ----------------------------------------------------------------------------------------------------

def _aws(*a: str) -> str:
    import subprocess
    r = subprocess.run(["aws", "s3", *a], capture_output=True, text=True)
    if r.returncode and not (a[0] == "ls" and not r.stderr.strip()):      # an empty listing exits 1 and says nothing
        raise SystemExit(f"aws s3 {a[0]}: {r.stderr.strip()[:300]}")
    return r.stdout


def store(root: Path | None = None, aws=_aws) -> int:
    """Every made face's files into the private bucket, each under its digest, those already there left alone, then the
    record itself. Returns how many files were sent."""
    import tempfile
    f = folder(root)
    acc, mark = accepted(f), f / "stored"      # the record last stored: with nothing made since, nothing is asked
    if not acc or (mark.exists() and mark.read_text() == _sha(f / RECORD)):
        return 0
    bad = [x for x in altered(root) if x[0] != "unrecorded"]
    if bad:
        raise SystemExit(f"faces store: {len(bad)} made face file(s) are not as made ({bad[0][2]}): nothing stored")
    held = {ln.split()[-1] for ln in aws("ls", STORE + "/").splitlines() if ln.split()}
    want = {h: f / p for r in acc.values() for p, h in r["files"].items() if h not in held}
    with tempfile.TemporaryDirectory(dir=f.parent) as t:
        for h, p in want.items():
            os.link(p, Path(t) / h)
        if want:
            aws("cp", "--only-show-errors", "--recursive", t, STORE + "/")
    aws("cp", "--only-show-errors", str(f / RECORD), STORE + "/" + RECORD)
    _write(mark, _sha(f / RECORD).encode())
    return len(want)


def restore(root: Path | None = None, aws=_aws) -> list[str]:
    """Every made face file that is lost or altered put back from the bucket, byte for byte; with no record here, the
    record first."""
    import tempfile
    f = folder(root)
    f.mkdir(parents=True, exist_ok=True)
    if not (f / RECORD).exists():
        aws("cp", "--only-show-errors", STORE + "/" + RECORD, str(f / RECORD))
    lost = [(p, h) for r in accepted(f).values() for p, h in r["files"].items()
            if not (f / p).exists() or _sha(f / p) != h]
    with tempfile.TemporaryDirectory(dir=f.parent) as t:
        if len(lost) > FEW:     # one listing of the whole store; a call for each file took over a second (2026-12-26)
            aws("cp", "--only-show-errors", "--recursive", STORE + "/", t)
        for p, h in lost:
            got = Path(t) / h
            if len(lost) <= FEW:
                aws("cp", "--only-show-errors", f"{STORE}/{h}", str(got))
            if not got.exists() or _sha(got) != h:
                raise SystemExit(f"faces restore: the stored copy of {p} is not the file made")
            _write(f / p, got.read_bytes())
    return [p for p, _ in lost]


def main(argv: list[str]) -> int:
    cmd, rest = (argv[0] if argv else "plan"), argv[1:]
    if cmd == "share":   # faces share <from folder> <into folder>: the update's bake back to the check's folder
        got = share_baked(Path(rest[0]), Path(rest[1]))
        print(f"faces: {len(got)} face(s) made there taken here ({', '.join(got[:8])})")
        return 0
    if cmd == "edit":
        if "--why" not in rest or not rest[:rest.index("--why")] or not rest[rest.index("--why") + 1:]:
            raise SystemExit("faces edit <person id> ... --why \"<reason>\"")
        i = rest.index("--why")
        print("faces: to be made again:", ", ".join(order(rest[:i], " ".join(rest[i + 1:]))))
        return 0
    if cmd == "store":
        print(f"faces: {store()} file(s) stored, the rest already were")
        return 0
    if cmd == "restore":
        print(f"faces: {len(restore())} file(s) put back")
        return 0
    if cmd == "plan":
        people, findings, _ = gather(OUT, only=rest or None)
        for e in people:
            print(f"{e['place']}\t{e['name']}\t{e['fk']}\t{e['kind']}\t{e['face']}")
        by: dict[str, dict] = {}
        for e in people:
            by.setdefault(e["place"], dict.fromkeys(KINDS, 0))[e["kind"]] += 1
        for pid, c in sorted(by.items()):
            print(f"# {pid}: {sum(c.values())} people, " + ", ".join(f"{c[k]} {v}" for k, v in KINDS.items()))
        for x in findings:
            print("FINDING", *x, sep="\t")
        print(f"faces: {len(people)} people, {len(findings)} findings")
        return 0
    if cmd not in ("build", "take", "check", "whole"):
        print(__doc__)
        return 2
    from functools import cache

    @cache
    def res():
        from tools.places.assets.resolve import Resolver
        return Resolver(derived=None)

    @cache
    def dump():
        return {n["fk"]: n for n in _dump(OUT)["npcs"]}

    def exists(p):
        return res().ident(_key(p)) is not None

    class Lazy:          # the player's files are opened only when a copy is to be made
        read = staticmethod(lambda k: res().read(k))
        ident = staticmethod(lambda k: res().ident(k))
    people = people_of(OUT)
    places = set(PP.all_places(json.loads((OUT / "plugin" / "build.json").read_text())))
    if cmd == "take":
        print(json.dumps(take_baked(Path(rest[0]), people)))
        return 0
    if cmd == "build":
        print(json.dumps(build(people, Lazy, places=places, dump=dump)))
        if rest[:1] != ["--whole"]:
            return 0
    if cmd in ("build", "whole"):
        # the seal's test: every person of every place the plugin holds has their face, but those to bake after the lay
        w = whole(people, dump=dump, exists=exists)
        rc, w = whole_rc(w, bool(os.environ.get("FACES_FAST"))), w | {"missing": w["missing"][:10]}
        print(json.dumps(w), file=open(rest[1], "w") if cmd == "build" else sys.stdout)
        return rc
    findings = findings_of(people, dump=dump, exists=exists)
    if "--before-bake" in rest:      # a missing bake is the update's own next step, not a finding yet
        findings = [x for x in findings if x[0] != "not_baked"]
    for x in findings:
        print("FINDING", *x, sep="\t")
    print(f"faces: {len(people)} people, {len(accepted(folder()))} made faces as made" if not findings else
          f"faces: {len(people)} people, {len(findings)} findings")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
