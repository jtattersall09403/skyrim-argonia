"""The worn-mesh check of a place: no person of it wears or carries a mesh the worn audit fails.

    from tools.places import wornmesh
    wornmesh.faults("helstrom")                      # [str]: one line per person and failing piece
    wornmesh.piece_verdict(gear, key, race, female)  # (faults, meshes) of one item for one wearer

The audit is `tools.newworld.assets_audit.audit_worn` (skin bones the skeleton lacks, non-finite vertex data and
vertices weighted to no bone, read from the skin partition where a skinned SSE shape keeps them, _0 and _1 meshes
that differ, a physics config the stack lacks, human
hands on a beast, skin-tinted hands of another skin, env-mapped shapes outside WORN_ENVMAP_OK, missing textures). A
piece's meshes are read from the plugins: an armour's ArmorAddons that serve the wearer's race (male or female world
model), a weapon's model. A person's pieces are what the stock table gives them (worn or carried) and the outfit
of the base they copy (`base_from`), less the slots the worn rows leave free. Verdicts are kept in
`~/.argonia/cache/wornmesh/<sha>.json` by the sha of the plugin set's files, the audit's and this file's bytes, so a
second run reads the NIFs of no piece again. A bow's own bones measured against the character skeleton are not a
fault (a bow hangs from the weapon nodes); a machine without the player's files finds nothing to judge."""
from __future__ import annotations

import hashlib
import json
import os
import struct
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE = Path(os.environ.get("ARGONIA_WORN_CACHE") or Path.home() / ".argonia" / "cache" / "wornmesh")
SKELETON = {True: "meshes\\actors\\character\\character assets\\skeletonbeast.nif",
            False: "meshes\\actors\\character\\character assets\\skeleton.nif"}
BEAST_RACES = ("ArgonianRace", "KhajiitRace")
GEAR_SIGS = {"ARMO", "ARMA", "WEAP", "RACE", "NPC_", "OTFT", "LVLI"}
JEWELLERY = ("armor\\amuletsandrings\\",)


class Gear:
    """ARMO, ARMA, WEAP and RACE records of a load order, a later plugin's winning."""

    def __init__(self, plugins: list[str]):
        from tools.argonia_world import esm
        from tools.places.extract import find_plugin, search_dirs
        from tools.places.stock.records import Records, place_key
        self.rec = Records()
        self.raw = self.rec.raw
        self.files: list[Path] = []
        dirs = search_dirs()
        for name in plugins:
            path = find_plugin(str(name), dirs)
            self.files.append(path)
            for r in esm.Plugin.read(path, GEAR_SIGS | {"KYWD", "ENCH", "FACT", "GLOB", "MISC", "BOOK", "ALCH", "INGR",
                                                          "AMMO", "SLGM", "KEYM", "SCRL", "LIGH", "CONT"}).records():
                self.raw[place_key(r.key)] = r
        from tools.places.stock.records import place_key as pk
        self._pk = pk
        self.race_key = {r.edid: k for k, r in self.raw.items() if r.sig == "RACE"}

    def keywords(self) -> "Gear":
        """The keywords' ids read too, as Records.load reads them: without them a cloth piece reads as armour, and
        `outfit_items` does not see that it is kept."""
        self.rec.kw = {k: r.edid or k for k, r in self.raw.items() if r.sig == "KYWD"}
        return self

    def sha(self) -> str:
        h = hashlib.sha256()
        for f in self.files:
            st = f.stat()
            h.update(f"{f.name}:{st.st_size}:{int(st.st_mtime)}".encode())
        return h.hexdigest()[:16]

    def sig(self, key: str) -> str | None:
        r = self.raw.get(key)
        return r.sig if r else None

    def slots(self, key: str) -> int:
        it = self.rec.item(key)
        return (it or {}).get("slots") or 0

    def _refs(self, r, sig: str) -> list[str]:
        return [self._pk(r.plugin.form_key(struct.unpack_from("<I", d)[0])) for d in r.all(sig) if len(d) >= 4]

    def meshes(self, key: str, race: str, female: bool) -> list[str]:
        """The data paths of an item's meshes for a wearer of this race and sex."""
        r = self.raw.get(key)
        if r is None:
            return []
        if r.sig == "WEAP":
            m = r.zstr("MODL")
            return [m] if m else []
        if r.sig != "ARMO":
            return []
        from tools.places import bodypair      # the addons that dress this race, as the weight-pair check reads them
        return bodypair.addon_meshes(self, key, race, female)


def _norm(path: str) -> str:
    p = path.replace("/", "\\").lstrip("\\").lower()
    return p if p.startswith("meshes\\") else "meshes\\" + p


def _data_path(path: str) -> str:
    """A path a mesh names, as a data path (an SMP config is named from the data folder or from meshes\\)."""
    p = path.replace("/", "\\").lstrip("\\").lower()
    i = p.find("meshes\\")
    return p[i:] if i >= 0 else "meshes\\" + p


def piece_verdict(gear: Gear, resolver, key: str, race: str, female: bool) -> tuple[list[str], list[str]]:
    """(faults, mesh paths) of one item worn or carried by one kind of person. No faults for what is not armour or a
    weapon, and for a mesh the machine does not hold (a gap other checks name)."""
    from tools.newworld import assets_audit as A
    paths = [_norm(p) for p in gear.meshes(key, race, female)]
    if not paths:
        return [], []
    beast = race in BEAST_RACES
    skel = resolver.read(SKELETON[beast])
    if skel is None:
        return [], paths
    # the _0 and _1 meshes of a weighted piece are blended by the wearer's weight: both are audited, whichever the
    # addon names
    data = {}
    for p in paths:
        pair = p[:-6] + ("_1.nif" if p.endswith("_0.nif") else "_0.nif") if p[-6:] in ("_0.nif", "_1.nif") else None
        for q in (p, pair):
            b = q and resolver.read(q)
            if b:
                data[q] = b
    faults, _ = A.audit_worn(skel, data, beast=beast)
    for label, b in data.items():  # every texture a mesh names is a file the player's stack holds
        for t in A.nif_textures(b):
            # (a body or hand skin path under actors\character is the engine's placeholder, replaced by the wearer's skin)
            if t.startswith("textures\\") and not t.startswith("textures\\actors\\character\\") and resolver.read(t) is None:
                faults.append(f"{label}: texture {t} is in no archive or mod of the stack")
        # a cloth or cape meant for physics (an HDT-SMP config named in the mesh) hangs stiff or stretched without it
        try:
            strings = A.WornNif(b).strings
        except (ValueError, struct.error, IndexError):
            strings = []        # an unreadable mesh is the audit's fault already
        for s in strings:
            if s.lower().endswith(".xml") and resolver.read(_data_path(s)) is None:
                faults.append(f"{label}: physics config {s} is in no archive or mod of the stack")
    if gear.sig(key) == "WEAP":
        # a weapon hangs from the weapon nodes: its bones against the body skeleton are no fault; and every metal
        # weapon of Skyrim is env-mapped (the vanilla iron sword fails the same way), so env-mapping is judged in
        # armour and clothes only
        faults = [f for f in faults if "skins bone" not in f and "is env-mapped" not in f]
    # env-mapping alone proves nothing: Skyrim's own steel armour is env-mapped and fails no one; it is a note of the
    # audit, never a reason to withdraw a piece (a fault is a proven one: a human-hand skin tint, broken geometry, a
    # missing texture, a bone the skeleton lacks)
    faults = [f for f in faults if "is env-mapped" not in f]
    return faults, paths


def people_gear(pid: str) -> dict[str, dict]:
    """{person id: {race, female, base, items: [(key, why)]}} from the stock table and the people file."""
    stock = json.loads((REPO / "newworld/sources/stock/places" / f"{pid}.json").read_text())
    rows = {r["id"]: r for r in json.loads((REPO / "newworld/sources/people" / f"{pid}.json").read_text())["people"]}
    base_from = {}
    f = REPO / "newworld/places" / pid / "people.jsonl"
    if f.exists():
        for ln in f.read_text().splitlines():
            if ln.strip():
                r = json.loads(ln)
                base_from[r["id"]] = r.get("base_from")
    out = {}
    for p in stock["possessions"]:
        row = rows.get(p["person"], {})
        out[p["person"]] = {"race": row.get("race") or "ArgonianRace", "female": row.get("sex") == "female",
                            "name": row.get("name"), "base": base_from.get(p["person"]),
                            "items": [(i["item"], i.get("worn", False)) for i in p["items"]]}
    return out


def _plugins(keys) -> list[str]:
    from tools.places.stock.plan import plugins_of
    return plugins_of(keys)


def load_gear(pids: list[str]) -> tuple[Gear, dict[str, dict[str, dict]]]:
    gears = {pid: people_gear(pid) for pid in pids}
    keys = {k for g in gears.values() for p in g.values() for k, _ in p["items"]}
    keys |= {p["base"] for g in gears.values() for p in g.values() if p["base"]}
    return Gear(_plugins(keys)), gears


def outfit_items(gear: Gear, base: str | None, worn: list[str]) -> list[str]:
    """The pieces a person keeps of the base they copy, as the stock plan makes them: its outfit's set dressing in the
    slots the worn armour leaves free, less the pieces scale.json `worn_withdrawn` names, and its carried set dressing."""
    if not base:
        return []
    npc = gear.rec.npc(base)
    if not npc:
        return []
    from tools.places.stock import plan, split
    rules = split.rules()

    def significant(k: str) -> bool:
        it = gear.rec.item(k)
        return bool(it) and split.item_class(it, rules)[1]

    base_worn = [x for k in gear.rec.outfit(npc["outfit"] or "") for x, _ in gear.rec.fixed(k)]
    out = plan.base_dressing(gear.rec, base_worn, [k for k in worn if gear.sig(k) == "ARMO"], significant)
    for o, _n in npc["items"]:
        out += [k for k, _c in gear.rec.fixed(o) if gear.sig(k) in ("ARMO", "WEAP") and not significant(k)]
    return out


def audit_place(pid: str, gear: Gear | None = None, gears: dict | None = None, resolver=None) -> list[tuple[str, str, str, list[str]]]:
    """[(person id, name, piece, faults)] for each failing piece one person of the place wears or carries."""
    if gear is None:
        gear, gears = load_gear([pid])
    if resolver is None:
        from tools.places.assets.resolve import Resolver
        resolver = Resolver(derived=None)
    memo, out = {}, []
    for person, p in sorted(gears[pid].items()):
        worn = [k for k, w in p["items"] if w]
        for k in dict.fromkeys([k for k, _ in p["items"]] + outfit_items(gear, p["base"], worn)):
            if gear.sig(k) not in ("ARMO", "WEAP"):
                continue
            mk = (k, p["race"], p["female"])
            if mk not in memo:
                memo[mk] = piece_verdict(gear, resolver, k, p["race"], p["female"])[0]
            if memo[mk]:
                out.append((person, p["name"] or person, f"{gear.rec.edid(k)} {k}", memo[mk]))
    return out


def _cache_key(pid: str, g: dict | None = None) -> str | None:
    """What every person's verdict shares: what the stock plan reads of the scale, the audit's declared output version
    (places-worn, tools/output_versions.json) and the player's plugins and install record (by name, size and time).
    None without those files."""
    from tools import output_versions
    from tools.places.stock import plan, split
    if not all((REPO / "newworld/sources" / d / f"{pid}.json").exists() for d in ("stock/places", "people")):
        return None
    h = hashlib.sha256((output_versions.version("places-worn") + json.dumps(plan.scale_read(split.scale()), sort_keys=True)).encode())
    try:
        g = people_gear(pid) if g is None else g
        from tools.places.extract import find_plugin, search_dirs
        keys = {k for p in g.values() for k, _ in p["items"]} | {p["base"] for p in g.values() if p["base"]}
        dirs = search_dirs()
        for name in _plugins(keys):
            st = find_plugin(name, dirs).stat()
            h.update(f"{name}:{st.st_size}:{int(st.st_mtime)}".encode())
        from tools.places.assets.resolve import STACK
        st = (STACK / "installed-NewWorld.json").stat()
        h.update(f"install:{st.st_size}:{int(st.st_mtime)}".encode())
    except (FileNotFoundError, OSError):
        return None
    return h.hexdigest()[:32]


def _person_key(shared: str, row: dict) -> str:
    return hashlib.sha256(f"{shared}|{json.dumps(row, sort_keys=True)}".encode()).hexdigest()[:24]


def faults(pid: str) -> list[str]:
    """One line per failing piece a person of a stocked place wears or carries; [] for a place with no stock and on a
    machine without the player's files. Each person's verdict is kept in CACHE by what they wear and carry, their
    race, sex and base, and `_cache_key`, so a change to one person audits that person alone."""
    try:
        g = people_gear(pid)
    except FileNotFoundError:
        return []
    shared = _cache_key(pid, g)
    if shared is None:
        return []
    f = CACHE / pid / "persons.json"
    try:
        kept = json.loads(f.read_text())
    except (OSError, ValueError):
        kept = {}
    keys = {person: _person_key(shared, row) for person, row in g.items()}
    miss = {person for person, k in keys.items() if k not in kept}
    if miss:
        gear = Gear(_plugins({k for p in g.values() for k, _ in p["items"]} | {p["base"] for p in g.values() if p["base"]}))
        found: dict[str, list[str]] = {person: [] for person in miss}
        for person, who, piece, fs in audit_place(pid, gear, {pid: {p: g[p] for p in miss}}):
            found[person].append(f"worn mesh: {who} wears or carries {piece}: {fs[0].split(': ', 1)[1]}")
        kept = {keys[p]: kept[keys[p]] for p in keys if keys[p] in kept} | {keys[p]: v for p, v in found.items()}
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(kept))
        os.replace(tmp, f)
    return [line for person in sorted(g) for line in kept[keys[person]]]
