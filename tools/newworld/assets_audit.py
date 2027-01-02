"""Every mesh, texture and sound our New World plugins name, checked against what the New World card stages.

For each record our plugins hold (the world file and the places plugin; any record type), every asset path it
names (MODL/MOD2-5 and any other string sub-record ending in an asset extension, TXST TX00-TX07, weather cloud
layers, sound files) is resolved as the game resolves it on the NewWorld card (tools/places/assets/resolve.py:
loose winners of the profile's install record, then archives a load order actually loads). Each NIF found is read
for every texture path it names (BSShaderTextureSet, BSEffectShaderProperty, any length-prefixed `.dds` string).
A missing file is ranked by the placed uses that reach it: references to a base (REFR/ACHR NAME), land quadrants
that carry a landscape texture (LAND BTXT/ATXT), and through the LTEX the grass (GNAM) and texture set (TNAM).

    python -m tools.newworld.assets_audit [--json OUT] [--plugin PATH ...]

Exit 1 when anything is missing (the readback gate)."""
from __future__ import annotations

import argparse
import json
import math
import re
import struct
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ALIASES = REPO / "mods/texture-aliases.json"          # laid by the stack at stage time (stack.py lay_aliases)
ALLOWED = REPO / "newworld/sources/assets_missing_allowed.json"  # path -> why it may stay missing
PLUGINS = [REPO / "out/newworld/plugin/ArgoniaNewWorld.esm", REPO / "out/places/plugin/ArgoniaNWPlaces.esp"]
ROOTS = {".nif": "meshes", ".dds": "textures", ".wav": "sound", ".xwm": "sound", ".fuz": "sound"}
# path-bearing sub-records that are not plain zstrings ending in an extension are none in SSE; the scan is generic
_ASSET = re.compile(rb"^[\x20-\x7e]+\.(nif|dds|wav|xwm|fuz)$", re.I)
_DDS = re.compile(rb"\.dds", re.I)
# references to a base (counted as placed uses)
_PLACED = {"REFR", "ACHR", "PGRE", "PHZD"}
# the master record types that carry a model or texture (read from a master for the bases we use)
MODEL_SIGS = {"GRAS", "LTEX", "TXST", "STAT", "MSTT", "TREE", "FLOR", "ACTI", "FURN", "CONT", "DOOR", "LIGH", "MISC",
              "SCOL", "WATR", "INGR", "ALCH", "BOOK", "WEAP", "ARMO", "AMMO", "KEYM", "SLGM", "IDLM", "ADDN", "NPC_",
              "EFSH", "SNDR", "SOUN", "MATO", "HAZD", "PROJ", "EXPL", "ARTO", "TACT", "BPTD", "CREA"}


def nif_textures(data: bytes) -> list[str]:
    """Every texture path a NIF names: each `.dds` that ends a length-prefixed string (NIF strings are u32 length +
    bytes, in the header string table and in BSShaderTextureSet / effect shader blocks)."""
    out = set()
    for m in _DDS.finditer(data):
        end = m.end()
        for start in range(end - 4, max(3, end - 260), -1):
            if not 0x20 <= data[start] <= 0x7e:
                break
            if struct.unpack_from("<I", data, start - 4)[0] == end - start:
                out.add(data[start:end].decode("ascii").lower())
                break
    return sorted(out)


def asset_paths(subs: list[tuple[str, bytes]]) -> list[tuple[str, str]]:
    """(sub-record, path) for every sub-record that is one asset path."""
    out = []
    for sig, d in subs:
        s = d.rstrip(b"\0")
        if 4 < len(s) < 260 and b"\0" not in s and _ASSET.match(s):
            out.append((sig, s.decode("ascii")))
    return out


def norm_asset(path: str) -> str:
    from tools.places.assets.resolve import norm
    ext = Path(path.lower()).suffix
    root = ROOTS.get(ext, "meshes")
    p = path.replace("/", "\\").lower()
    if p.lstrip("\\").removeprefix("data\\").startswith("music\\"):  # a music track (MUST ANAM) is Data\Music\..., not sound
        root = "music"
    cut = p.find("\\data\\" + root + "\\")      # an authoring tool's absolute path: the game reads from data\
    return norm(p[cut + 6:] if cut >= 0 else p, root)


def loaded_archive(name: str, active: set[str]) -> bool:
    """A BSA the game loads: the vanilla set and Creation Club archives by ini, else one named after an active plugin
    (`<plugin>.bsa` or `<plugin> - <anything>.bsa`)."""
    n = name.lower()
    if n.startswith(("skyrim - ", "cc")) or n in {"update.bsa", "dawnguard.bsa", "hearthfires.bsa", "dragonborn.bsa",
                                                 "marketplacetextures.bsa", "_resourcepack.bsa"}:
        return True
    stem = n[:-4]
    # a plugin's own name may hold " - " (Odin - Skyrim Magic Overhaul): the archive is the plugin's name, or it
    # followed by " - " and a suffix (Odin - Skyrim Magic Overhaul - Textures)
    return any(stem == p or stem.startswith(p + " - ") for p in active)


class Audit:
    def __init__(self, resolver, active: set[str] | None = None, masters=(), vanilla_named=b"", aliases=None, allowed=None):
        self.R, self.masters, self.vanilla = resolver, list(masters), vanilla_named.lower()
        self.aliases = {k.replace("/", "\\").lower(): v for k, v in (aliases or {}).items()}  # wanted -> [mod, path]
        self.allowed = {k.replace("/", "\\").lower(): v for k, v in (allowed or {}).items()}
        if active is not None:
            self.R._arcs = [(n, a) for n, a in resolver.archives() if loaded_archive(n, active)]
        self._nif: dict[str, list[str] | None] = {}

    def nif(self, key: str) -> list[str] | None:
        if key not in self._nif:
            b = self.R.read(key)
            if b is None and key in self.aliases:      # an aliased mesh: the mod's own file at its real path
                f = self.R._find(self.R.stack / "MO2" / "mods" / self.aliases[key][0], self.aliases[key][1].lower())
                b = f.read_bytes() if f else None
            self._nif[key] = None if b is None else nif_textures(b)
        return self._nif[key]

    def swapped(self, key: str, subs) -> set[str]:
        """The textures a record's alternate textures (MODS) replace on its model: those only the swapped shapes name.
        The engine never loads them, so a missing one shows nothing."""
        mods = next((d for sig, d in subs if sig == "MODS"), None)
        if not mods or len(mods) < 4:
            return set()
        names, o = set(), 4
        for _ in range(struct.unpack_from("<I", mods)[0]):
            n = struct.unpack_from("<I", mods, o)[0]
            names.add(mods[o + 4:o + 4 + n].decode("ascii", "replace").lower())
            o += 4 + n + 8
        b = self.R.read(key)
        if b is None:
            return set()
        from tools.newworld.place import texsets
        kept, gone = set(), set()
        for sh in texsets.shapes(b):
            (gone if sh.name.lower() in names else kept).update(norm_asset(texsets.tex_key(t)) for t in sh.slots if t)
        return gone - kept

    def run(self, plugins) -> dict:
        """plugins: esm.Plugin objects. Returns {checked, missing: [{path, kind, records, uses, via}], ...}."""
        uses: Counter = Counter()            # form key -> placed uses
        ltex_quads: Counter = Counter()
        recs = {}
        for p in plugins:
            for r in p.records():
                if r.sig in _PLACED:
                    b = r.ref("NAME")
                    if b:
                        uses[b] += 1
                elif r.sig == "LAND":
                    for sig, d in r.subs:
                        if sig in ("BTXT", "ATXT") and len(d) >= 4:
                            v = struct.unpack_from("<I", d)[0]
                            if v:
                                ltex_quads[p.form_key(v)] += 1
                elif r.sig not in ("CELL", "WRLD", "NAVM"):
                    recs[r.key] = r
        for k, n in ltex_quads.items():
            uses[k] += n
            lt = recs.get(k)
            if lt is not None:
                for t in [lt.ref("TNAM")] + [lt.plugin.form_key(struct.unpack_from("<I", g)[0]) for g in lt.all("GNAM")]:
                    if t:
                        uses[t] += n
        need: dict[str, dict] = {}             # asset key -> {records, uses, via}

        def want(key: str, rec, via: str | None):
            e = need.setdefault(key, {"records": set(), "uses": 0, "via": set()})
            if rec.edid not in e["records"]:
                e["records"].add(rec.edid or rec.key)
                e["uses"] += uses.get(rec.key, 0)
            if via:
                e["via"].add(via)

        if self.masters:                       # the foreign bases our refs, land and grass lists use
            refd = {k for k in uses if k not in recs}
            for m in self.masters:
                for r in m.records():
                    if r.key in refd and r.key not in recs:
                        recs[r.key] = r
        for r in recs.values():
            for _sig, path in asset_paths(r.subs):
                key = norm_asset(path)
                want(key, r, None)
                if key.endswith(".nif"):
                    swapped = self.swapped(key, r.subs) if _sig == "MODL" else set()
                    for t in self.nif(key) or ():
                        if norm_asset(t) not in swapped:
                            want(norm_asset(t), r, key)
        missing = []
        for key, e in need.items():
            if key not in self.aliases and self.R.where(key) is None:
                missing.append({"path": key, "kind": ROOTS.get(Path(key).suffix, "?"), "records": sorted(e["records"]),
                                "uses": e["uses"], "via": sorted(e["via"])})
        for m in missing:                      # a path Skyrim.esm itself names and the game lacks is vanilla's own
            name = m["path"].split("\\", 1)[1].encode()
            m["vanilla_too"] = bool(self.vanilla) and name in self.vanilla
            m["allowed"] = self.allowed.get(m["path"])
        missing.sort(key=lambda m: (m["vanilla_too"] or bool(m["allowed"]), -m["uses"], m["path"]))
        gate = [m for m in missing if not m["vanilla_too"] and not m["allowed"]]
        return {"records": len(recs), "assets": len(need), "missing": missing,
                "missing_meshes": sum(m["kind"] == "meshes" for m in gate),
                "missing_textures": sum(m["kind"] == "textures" for m in gate),
                "vanilla_too": sum(m["vanilla_too"] for m in missing),
                "allowed": sum(bool(m["allowed"]) and not m["vanilla_too"] for m in missing)}


GAME = ("Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm")
PLACED = {"CELL", "WRLD", "DIAL", "NAVI"}   # groups of placed things, ground and talk: they name records, never a model
WATER = REPO / "docs/research/skyrim/water-models.jsonl"   # the game's own water models, as measured


def record_kinds(path: Path) -> set[str]:
    """Every top-level group of a plugin but the PLACED ones, by its group headers."""
    import struct
    out = set()
    with open(path, "rb") as f:
        off = 24 + struct.unpack("<I", f.read(8)[4:])[0]
        while True:
            f.seek(off)
            h = f.read(12)
            if len(h) < 12:
                return out - PLACED
            out.add(h[8:12].decode("ascii"))
            off += struct.unpack("<I", h[4:8])[0]


def water_models(path: Path = WATER) -> set[str]:
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    return {norm_asset(r["model"]) for r in rows if r.get("model") and r.get("from", "the game") == "the game"}


def engine_overrides(resolver, masters, water=frozenset(), own=frozenset(), allowed=()) -> list[dict]:
    """Every model that a record of the game's own names, of every kind, whose load-order winner is a loose file a
    staged mod lays over the game's, and that names a texture nothing staged holds (BM&V's watersplash.nif naming
    water_ring.dds was the black splash in every water; six of its falls and churns named a mist sheet nobody ships).
    The winner is the install record's (the last mod in the card's order that lays the path). A model of `water` (the
    game's water, which our places stand in) is a fault under any mod's copy, unless the path is in `own`: the game's
    own file laid again by a row's `vanilla_files`."""
    out, seen = [], set()
    for r in (r for m in masters for r in m.records()):
        for _sig, path in asset_paths(r.subs):
            key = norm_asset(path)
            mod = resolver.loose.get(key)
            if key in seen or not key.endswith(".nif") or not mod:
                continue
            seen.add(key)
            f = resolver.loose_file(key)
            gone = [t for t in nif_textures(f.read_bytes()) if resolver.where(norm_asset(t)) is None
                    and norm_asset(t) not in allowed] if f else []
            covered = key in water and (mod, key) not in own
            if gone or covered:
                out.append({"path": key, "mod": mod, "record": r.edid, "missing": gone, "water": covered})
    return out


def own_files(manifest: Path = REPO / "mods/dependencies.json") -> set[tuple[str, str]]:
    """(mod, path) of each of the game's own files that a row of the stack lays again (`vanilla_files`)."""
    return {(m["id"], rel.replace("/", "\\").lower()) for m in json.loads(manifest.read_text())["mods"]
            for rel in m.get("vanilla_files", {})}


def active_plugins(profile_dir: Path) -> set[str]:
    f = profile_dir / "plugins.txt"
    names = {"skyrim", "update", "dawnguard", "hearthfires", "dragonborn", "argonianewworld", "argonianwplaces"}
    if f.exists():
        for ln in f.read_text(errors="replace").splitlines():
            if ln.startswith("*"):
                names.add(ln[1:].strip().rsplit(".", 1)[0].lower())
    return names


# ---- worn-mesh audit: what the place people wear, read from the NIFs themselves -------------------------------
HUMAN_BODY = ("femalehands", "femalebody", "handmale", "malehands", "malebody")  # human body shapes and textures;
# the female names come first because they hold the male ones ("femalehands" contains "malehands")
BEAST_SKIN = ("textures\\actors\\character\\argonian", "textures\\actors\\character\\khajiit")  # a beast's own skin
SKIN_TINT, FACE_TINT, ENV_MAP, EYE_ENV_MAP = 5, 4, 1, 16  # BSLightingShaderProperty shader types
# Proven outfits of ours (Karsh-Naal's and Ashgate's people, worn without fault in the owner's walk of 2026-12-02)
# use no env-mapped shape; add a mesh here only once the owner has seen it worn. A mesh path (data path, any case,
# any slashes) is allowed when it ends with an entry.
# Derived by flattening each person's outfit (OTFT, levelled lists, ARMO) in the two plans' people to the ArmorAddons
# that serve ArgonianRace and running this audit on their meshes: these four env-map, so they are listed.
WORN_ENVMAP_OK: frozenset[str] = frozenset({
    "armor/amuletsandrings/silverring_1.nif",
    "armor/naga priest/f/outfitf_1.nif",
    "armor/naga priest/m/dawnguardbody3m_1.nif",
    "armor/naga savage/f/dx_wh_bra_1.nif",
})
# worn meshes the game proved unsound that no reading of the file explains: path (forward slashes, from meshes/) ->
# what the game showed; a person wearing one fails the worn audit like any other fault
WORN_PROVEN_BAD: dict[str, str] = {
    "argonia/an-wamasu/2beltedrobe_0.nif": "the game drew huge dark slabs from its wearer and crashed in its skin "
    "partition on equip (walk of Highwater, Teel-Fen and Jal-Veesa, 2026-12-03, #118)",
    "argonia/an-wamasu/2beltedrobe_1.nif": "the _1 half of argonia/an-wamasu/2beltedrobe_0.nif, proven unsound in game",
}
MORPH_SPIKE = 30.0  # game units: a vertex the _0 and _1 meshes place further apart than this tears when weight blends
_PHYS = re.compile(r"hdt|smp|\.xml$|\.hkx$", re.I)
_PHYS_BLOCKS = ("NiStringExtraData", "BSBehaviorGraphExtraData")


class WornNif:
    """A Skyrim SE NIF (20.2.0.7) read as far as the worn audit needs: header strings and block types, and per
    shape its name, vertex count, skin bones (names of the nodes the skin instance lists) and whether every
    vertex, normal and tangent float is finite (BSTriShape positions and bitangent X; NiTriShapeData arrays)."""

    def __init__(self, b: bytes):
        self.b = b
        if not b.startswith(b"Gamebryo File Format"):
            raise ValueError("not a NIF")
        o = b.index(b"\n") + 1
        version, endian, _user, n = struct.unpack_from("<IBII", b, o)
        if version != 0x14020007 or endian != 1:
            raise ValueError(f"NIF version {version:#x} unsupported")
        o += 13
        self.bsver = struct.unpack_from("<I", b, o)[0]
        o += 4
        for _ in range(3):
            o += 1 + b[o]
        if self.bsver >= 103:
            o += 1 + b[o]
        nt = struct.unpack_from("<H", b, o)[0]
        o += 2
        types = []
        for _ in range(nt):
            ln = struct.unpack_from("<I", b, o)[0]
            types.append(b[o + 4:o + 4 + ln].decode("ascii"))
            o += 4 + ln
        idx = struct.unpack_from(f"<{n}H", b, o)
        o += 2 * n
        self.types = [types[i & 0x7FFF] for i in idx]
        sizes = struct.unpack_from(f"<{n}I", b, o)
        o += 4 * n
        ns = struct.unpack_from("<I", b, o)[0]
        o += 8
        self.strings = []
        for _ in range(ns):
            ln = struct.unpack_from("<I", b, o)[0]
            self.strings.append(b[o + 4:o + 4 + ln].decode("latin-1"))
            o += 4 + ln
        o += 4 + 4 * struct.unpack_from("<I", b, o)[0]
        self.offsets = []
        for sz in sizes:
            self.offsets.append(o)
            o += sz

    def name(self, i: int) -> str:
        k = struct.unpack_from("<i", self.b, self.offsets[i])[0]
        return self.strings[k] if 0 <= k < len(self.strings) else ""

    def _av_end(self, o: int) -> int:
        ne = struct.unpack_from("<I", self.b, o + 4)[0]
        o += 8 + 4 * ne + 4  # name, extra count, refs, controller
        return o + 4 + 12 + 36 + 4 + 4  # flags, translation, rotation, scale, collision

    def _floats_ok(self, o: int, n: int) -> bool:
        return all(math.isfinite(v) for v in struct.unpack_from(f"<{n}f", self.b, o))

    def _bones(self, ref: int) -> list[str]:
        if ref < 0 or ref >= len(self.types) or "SkinInstance" not in self.types[ref]:
            return []
        o = self.offsets[ref] + 12
        nb = struct.unpack_from("<I", self.b, o)[0]
        refs = struct.unpack_from(f"<{nb}i", self.b, o + 4)
        return [self.name(r) for r in refs if r >= 0]

    def _tri_shape(self, i: int) -> dict:
        o = self._av_end(self.offsets[i])
        skin, shader = struct.unpack_from("<ii", self.b, o + 16)
        o += 16 + 4 + 4 + 4  # bounds, skin, shader, alpha
        # the triangle count is a ushort below BS version 130 (Skyrim SE is 100), a uint from it
        gap = 2 if self.bsver < 130 else 4
        desc, nv, size = struct.unpack_from(f"<Q{gap}xHI", self.b, o)
        o += 14 + gap
        vsize, attrs = (desc & 0xF) * 4, (desc >> 44) & 0xFFF
        ok = True
        if size and vsize and attrs & 1:
            for v in range(nv):
                ok = ok and self._floats_ok(o + v * vsize, 4 if attrs & 0x10 else 3)
        bones = self._bones(skin)
        unweighted, skin_faults, pos = 0, [], []
        if not size and bones:
            # a skinned shape of Skyrim SE keeps its vertices in its skin partition, not in the shape
            nv, ok, unweighted = self._partition_verts(skin, len(bones))
            skin_faults, pos = self._partition_faults(skin, len(bones), desc)
        stype, texs = self._shader(shader)
        return {"name": self.name(i), "verts": nv, "bones": bones, "finite": ok, "stype": stype,
                "texs": texs, "unweighted": unweighted, "skin_faults": skin_faults, "pos": pos}

    def _partition_faults(self, skin: int, nbones: int, shape_desc: int) -> tuple[list[str], list[tuple]]:
        """(faults, vertex positions) of a skinned BSTriShape's NiSkinPartition read whole (SSE layout: per partition
        its counts, bone palette, vertex map, weights, strips, triangles, bone indices, LOD level and global flag,
        vertex descriptor and the triangles copy that indexes the shared vertex array). Faults: a partition count
        other than the dismember skin's, a vertex descriptor other than the shape's, a palette bone past the skin's
        bone list, a vertex map or triangle past the vertex array, a vertex weighted to a bone outside its
        partition's palette (the vertex array's indices name the skin's bone list), a block that does not end where
        its size says. A partition block holding only its vertex array is read for nothing more."""
        b = self.b
        so = self.offsets[skin]
        part = struct.unpack_from("<i", b, so + 4)[0]
        if part < 0 or part >= len(self.types) or self.types[part] != "NiSkinPartition":
            return [], []
        p = self.offsets[part]
        last = part + 1 >= len(self.offsets)    # the last block ends where the footer (its root list) begins
        end = len(b) if last else self.offsets[part + 1]
        n, dsize, vsize, desc = struct.unpack_from("<IIIQ", b, p)
        p += 20
        if not vsize:
            return [], []
        nv, vb, sk = dsize // vsize, p, ((desc >> 28) & 0xF) * 4
        pos = [struct.unpack_from("<3f", b, vb + v * vsize) for v in range(nv)]
        p += dsize
        if p >= end - (8 if last else 0):
            return [], pos
        faults = []
        if desc != shape_desc:
            faults.append(f"its skin partition's vertex format {desc:#x} is not the shape's {shape_desc:#x}")
        if self.types[skin] == "BSDismemberSkinInstance":
            nd = struct.unpack_from("<I", b, so + 16 + 4 * nbones)[0]
            if nd != n:
                faults.append(f"its dismember skin names {nd} partitions, its skin partition holds {n}")
        try:
            for k in range(n):
                pnv, nt, npal, ns, nw = struct.unpack_from("<5H", b, p)
                p += 10
                pal = struct.unpack_from(f"<{npal}H", b, p)
                p += 2 * npal
                vmap = struct.unpack_from(f"<{pnv}H", b, p + 1) if b[p] else tuple(range(pnv))
                p += 1 + (2 * pnv if b[p] else 0)
                p += 1 + (4 * pnv * nw if b[p] else 0)
                p += 2 * ns
                faces = b[p]
                p += 1 + (6 * nt if faces and ns == 0 else 2 * ns if faces else 0)
                p += 1 + (pnv * nw if b[p] else 0)
                p += 2 + 8   # LOD level, global buffer flag, vertex descriptor
                tris = struct.unpack_from(f"<{3 * nt}H", b, p)
                p += 6 * nt
                if any(x >= nbones for x in pal):
                    faults.append(f"skin partition {k} names a bone past the skin's {nbones}")
                if any(x >= nv for x in vmap):
                    faults.append(f"skin partition {k} maps a vertex past the shape's {nv}")
                if any(x >= nv for x in tris):
                    faults.append(f"skin partition {k} has a triangle past the shape's {nv} vertices")
                pals, stray = set(pal), 0
                for v in vmap:
                    if v < nv and desc >> 44 & 0x40:
                        at = vb + v * vsize + sk
                        w = struct.unpack_from("<4e", b, at)
                        stray += any(x > 0 and j not in pals for x, j in zip(w, b[at + 8:at + 12]))
                if stray:
                    faults.append(f"skin partition {k} has {stray} vertices weighted to a bone outside its palette")
        except struct.error:
            return faults + ["its skin partition is shorter than its counts say"], pos
        if p != end and not last:
            faults.append(f"its skin partition ends {p - end:+d} bytes from where its block size says")
        return faults, pos

    def _partition_verts(self, skin: int, nbones: int) -> tuple[int, bool, int]:
        """(vertex count, all positions finite, vertices whose skin weights sum to nothing or name a bone index past
        the skin's bone list) of a skinned BSTriShape's NiSkinPartition (SSE: data size, vertex size, vertex
        descriptor, then the vertex array; the descriptor's nibble 7 is the skin data's offset in dwords)."""
        part = struct.unpack_from("<i", self.b, self.offsets[skin] + 4)[0]
        if part < 0 or part >= len(self.types) or self.types[part] != "NiSkinPartition":
            return 0, True, 0
        p = self.offsets[part]
        _n, dsize, vsize, desc = struct.unpack_from("<IIIQ", self.b, p)
        p += 20
        attrs, sk = (desc >> 44) & 0xFFF, ((desc >> 28) & 0xF) * 4
        if not vsize:
            return 0, True, 0
        nv, ok, bad = dsize // vsize, True, 0
        for v in range(nv):
            at = p + v * vsize
            if attrs & 1:
                ok = ok and self._floats_ok(at, 3)
            if attrs & 0x40:
                w = struct.unpack_from("<4e", self.b, at + sk)
                ix = self.b[at + sk + 8:at + sk + 12]
                if not sum(x for x in w if math.isfinite(x)) > 0.5 or any(x > 0 and j >= nbones for x, j in zip(w, ix)):
                    bad += 1
        return nv, ok, bad

    def _shader(self, ref: int) -> tuple[int | None, list[str]]:
        """(shader type, texture paths) of a BSLightingShaderProperty: the type is its first field; after the
        NiObjectNET header come two flag words, UV offset and scale, then the BSShaderTextureSet."""
        if ref < 0 or ref >= len(self.types) or self.types[ref] != "BSLightingShaderProperty":
            return None, []
        o = self.offsets[ref]
        stype = struct.unpack_from("<I", self.b, o)[0]
        ne = struct.unpack_from("<I", self.b, o + 8)[0]
        o += 4 + 8 + 4 * ne + 4 + 8 + 16
        ts = struct.unpack_from("<i", self.b, o)[0]
        if ts < 0 or ts >= len(self.types):
            return stype, []
        o = self.offsets[ts]
        n = struct.unpack_from("<I", self.b, o)[0]
        o += 4
        texs = []
        for _ in range(n):
            ln = struct.unpack_from("<I", self.b, o)[0]
            texs.append(self.b[o + 4:o + 4 + ln].decode("latin-1"))
            o += 4 + ln
        return stype, texs

    def _old_shape(self, i: int) -> dict:
        o = self._av_end(self.offsets[i])
        data, skin = struct.unpack_from("<ii", self.b, o)
        nv, ok = 0, True
        if 0 <= data < len(self.types) and self.types[data].startswith("NiTri"):
            d = self.offsets[data] + 4  # group id
            nv = struct.unpack_from("<H", self.b, d)[0]
            d += 2 + 2  # count, keep and compress flags
            if self.b[d]:
                ok = self._floats_ok(d + 1, 3 * nv)
                d += 1 + 12 * nv
                flags = struct.unpack_from("<H", self.b, d)[0]
                d += 2
                if self.b[d]:
                    ok = ok and self._floats_ok(d + 1, 3 * nv)
                    d += 1 + 12 * nv
                    if flags & 0x1000:
                        ok = ok and self._floats_ok(d, 6 * nv)
        return {"name": self.name(i), "verts": nv, "bones": self._bones(skin), "finite": ok, "stype": None,
                "texs": []}

    def shapes(self) -> list[dict]:
        out = []
        for i, t in enumerate(self.types):
            if t in ("BSTriShape", "BSDynamicTriShape", "BSSubIndexTriShape"):
                out.append(self._tri_shape(i))
            elif t in ("NiTriShape", "NiTriStrips"):
                out.append(self._old_shape(i))
        return out

    def physics(self) -> list[str]:
        """Physics and behaviour hooks the mesh carries: extra data blocks, bhk blocks, hdt/smp/xml strings."""
        out = [f"block {t}" for t in sorted({t for t in self.types if t.startswith("bhk") or t in _PHYS_BLOCKS})]
        return out + [f"string {s}" for s in self.strings if _PHYS.search(s)]


def audit_worn(skeleton: bytes, meshes: dict[str, bytes], beast: bool = True,
               textures_root: Path | None = None,
               envmap_ok: frozenset[str] = WORN_ENVMAP_OK,
               proven_bad: dict[str, str] | None = None) -> tuple[list[str], list[str]]:
    """(faults, notes) for worn meshes {label: bytes}: (a) skin bones the skeleton lacks, (b) _0/_1 pairs that
    differ, (c) non-finite floats, (d) human body shapes or textures in a beast race's mesh, (e) textures missing
    under textures_root, (f) a skin or face tint shape in a beast mesh whose diffuse is not the beast's own skin,
    (g) an env-mapped or eye env-mapped shape in a mesh not in envmap_ok, (h) a skin partition out of range or
    inconsistent with its shape (WornNif._partition_faults), (i) a vertex the _0 and _1 meshes place more than
    MORPH_SPIKE apart, (j) a mesh in proven_bad (default WORN_PROVEN_BAD). Notes list each mesh's physics hooks."""
    proven_bad = WORN_PROVEN_BAD if proven_bad is None else proven_bad
    skel = {s.lower() for s in WornNif(skeleton).strings}
    faults, notes, read = [], [], {}
    for label, data in sorted(meshes.items()):
        try:
            n = WornNif(data)
            sh = n.shapes()
        except (ValueError, struct.error, IndexError) as e:
            faults.append(f"{label}: unreadable ({e})")
            continue
        read[label] = sh
        for s in sh:
            for bone in sorted({x for x in s["bones"] if x.lower() not in skel}):
                faults.append(f"{label}: shape {s['name']!r} skins bone {bone!r} the skeleton lacks")
            if not s["finite"]:
                faults.append(f"{label}: shape {s['name']!r} has a vertex, normal or tangent that is not finite")
            for f in s.get("skin_faults", []):
                faults.append(f"{label}: shape {s['name']!r}: {f}")
            if s.get("unweighted"):
                faults.append(f"{label}: shape {s['name']!r} has {s['unweighted']} vertices weighted to no bone of its "
                              "skin (they fly to the actor's root)")
        key = label.lower().replace("\\", "/")
        bad = next((why for path, why in proven_bad.items() if key.endswith(path)), None)
        if bad:
            faults.append(f"{label}: proven unsound in game: {bad}")
        ok_envs = [e.lower().replace("\\", "/") for e in envmap_ok]
        for s in sh:
            if beast and s["stype"] in (SKIN_TINT, FACE_TINT):
                diffuse = (s["texs"][0] if s["texs"] else "").lower().replace("/", "\\")
                # only a hand shape is a fault: human body skin under robes and boots is proven harmless
                is_hand = any(w in (s["name"] + " " + diffuse).lower() for w in ("hand", "claw"))
                if is_hand and not diffuse.startswith(BEAST_SKIN):
                    faults.append(f"{label}: shape {s['name']!r} is skin-tinted with {diffuse or 'no texture'!r}, "
                                  "not the wearer's own skin")
            if s["stype"] in (ENV_MAP, EYE_ENV_MAP) and not any(key.endswith(e) for e in ok_envs):
                faults.append(f"{label}: shape {s['name']!r} is env-mapped (shader type {s['stype']}), a layout "
                              "no proven outfit of ours uses")
        texs = nif_textures(data)
        if beast:
            # a shape drawn in the beast's own skin, and every texture slot of it (a skin-tint map of the human hand
            # sits in its subsurface slot), is no human piece
            own_sk = [s for s in sh if (s["texs"][0] if s["texs"] else "").lower().replace("/", "\\").startswith(BEAST_SKIN)]
            own_names = {s["name"] for s in own_sk}
            own_texs = {t.lower().replace("/", "\\") for s in own_sk for t in s["texs"]}
            for what in [s["name"] for s in sh if s["name"] not in own_names] + \
                    [t for t in texs if t.lower().replace("/", "\\") not in own_texs]:
                hit = next((t for t in HUMAN_BODY if t in what.lower()), None)
                if hit:  # a human hand is a fault; a human body skin under robes and boots only a note
                    (notes if hit in ("femalebody", "malebody") else faults).append(
                        f"{label}: human body piece {what!r} ({hit}) in a mesh a beast race wears")
        if textures_root is not None:
            for t in texs:
                rel = t.replace("\\", "/")
                rel = rel[len("textures/"):] if rel.startswith("textures/") else rel
                if not (textures_root / rel).exists() and not (textures_root / "textures" / rel).exists():
                    faults.append(f"{label}: texture {t} not under {textures_root}")
        notes += [f"{label}: {p}" for p in n.physics()]
    for label in sorted(read):
        m = re.match(r"(.*)_0(\.nif)$", label, re.I)
        other = m and m.group(1) + "_1" + m.group(2)
        key = next((k for k in read if other and k.lower() == other.lower()), None)
        if key:
            a, b = read[label], read[key]
            if [(s["verts"], s["bones"]) for s in a] != [(s["verts"], s["bones"]) for s in b]:
                faults.append(f"{label} / {key}: the _0 and _1 meshes differ in skin bones or vertex counts")
            else:
                for sa, sb in zip(a, b):
                    far = sum(1 for x, y in zip(sa.get("pos", []), sb.get("pos", [])) if math.dist(x, y) > MORPH_SPIKE)
                    if far:
                        faults.append(f"{label} / {key}: shape {sa['name']!r} has {far} vertices the _0 and _1 meshes "
                                      f"place over {MORPH_SPIKE:g} units apart (they tear as weight blends)")
    return faults, notes


def scan_distr(root: Path, terms: list[str] | None = None) -> list[str]:
    """Every live line of the SPID (*_DISTR.ini) and KID (*_KID.ini) files under root that names a guard: 'Guard',
    'IsGuardFaction', an 'ANP_' editor id, or any of terms. Lines are `file:line: text`."""
    pat = re.compile("|".join(re.escape(t) for t in ["Guard", "IsGuardFaction", "ANP_", *(terms or [])]), re.I)
    out = []
    for f in sorted(p for p in root.rglob("*") if p.is_file() and re.search(r"_(DISTR|KID)\.ini$", p.name, re.I)):
        for n, ln in enumerate(f.read_text(errors="replace").splitlines(), 1):
            t = ln.strip()
            if t and not t.startswith(";") and pat.search(t):
                out.append(f"{f.relative_to(root)}:{n}: {t}")
    return out


def worn_main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="assets_audit worn")
    ap.add_argument("skeleton", type=Path)
    ap.add_argument("meshes", nargs="+", type=Path)
    ap.add_argument("--human", action="store_true", help="the mesh is worn by a human race (skip check d)")
    ap.add_argument("--textures", type=Path, help="textures root: every texture path must exist under it")
    a = ap.parse_args(argv)
    faults, notes = audit_worn(a.skeleton.read_bytes(), {str(p): p.read_bytes() for p in a.meshes},
                               not a.human, a.textures)
    print(f"worn audit: {len(a.meshes)} meshes, {len(faults)} faults, {len(notes)} physics notes")
    for line in faults:
        print("  FAULT " + line)
    for line in notes:
        print("  note  " + line)
    return 1 if faults else 0


def distr_main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="assets_audit distr")
    ap.add_argument("data_root", type=Path)
    ap.add_argument("--match", action="append", default=[])
    a = ap.parse_args(argv)
    hits = scan_distr(a.data_root, a.match)
    print(f"distr audit: {len(hits)} lines")
    for h in hits:
        print("  " + h)
    return 0


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["worn"]:
        return worn_main(argv[1:])
    if argv[:1] == ["distr"]:
        return distr_main(argv[1:])
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--plugin", action="append", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    from tools.argonia_world.esm import Plugin
    from tools.places.assets.resolve import Resolver, STACK
    from tools.places.assets.resolve import DATA
    # streamed: Audit.run walks each file once and keeps only the base records it names (a whole read held 2.9 GB)
    plugins = [Plugin.stream(p) for p in (a.plugin or PLUGINS) if p.exists()]
    names = {m for p in plugins for m in p.masters} - {p.name for p in plugins}
    masters = [Plugin.stream(DATA / n, MODEL_SIGS) for n in sorted(names) if (DATA / n).exists()]
    aliases = json.loads(ALIASES.read_text())["aliases"] if ALIASES.exists() else {}
    allowed = json.loads(ALLOWED.read_text())["allowed"] if ALLOWED.exists() else {}
    R = Resolver()
    rep = Audit(R, active_plugins(STACK / "MO2/profiles/NewWorld"), masters,
                (DATA / "Skyrim.esm").read_bytes() if (DATA / "Skyrim.esm").exists() else b"",   # kept lowered only
                aliases, allowed).run(plugins)
    game = [Plugin.stream(DATA / n, record_kinds(DATA / n)) for n in GAME if (DATA / n).exists()]
    rep["engine_overrides"] = engine_overrides(R, game, water_models(), own_files(), {k.lower() for k in allowed})
    print(f"assets audit: {rep['records']} records, {rep['assets']} asset paths; missing "
          f"{rep['missing_meshes']} meshes, {rep['missing_textures']} textures; "
          f"{len(rep['engine_overrides'])} of the game's own models under a mod's copy that is at fault")
    for e in rep["engine_overrides"]:
        why = [f"names {', '.join(e['missing'])}"] * bool(e["missing"]) + ["covers the game's water: lay the game's own by the vanilla_files of a later row"] * e["water"]
        print(f"  {e['path']} ({e['mod']}, {e['record']}) {'; '.join(why)}")
    for m in [m for m in rep["missing"] if not m["vanilla_too"] and not m["allowed"]][:60]:
        print(f"  {m['uses']:>8}  {m['path']}  <- {', '.join(m['records'][:4])}{' ...' if len(m['records']) > 4 else ''}")
    if rep["allowed"]:
        print(f"  (+{rep['allowed']} on the allow-list with their reasons: {ALLOWED.relative_to(REPO)})")
    if rep["vanilla_too"]:
        print(f"  (+{rep['vanilla_too']} paths Skyrim.esm also names and the game lacks: vanilla's own, not gating)")
    if a.json:
        a.json.write_text(json.dumps(rep, indent=1))
    return 1 if rep["missing_meshes"] or rep["missing_textures"] or rep["engine_overrides"] else 0


if __name__ == "__main__":
    sys.exit(main())
