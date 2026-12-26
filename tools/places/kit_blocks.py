"""A kit-built place's street blocks in its game files: every fixed kit piece in a square of ground drawn as one model,
as Skyrim ships its own streets (docs/design/skyrim-asset-methods.md, 2.8), each piece left as its collision alone.

The place's `kit_blocks.json` lists its blocks as tools/kits/economy made them: {"namespace", "blocks": [{"name", "pos",
"model", "bounds", "drawn": the key of the models it was drawn from, "members": {row id: pose key}}]}. The place's own rows never change. `apply` runs in the build
after the walking mesh and before the bases are made: a block whose members all stand as they stood when it was made
becomes one static of ours, and each member's base its collision-only copy. A block with a member moved, added to its
square by the kit or taken away, or a piece's model changed since, is left out and its pieces are drawn as they are: right, only dearer, until that block
is made again. `owed` says which squares those are, and they alone are made (tools/kits/economy/blocks.py); every other block stands as it was made.
`stale` says it in words: the draft check and the lane check fail on it."""
from __future__ import annotations

import hashlib
import json
import os
import re
from collections import defaultdict
from pathlib import Path

from tools.places.kit_intake import DERIVED, UNITS, load, pose_key

FILE = "kit_blocks.json"
SQUARE = 40.0        # metres of ground a side: Gideon's 13,526 draws come to about 860 (20 m: 1,993; 30 m: 1,167)
FEW = 50             # a place with fewer kit pieces and no list of blocks draws each alone: South Watch has 19


def solid_model(model: str) -> str:
    """Where a piece's collision-only copy stands: beside the kit's models, in `solids`."""
    head, _, name = model.rpartition("/")
    return f"{head}/solids/{name}"


def drawn_model(model: str) -> str:
    """The model a player sees of a built piece: a member's own base is its collision-only copy, which has nothing to see."""
    return re.sub(r"(?i)/solids/(?=[^/]+$)", "/", model.replace("\\", "/"))


def member(row: dict) -> bool:
    """A fixed piece of the kit's own that a block may draw: never a door, a piece with a state, or one of ours."""
    k = row.get("kit") or {}
    return bool(k) and not k.get("sign") and row.get("kind") == "static" and not row.get("removed") and not row.get("disabled") \
        and not (row.get("door") or row.get("enable_parent") or row.get("name"))


def drawing(row: dict) -> bool:
    """A street block of `apply`'s: a picture with no collision. What stands there is its members, each with its own
    collision, so no check of what a body meets reads the block (its box is 40 m of open street)."""
    return ".block." in str(row.get("id") or "") and row.get("rot") == [0, 0, 0] and not row.get("kit")


def on_disk(model: str) -> bool:
    """A model path as a base names it (`Argonia/Gideon/...` under a kit's derived folder)."""
    ns = model.removeprefix("meshes/").split("/")[1].lower()
    return (DERIVED / f"argonia-{ns}" / "meshes" / model.removeprefix("meshes/")).is_file()


def looks(raw: bytes) -> str:
    """The sha of what a model shows: its shapes, their pictures and how each is shaded, never its solids."""
    from tools.places.assets import nifglb
    h = hashlib.sha1()
    for s in nifglb.dump(raw)["shapes"]:
        for k, v in sorted(s.items()):
            if hasattr(v, "tobytes"):
                h.update(k.encode() + str(v.shape).encode() + v.tobytes())
            elif k not in ("pos", "idx", "nrm", "uv", "col"):       # where they stand in the file
                h.update(f"{k}={v}".encode())
    return h.hexdigest()


def of_models(models, sha, kept: str) -> str | None:
    """The key of some models by `sha`; None where this machine lacks one, and nothing can be said. A file's sha is
    kept by its size and time, so a city's thousand models are read once."""
    kept = Path.home() / ".argonia" / "cache" / kept
    try:
        known = json.loads(kept.read_text())
    except (OSError, ValueError):
        known = {}
    h, new = hashlib.sha1(), False
    for m in sorted({m.removeprefix("meshes/") for m in models}):
        f = DERIVED / f"argonia-{m.split('/')[1].lower()}" / "meshes" / m
        if not f.is_file():
            return None
        st = f.stat()
        was = known.get(str(f))
        if not was or was[:2] != [st.st_size, st.st_mtime_ns]:
            was = known[str(f)] = [st.st_size, st.st_mtime_ns, sha(f.read_bytes())]
            new = True
        h.update(f"{m} {was[2]}\n".encode())
    if new:
        kept.parent.mkdir(parents=True, exist_ok=True)
        part = kept.with_suffix(f".{os.getpid()}")
        part.write_text(json.dumps(known))
        part.replace(kept)
    return h.hexdigest()[:12]


def drawn(models) -> str | None:
    """The key of what some models show. A model given other solids shows the same, so its block stands."""
    k = of_models(models, looks, "kit-blocks-looks.json")
    return k and "look:" + k


def whole(models) -> str | None:
    """The key of the models' whole files, which a block made before `drawn` read their looks alone was given."""
    return of_models(models, lambda raw: hashlib.sha1(raw).hexdigest(), "kit-blocks-sha.json")


def why_not(block: dict, by_id: dict, table: dict) -> str | None:
    """Why a block no longer shows what stands in its square, or None."""
    rows = [by_id.get(i) for i in block["members"]]
    for (i, key), r in zip(block["members"].items(), rows):
        if r is None:
            return f"{i} is gone"
        if not member(r) or pose_key(r) != key:
            return f"{i} has moved or changed"
    key = drawn if str(block.get("drawn")).startswith("look:") else whole
    now = key(table[r["base"]]["model"] for r in rows)
    return "a model in it was made again after it" if now and now != block.get("drawn") else None


def stripped(home: Path) -> list[str]:
    """The kit models under a folder of models that are only their own collision: byte for byte the copy in `solids`."""
    out = []
    for s in home.rglob("solids/*.nif"):
        whole = s.parent.parent / s.name
        if whole.is_file() and whole.stat().st_size == s.stat().st_size and whole.read_bytes() == s.read_bytes():
            out.append(str(whole.relative_to(home)))
    return sorted(out)


def unseen(rows: list[dict]) -> list[str]:
    """The place's kit pieces whose own model is only its collision: the game would draw nothing where they stand."""
    table, out = load(), []
    used = {t.get("namespace") for r in rows if member(r) for t in [table.get(r["base"], {})]} - {None}
    lost = {ns: set(stripped(DERIVED / f"argonia-{ns}" / "meshes")) for ns in used}
    for r in rows:
        t = table.get(r["base"]) if member(r) else None
        if t and t["model"].removeprefix("meshes/") in lost.get(t.get("namespace"), ()):
            out.append(f"{r['id']} would not be seen: {t['model']} is its collision-only copy; take the whole model from the kit's export again")
    return out


def corner(block: dict) -> tuple[float, float]:
    """The spot (metres) a place's squares are counted from, as this block of it was made."""
    return tuple(round(block["pos"][i] / UNITS - (int(n) + .5) * SQUARE, 1) for i, n in enumerate(block["name"].split("_")))


def square(row: dict, org) -> str:
    return "_".join(str(int((row["pos"][i] / UNITS - org[i]) // SQUARE)) for i in (0, 1))


def owed(place_dir: Path, rows: list[dict], org=None) -> dict[str, str]:
    """{square: why} of the blocks to make: one whose members no longer stand as it draws them, and one of pieces no block draws.
    `org`: where squares are counted from in a place with no block yet."""
    f, mine = place_dir / FILE, {r["id"]: r for r in rows if member(r)}
    if not f.exists() and len(mine) < FEW:
        return {}
    table, blocks = load(), json.loads(f.read_text())["blocks"] if f.exists() else []
    org = corner(blocks[0]) if blocks else org if org is not None else (0.0, 0.0)
    out = {b["name"]: why for b in blocks if (why := why_not(b, mine, table))}
    for i in [i for b in blocks if b["name"] in out for i in b["members"] if i in mine]:          # one that went to another square is that one's now
        out.setdefault(square(mine[i], org), f"{i} came to it")
    for i in sorted(mine.keys() - {i for b in blocks for i in b["members"]}):
        out.setdefault(square(mine[i], org), f"{i} is in no block")
    return out


def stale(place_dir: Path, rows: list[dict]) -> list[str]:
    """The place's squares whose block is no longer what stands there, and the kit pieces no block draws."""
    f, mine = place_dir / FILE, {r["id"]: r for r in rows if member(r)}
    if not f.exists() and len(mine) < FEW:
        return []
    table, blocks = load(), json.loads(f.read_text())["blocks"] if f.exists() else []
    cure = f"(python -m tools.kits.economy.blocks {place_dir.name} --write makes these squares alone, then python -m tools.places built edit {place_dir.name} --changed)"
    out = [f"street block {b['name']} is stale: {why} {cure}" for b in blocks if (why := why_not(b, {r["id"]: r for r in rows}, table))]
    alone = defaultdict(list)
    for i in mine.keys() - {i for b in blocks for i in b["members"]}:
        alone[tuple(int(v // (SQUARE * UNITS)) for v in mine[i]["pos"][:2])].append(i)
    return out + [f"street blocks leave out {len(v)} kit pieces, {min(v)} the first {cure}" for _, v in sorted(alone.items())]


def apply(refs: list[dict], place_dir: Path, ids, by_cell: dict, cell_of) -> tuple[list[dict], list[str]]:
    """The blocks put into a plan's refs (changed in place). Returns (the statics to add to the plan's own bases, notes)."""
    f = place_dir / FILE
    if not f.exists():
        return [], []
    table, own, notes, out = load(), [], [], []
    pid = place_dir.name
    by_id = {r["id"]: r for r in refs if r.get("id") and r.get("space") == "exterior"}
    solids: dict[str, str] = {}
    for b in json.loads(f.read_text())["blocks"]:
        rows = [by_id.get(i) for i in b["members"]]
        why = why_not(b, by_id, table)
        models = {table[r["base"]]["model"] for r in rows if r} if why is None else set()
        lost = [m for m in [b["model"], *map(solid_model, sorted(models))] if not on_disk(m)] if why is None else []
        if why or lost:
            notes.append(f"kit block {b['name']} is not used, its pieces are drawn one by one: {why or f'no file {lost[0]}'}")
            continue
        for r in rows:
            k = r["base"]
            if k not in solids:
                solids[k] = ids(f"stat:solid:{k}")
                t = table[k]
                own.append({"kind": "modelstatic", "fk": solids[k], "edid": f"{t['edid']}_Solid_{pid.replace('-', '')}",
                            "model": solid_model(t["model"]), "bounds": t["bounds"]})
            r["base"] = solids[k]
        key = f"{pid}:{b['name']}"
        base = ids(f"stat:block:{key}")
        own.append({"kind": "modelstatic", "fk": base, "edid": f"ArgoniaBlock_{pid.replace('-', '')}_{b['name'].replace('-', 'm')}",
                    "model": b["model"], "bounds": b["bounds"]})
        cell = tuple(cell_of(*b["pos"][:2]))
        out.append({"id": f"{pid}.block.{b['name']}", "edid": None, "base": base, "kind": "static", "pos": b["pos"],
                    "rot": [0, 0, 0], "scale": 1.0, "layer": "place", "fk": ids(f"ref:block:{key}"), "space": "exterior",
                    "cell": list(cell if cell in by_cell else rows[0]["cell"]), "persistent": False, "disabled": False,
                    "visible_when_distant": False, "dont_havok_settle": False,
                    # its windows take their night from the reference that draws them, now the block's
                    **next(({"emittance": r["emittance"]} for r in rows if r.get("emittance")), {})})
    refs += out
    return own, notes
