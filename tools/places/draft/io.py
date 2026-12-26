"""Reading bundles and place files for the draft (the contract's shapes, docs/design/place-studio.md)."""
from __future__ import annotations

import functools
import hashlib
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from tools.places.seat import BUNDLES, PLACES, ROOT, Ground, read_jsonl, write_jsonl

__all__ = ["Bundle", "Space", "load", "read_jsonl", "write_jsonl", "mint", "ROOT", "BUNDLES", "PLACES", "Ground"]


@dataclass
class Space:
    space_id: str
    meta: dict
    refs: list[dict]
    navmesh: list[dict]
    path: Path

    @property
    def interior(self) -> bool:
        return self.meta.get("type") == "interior" or self.space_id != "exterior"


@dataclass
class Bundle:
    path: Path
    meta: dict
    bases: dict[str, dict]
    npcs: dict[str, dict]
    spaces: dict[str, Space] = field(default_factory=dict)
    _ground: Ground | None = None

    @property
    def exterior(self) -> Space | None:
        return self.spaces.get("exterior")

    @property
    def ground(self) -> Ground:
        if self._ground is None:
            self._ground = Ground.load(self.path)
        return self._ground

    def stamp(self) -> str:
        """A short key of the bundle's own stamp (its inputs), or of its files when it has none."""
        st = self.meta.get("stamp")
        blob = json.dumps(st, sort_keys=True) if st else json.dumps(sorted(p.name for p in self.path.rglob("*")))
        return hashlib.sha256(blob.encode()).hexdigest()[:16]


READ_ONLY = False   # set by a reader that changes no bundle it loads (the draft check): one parse a bundle a run
_LOADED: dict = {}


def _kit(bundle_id: str, root: Path) -> None:
    """A kit-built place's source bundle is made on demand from the kit's table and the place's ground, and any place's ground
    from our world file (tools/places/kit_intake.py)."""
    if bundle_id.startswith("ground."):
        from tools.places.kit_intake import ensure_ground
        ensure_ground(bundle_id, Path(root))
    if bundle_id.startswith("src.kit."):
        from tools.places.kit_intake import ensure_bundle
        ensure_bundle(bundle_id, Path(root))


def load(bundle_id: str, root: Path = BUNDLES) -> Bundle:
    bdir = root / bundle_id
    _kit(bundle_id, root)
    if not (bdir / "bundle.json").exists():
        raise FileNotFoundError(f"bundle {bundle_id} not found under {root}")
    if READ_ONLY:   # the same bundle asked again in a read-only run: its first load (a Helstrom check asked 1,397 times)
        key = (str(bdir), (bdir / "bundle.json").stat().st_mtime_ns)
        if key not in _LOADED:
            _LOADED[key] = _load(bdir)
        return _LOADED[key]
    return _load(bdir)


def peek(bundle_id: str, root: Path = BUNDLES) -> Bundle:
    """A bundle read for a look and let go: the run's kept copy when it has one, else a fresh read that is not kept."""
    bdir = root / bundle_id
    _kit(bundle_id, root)
    if not (bdir / "bundle.json").exists():
        raise FileNotFoundError(f"bundle {bundle_id} not found under {root}")
    if READ_ONLY:
        got = _LOADED.get((str(bdir), (bdir / "bundle.json").stat().st_mtime_ns))
        if got is not None:
            return got
    return _load(bdir)


def _load(bdir: Path) -> Bundle:
    parsed = _parsed(bdir)
    meta, bases, npcs, spaces = parsed
    b = Bundle(bdir, meta, bases, npcs)
    for sid, (smeta, refs, navs) in spaces.items():
        b.spaces[sid] = Space(sid, smeta, refs, navs, bdir / "spaces" / sid)
    return b


def _parse(bdir: Path) -> tuple:
    meta = json.loads((bdir / "bundle.json").read_text())
    bases = {b["key"]: b for b in read_jsonl(bdir / "bases.jsonl")}
    npcs = {b["key"]: b for b in read_jsonl(bdir / "npcs.jsonl")}
    spaces = {}
    sroot = bdir / "spaces"
    for sdir in sorted(p for p in sroot.iterdir() if p.is_dir()) if sroot.exists() else []:
        sj = sdir / "space.json"
        smeta = json.loads(sj.read_text()) if sj.exists() else {"space_id": sdir.name}
        spaces[sdir.name] = (smeta, read_jsonl(sdir / "refs.jsonl"), read_jsonl(sdir / "navmesh.jsonl"))
    return meta, bases, npcs, spaces


def _parsed(bdir: Path) -> tuple:
    """A bundle's files parsed, kept beside a stamp of every file read (path, size, time): a Helstrom draft check spent
    95 s parsing the same bundles each run (2026-12-08). Read fresh, the same objects, when any file moved."""
    import pickle
    files = [bdir / "bundle.json", bdir / "bases.jsonl", bdir / "npcs.jsonl"]
    sroot = bdir / "spaces"
    for sdir in sorted(p for p in sroot.iterdir() if p.is_dir()) if sroot.exists() else []:
        files += [sdir / "space.json", sdir / "refs.jsonl", sdir / "navmesh.jsonl"]
    stamp = []
    for f in files:
        try:
            st = f.stat()
            stamp.append((str(f), st.st_size, st.st_mtime_ns))
        except OSError:
            stamp.append((str(f), None, None))
    keep = Path(os.environ.get("ARGONIA_BUNDLE_PARSED") or Path.home() / ".argonia" / "state" / "bundle-parsed")
    kf = keep / f"{hashlib.sha256(str(bdir.resolve()).encode()).hexdigest()[:20]}.pkl"
    try:
        with open(kf, "rb") as h:
            was, got = pickle.load(h)
        if was == stamp:
            from tools.places.draft import rowcache
            for f in files:      # a kept row stands on the bundle's files, never on this cache of them
                rowcache.note(f)
            return got
    except (OSError, ValueError, EOFError, pickle.UnpicklingError, AttributeError):
        pass
    got = _parse(bdir)
    try:
        keep.mkdir(parents=True, exist_ok=True)
        tmp = kf.with_suffix(f".{os.getpid()}.tmp")
        with open(tmp, "wb") as h:
            pickle.dump((stamp, got), h, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(tmp, kf)
    except OSError:
        pass
    return got


def copied_space(copy_of: str, src: Bundle, root: Path = BUNDLES) -> "Space | None":
    """The source space a copied room of ours is read from: `<source_id>/<cell>` in the place's own source bundle, or
    in another source's bundle for a room added from elsewhere (`draft.add` `room`)."""
    if not copy_of or "/" not in copy_of:
        return None
    source_id, cell = copy_of.split("/", 1)
    own = src.meta.get("source_id") or src.meta.get("bundle_id", "").removeprefix("src.")
    if source_id == own:
        return src.spaces.get(cell)
    try:
        return _other(source_id, str(root)).spaces.get(cell)
    except FileNotFoundError:
        return None


@functools.lru_cache(maxsize=4)
def _other(source_id: str, root: str) -> Bundle:
    return load(f"src.{source_id}", Path(root))


_B32 = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def mint(place_id: str, *parts: str) -> str:
    """A stable id `<place_id>.<26 chars>` from what the thing is (reruns of the draft keep every id)."""
    h = int.from_bytes(hashlib.sha256("|".join((place_id,) + parts).encode()).digest()[:17], "big")
    s = "".join(_B32[(h >> (5 * i)) & 31] for i in range(26))
    return f"{place_id}.{s}"


# what a carried source ref keeps of its own record besides base and pose; never its map marker: a place's marker on
# the world map is the world ESM's ANW_MapMarker_<place>, named from the place record, and a source marker's name is
# the source's (the place build writes no marker data on a carried ref)
CARRIED_KEYS = ("owner", "lock", "door", "linked", "enable_parent", "primitive", "edid", "radius", "count")
CATALOGUE = ROOT / "out" / "places" / "catalogue" / "bases.jsonl"
NORDIC_REVIEW = ROOT / "newworld" / "places" / "nordic_review.jsonl"


def nordic_review(path: Path = NORDIC_REVIEW) -> dict[str, dict]:
    """The looked-at verdict on bases we may add from elsewhere whose model folder is Skyrim's Nordic kits (decision
    0006): {base key: {base, edid, model, verdict: nordic|neutral, why}}. A verdict outranks the folder rule. A piece
    the source place itself uses is never judged: it is accepted as it comes."""
    return {r["base"]: r for r in read_jsonl(path)} if path.exists() else {}


BARRED = ROOT / "newworld" / "places" / "barred_pieces.jsonl"


def barred(path: Path = BARRED) -> dict[str, dict]:
    """The pieces no place may carry, looked at and refused for what they show: {base key: {base, edid, why, instead}}."""
    return {r["base"]: r for r in read_jsonl(path)} if path.exists() else {}


WAY_EDID = re.compile(r"walkway|boardwalk|dock", re.I)


def walkway_base(path: Path | None = None) -> dict | None:
    """The level walkway piece of the place's style for a place whose own pieces hold none a person walks on: from
    the catalogue, a static of the style's plugins (first plugin first) named and modelled as a walkway, dock or
    boardwalk, a deck by `paths.is_deck`, no taller than a jetty on its posts (160) and not Nordic; the shortest edid
    of the first plugin that has one."""
    from tools.places.draft.paths import is_deck
    path = path or CATALOGUE
    if not path.exists():
        return None
    review, best = nordic_review(), None
    with path.open() as f:
        for line in f:
            if '"STAT"' not in line:
                continue
            r = json.loads(line)
            if r.get("plugin") not in STYLE_ORDER or not WAY_EDID.search(r.get("edid") or "") \
                    or not WAY_EDID.search(r.get("model") or "") or not is_deck(r) or is_nordic(r["key"], r, review):
                continue
            (_, _, z0), (_, _, z1) = r["bounds"]
            if z1 - z0 > 160:
                continue
            k = (STYLE_ORDER.index(r["plugin"]), len(r["edid"]), r["edid"])
            if best is None or k < best[0]:
                best = (k, r)
    return best[1] if best else None


# A Nordic sign: a thing of the Nords' faith or power (a Doomstone, a word wall, a shrine of Talos). It is never
# a builder's piece to accept as it comes: the source's own fails as one we add would (decision 0006).
NORDIC_SIGN = re.compile(r"doomstone|powershrine|wordwall|talos|dragonclaw", re.I)


def is_nordic_sign(base: dict) -> bool:
    return bool(NORDIC_SIGN.search(f"{base.get('edid') or ''} {base.get('model') or ''}"))


def is_door(ref: dict | None, base: dict | None = None) -> bool:
    """A door leaf: a ref with a door record or of kind door, or a base of the game's DOOR type. A carried building's
    or room's door is kept as its maker set it, Nordic or not, and only re-pointed to our room (decision 0006): no
    swap, prune or Nordic pass touches it."""
    ref, base = ref or {}, base or {}
    return bool(ref.get("door")) or ref.get("kind") == "door" or base.get("kind") == "door" \
        or str(base.get("type") or "").upper() == "DOOR"


def is_nordic(key: str, base: dict, review: dict[str, dict]) -> bool:
    """For a base we add from elsewhere: Nordic by the review where it was looked at, else by the extractor's folder
    rule (the cautious default)."""
    v = reviewed(key, base, review)
    return v["verdict"] == "nordic" if v else bool(base.get("nordic"))


def reviewed(key: str, base: dict, review: dict[str, dict]) -> dict | None:
    """The verdict on a base: its own, else the one on another base of the very same model, where neither wears a texture
    swap (`alt_tex` of the base, `swap` of the review's row): two crops of one mesh are one look (2026-12-25)."""
    if v := review.get(key):
        return v
    model = (base.get("model") or "").lower()
    if not model or base.get("alt_tex"):
        return None
    same = [v for v in review.values() if (v.get("model") or "").lower() == model and not v.get("swap")]
    return same[0] if same and len({v["verdict"] for v in same}) == 1 else None


def zero_bounds(b: dict) -> bool:
    """A base whose record gives it no extent (an MSTT such as 00GV_Banner01 carries [[0, 0, 0], [0, 0, 0]])."""
    bd = b.get("bounds")
    return not bd or not any(any(float(v) for v in c) for c in bd)


def real_bounds(bases: dict[str, dict]) -> dict[str, dict]:
    """The same bases, each with no extent of its own given its mesh's real one (seat.model_bounds), so every reader
    of `bounds` (seating, footprints, the checks) sees the thing; a marker and an effect, which the game never shows
    as a body, keep none."""
    from tools.places.seat import model_bounds
    out = {}
    for k, b in bases.items():
        m = str(b.get("model") or "").lower().replace("\\", "/")
        if m and zero_bounds(b) and "marker" not in m and "marker" not in str(b.get("edid") or "").lower() \
                and not m.startswith("effects/"):
            mb = model_bounds(b)
            if mb and not zero_bounds({"bounds": mb}):
                b = {**b, "bounds": [[round(float(v), 1) for v in c] for c in mb]}
        out[k] = b
    return out


NOT_KEPT = "not in the kept table: judged on the build machine"
_SAID: set[Path] = set()      # the kept tables this run has said it reads


def catalogue_bases(keys: set[str], path: Path | None = None, kept: Path | None = None) -> dict[str, dict]:
    """Base rows of the asset catalogue (every source we hold) for keys a bundle lacks (replacements, additions).
    `kept`: the small table that stands in where this machine has no catalogue (a cloud session's clone), given only by
    a reader that needs no field the table lacks (it has no model and no bounds). A key found nowhere then has a row that
    says so (`unjudged`), as only the catalogue knows whether the base exists. A reader that gives no `kept` is never
    answered from the table: it finds no row, as it always has without the catalogue."""
    path = path or CATALOGUE
    if not keys:
        return {}
    out: dict[str, dict] = {}
    here = path.exists()
    if here:
        out = _catalogue_rows(path, _catalogue_index(path), keys)   # in the file's order, as a read of the whole file meets them
    elif kept is not None:
        if not kept.exists():
            raise SystemExit(f"The asset catalogue {path} is missing and so is the small table that stands in for it, {kept}: "
                             f"nothing can be judged. The build machine makes the table: python -m tools.cloud_inputs goods")
        if kept not in _SAID:
            _SAID.add(kept)
            print(f"no asset catalogue on this machine: reading the kept table {kept}", file=sys.stderr)
        out = _catalogue_rows(kept, _catalogue_index(kept), keys)
    missing = set(keys) - set(out)
    if missing:   # our own bases as the code has them now (a bed added since the catalogue was built), as the bundle knows them
        from tools.places.assets.catalogue import descriptor, kind
        from tools.places.own_bases import own_rows
        for b in own_rows():
            if b["key"] in missing:
                out[b["key"]] = dict(b, nordic=False, kind=kind(b), source="argonia", has_model=True,
                                     text=descriptor(b, "Argonia"))
    world = {k for k in set(keys) - set(out) if k.startswith("ArgoniaNewWorld.esm:")}
    if world:   # the world file's copies of foreign bases, as their sources (draft_bundle.world_copies)
        from tools.places.draft_bundle import WORLD_FORMIDS, world_copies
        srcs = {k: b for k, b in catalogue_bases(_copy_sources(WORLD_FORMIDS), path, kept).items() if not b.get("unjudged")}
        out.update({k: v for k, v in world_copies(srcs, WORLD_FORMIDS).items() if k in world})
    if kept is not None and not here:
        out.update({k: {"key": k, "unjudged": NOT_KEPT} for k in sorted(set(keys) - set(out))})
    return real_bounds(out)


def _copy_sources(registry: Path) -> set[str]:
    """The source keys of the world file's copies of foreign bases."""
    try:
        ids = json.loads(registry.read_text(encoding="utf-8"))["ids"]
    except (OSError, ValueError, KeyError):
        return set()
    return {f"{p[2]}:{p[1]}" for block in ("base", "ground") for n in ids.get(block, {})
            if (p := n.split(":"))[0] == "copy" and len(p) == 3}


_CAT: dict = {}


def _catalogue_index(path: Path) -> dict[str, tuple[int, int]]:
    """The catalogue's lines by their base key: (where the key first stands, the byte offset of its last line), as a
    read of the whole file orders and keeps them; read once a run for each state of the file. Offsets, not the lines
    themselves: the lines held whole were 138 MB of every tool's memory (2026-12-18)."""
    st = path.stat()
    k = (str(path), st.st_size, st.st_mtime_ns)
    if k not in _CAT:
        _CAT.clear()
        ix: dict[str, tuple[int, int]] = {}
        with path.open("rb") as f:
            off = 0
            for n, raw in enumerate(f):
                if raw.startswith(b'{"key": "'):
                    key = raw[9:raw.index(b'"', 9)].decode()
                else:
                    key = json.loads(raw).get("key")
                if key is not None:
                    ix[key] = (ix[key][0] if key in ix else n, off)
                off += len(raw)
        _CAT[k] = ix
    return _CAT[k]


def _catalogue_rows(path: Path, ix: dict, keys) -> dict[str, dict]:
    """The rows of keys from the catalogue, read at their offsets, in the file's order."""
    got = sorted((ix[k][0], k) for k in keys if k in ix)
    out = {}
    with path.open("rb") as f:
        for _, k in got:
            f.seek(ix[k][1])
            out[k] = json.loads(f.readline())
    return out


def place_bases(src: "Bundle", grd: "Bundle", place: dict) -> dict[str, dict]:
    """Every base a draft may place: the source's, the ground's, and the catalogue's for the agent's choices and the
    stations, lights, hanging things, bridges and kit steps the draft added (place.json). `nordic` is false on every base the source place
    itself uses (accepted as it comes) and the review's or the folder rule's verdict on what we add from elsewhere."""
    decisions = place.get("draft") or {}
    bases = dict(src.bases)
    for k, b in grd.bases.items():
        bases.setdefault(k, b)
    want = set()
    for v in (decisions.get("replace") or {}).values():
        want.add(v["base"] if isinstance(v, dict) else v)
    want |= {a["base"] for a in decisions.get("add") or []}
    want |= {a["base"] for a in (place.get("stations") or {}).get("added") or []}
    want |= {a["base"] for a in (place.get("hang") or {}).get("added") or []}
    want |= set((place.get("steps") or {}).get("kit") or [])
    lit = place.get("lights") or {}
    want_lights = {a["base"] for a in lit.get("added") or []} | {t["base"] for t in lit.get("twins") or []}
    review = nordic_review()
    bases.update(catalogue_bases(want - set(bases)))
    if want_lights - set(bases):
        from tools.places.draft import lights
        bases.update({k: b for k, b in lights.light_bases().items() if k in want_lights and k not in bases})
    return {k: {**b, "nordic": is_nordic_sign(b) or (False if k in src.bases else is_nordic(k, b, review))}
            for k, b in real_bounds(bases).items()}


WALKED = re.compile(r"dock|step|stair|bridge|walkway|plank|pier|ramp|boardwalk", re.I)
WALK_TOP_TOL = 32.0  # units: a walked piece's replacement keeps its walking top within this


def keeps_function(old: dict, new: dict) -> bool:
    """A replacement keeps what its original does: a piece people walk on (docks, steps, bridges, walkways, by editor
    id or model) is replaced only by one whose walking top stands where the original's did (steps stay steps)."""
    if not WALKED.search(f"{old.get('edid') or ''} {old.get('model') or ''}"):
        return True
    a, b = old.get("bounds"), new.get("bounds")
    return bool(a and b and abs(a[1][2] - b[1][2]) <= WALK_TOP_TOL and abs(a[0][2] - b[0][2]) <= 4 * WALK_TOP_TOL)


def replacements(dec: dict, bases: dict, refused: list | None = None) -> dict[str, dict]:
    """{source base: {base, turn_deg?}}: the place's own `draft.replace`, the agent's call on a piece that cannot
    stand in our place as it is (never its look as a Nordic piece: the source's own pieces are accepted as they
    come). A replacement is never applied when it is Nordic itself or does not keep the original's function
    (`keeps_function`); each refused one is listed in `refused`."""
    out = {k: (dict(v) if isinstance(v, dict) else {"base": v}) for k, v in (dec.get("replace") or {}).items()}
    for k in list(out):
        why = None
        if (bases.get(out[k]["base"]) or {}).get("nordic"):
            why = "the replacement is a Nordic piece (decision 0006)"
        elif k in bases and out[k]["base"] in bases and not keeps_function(bases[k], bases[out[k]["base"]]):
            why = "the replacement does not keep its walking top"
        if why:
            del out[k]
            if refused is not None:
                refused.append(f"replace {k} -> refused: {why}")
    return out


SWAPS = ROOT / "newworld" / "sources" / "dressing" / "swaps.json"


def seed_swaps(src_bases, have: dict | None = None, path: Path | None = None) -> dict[str, str]:
    """The easy swaps (newworld/sources/dressing/swaps.json) a NEW place's draft.replace starts from: {source base:
    native base} for each swap whose old base the source holds, whose new base the catalogue holds and is not
    Nordic, and which keeps the original's function (`keeps_function`); never a door, which a carried building keeps
    as its maker set it. A row the place already has is kept."""
    path = path or SWAPS
    if not path.exists():
        return {}
    rows = [r for r in json.loads(path.read_text())["swaps"] if r["old"] in src_bases and r["old"] not in (have or {})]
    new = catalogue_bases({r["new"] for r in rows})
    review = nordic_review()
    out = {}
    for r in rows:
        b = new.get(r["new"])
        if r.get("kind") == "door" or is_door(None, src_bases[r["old"]]):
            continue   # a carried building keeps its maker's door (decision 0006): never seeded as a swap
        if b and not is_nordic(r["new"], b, review) and keeps_function(src_bases[r["old"]], b):
            out[r["old"]] = r["new"]
    return out


NETWORK = ROOT / "newworld" / "sources" / "travel" / "network.json"


def stop_boats(place_id: str, path: Path | None = None) -> list[str]:
    """The native boat bases of a place's boat stop (the travel network's operator `boat` row: the barge where the
    stop's `boat_class` is `barge`, else the river boats); empty for a place with no such stop or an operator that
    keeps its own build (the sea-coaster)."""
    n = json.loads((path or NETWORK).read_text())
    ops = {o["id"]: o for o in n["operators"]}
    for s in n["stops"]:
        boat = (ops.get(s["operator"]) or {}).get("boat")
        if s["place"] == place_id and s["mode"] == "boat" and boat:
            return [boat["barge"]] if s.get("boat_class") == "barge" and boat.get("barge") else list(boat["bases"])
    return []


STATION_EDID = {
    "forge": r"^CraftingBlacksmithForge", "anvil": r"Anvil", "grindstone": r"SharpeningWheel|Grindstone",
    "smelter": r"Smelter", "tanning-rack": r"TanningRack", "alchemy-lab": r"AlchemyWorkbench|AlchemyLab",
    "arcane-enchanter": r"EnchantingWorkbench|ArcaneEnchanter", "cooking-pot": r"CookingPot|Cookpot|CookingFireSpit|CookingSpit",
    "armour-workbench": r"ArmorWorkbench|ArmorTable", "oven": r"Oven", "staff-enchanter": r"StaffEnchant",
}
STATION_SKIP = r"Invisible|Inv$|test|Drink|NPC|Skyforge|Tabletop|Poison|DB|WR$|Dwe|DwaSp"
STYLE_ORDER = ["Black Marsh.esm", "Black Marsh North.esp", "King of the Murkmire.esp", "XanmeerResources.esp",
               "Here There Be Monsters - Curse of Cipactli.esp", "Here There Be Monsters.esp", "Dragonborn.esm",
               "Skyrim.esm"]
_stations: dict | None = None
_STYLE_DEFAULT = list(STYLE_ORDER)


def style_order(order: list | None = None) -> None:
    """The plugins whose pieces a place's added things are taken from, first to last: the place's own
    (`draft.style_order`: a Dunmer place names its own mods first) or the marsh's. Skyrim.esm is always last."""
    global STYLE_ORDER, _stations
    want = ([p for p in order if p != "Skyrim.esm"] + ["Skyrim.esm"]) if order else list(_STYLE_DEFAULT)
    if want != STYLE_ORDER:
        STYLE_ORDER, _stations = want, None


# the keyword the game keys a crafting station on (the build's own map, tools/places/check.py CRAFT_KEYWORD)
STATION_KEYWORD = {"forge": "CraftingSmithingForge", "anvil": "CraftingSmithingForge",
                   "armour-workbench": "CraftingSmithingArmorTable", "grindstone": "CraftingSmithingSharpeningWheel",
                   "smelter": "CraftingSmelter", "tanning-rack": "CraftingTanningRack", "alchemy-lab": "WICraftingAlchemy",
                   "arcane-enchanter": "WICraftingEnchanting", "cooking-pot": "CraftingCookpot",
                   "oven": "BYOHCraftingOven", "staff-enchanter": "DLC2StaffEnchanter"}


def station_base(station: str, path: Path | None = None) -> dict | None:
    """The working crafting furniture for a station kind, from the catalogue: a base whose record carries the
    station's crafting keyword (what the game keys on; never chosen by name or look), non-Nordic, in the plugins whose
    style our places use first (STYLE_ORDER), never a hidden, test or dungeon variant. When no such base carries the
    keyword, the vanilla working base (Skyrim.esm), marked `fallback` with the reason: function wins, the look is the
    owner's call in the studio."""
    global _stations
    path = path or CATALOGUE
    if _stations is None:
        _stations = {}
        if path.exists():
            with path.open() as f:
                for line in f:
                    if '"FURN"' in line:
                        r = json.loads(line)
                        if r.get("type") == "FURN" and r.get("model") and r.get("plugin") in STYLE_ORDER \
                                and not re.search(STATION_SKIP, r.get("edid") or ""):
                            for st, pat in STATION_EDID.items():
                                kw = STATION_KEYWORD.get(st)
                                if (re.search(pat, r.get("edid") or "", re.I) or (kw and kw in r.get("keywords", []))) \
                                        and (not kw or kw in (r.get("keywords") or [])):
                                    _stations.setdefault(st, []).append(r)
    cands = _stations.get(station) or []
    styled = [r for r in cands if not r.get("nordic")]
    if styled:
        return min(styled, key=lambda r: (STYLE_ORDER.index(r["plugin"]), r["key"]))
    vanilla = sorted((r for r in cands if r["plugin"] == "Skyrim.esm"), key=lambda r: r["key"])
    if not vanilla:
        return None
    return {**vanilla[0], "fallback": f"the vanilla working base: no non-Nordic base carries {STATION_KEYWORD[station]}"}
