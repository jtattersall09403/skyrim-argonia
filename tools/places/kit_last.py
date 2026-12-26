"""A kit's export against the last one taken in: what the kit changed since is applied, and what we changed since stands.

    rows(place, space, there, new, take)     the space's rows with the kit's changes in them, and what clashes
    fields(last, new, there)                 one row or record: (what it is now, the fields that clash)
    Files(namespace)                         an export's models and pictures, each file by the same rule

Three things are read: the last export taken (its rows in the store tools/places/built.py keeps, their digests in
newworld/built/exports/<place>.json; its files' digests in newworld/built/exports/files-<kit>.json), this export, and what stands. A field the kit left
as it was stays as it stands, whoever set it since. A field the kit changed is taken where it stands as the last export had it. Where the
kit changed it and we did too, that is a clash: it is listed and ours stands, until `--take <id or model>,...` asks for the kit's.

A place taken in before these records were kept has no last export. There a row a saved edit speaks of, or one no longer posed as the kit posed
it, is ours; any other is as the kit gave it. A file there that is not the export's is listed, and `--take` says which are the kit's new ones."""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

from tools.places import built

POSE = ("base", "pos", "rot", "scale")      # one thing: where a piece stands is not taken half from each
TOLD = ("kit",)                             # what the row says of the kit's piece: the kit's word
UNKNOWN = "?"
NEAR = 140.0                                # two metres: a piece of one model that went from here and one that came is one piece moved
OURS = ("door", "lock", "key", "emittance", "flags")      # what our own tools set on a kit's row, where no last export tells whether the kit did


def folder(places: Path) -> Path:
    return Path(places).parent / "built" / "exports"


def _read(f: Path) -> dict:
    return json.loads(f.read_text())["last"] if f.exists() else {}


def _write(f: Path, d: dict) -> None:
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text('{"last": {\n' + ",\n".join(f" {json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(d.items())) + "\n}}\n")


def last(name: str, space: str, places: Path = built.PLACES) -> dict | None:
    """{id: row} of the last export taken for this space, or None."""
    d = _read(folder(places) / f"{name}.json").get(space)
    return {r["id"]: r for r in json.loads(built.get(d))} if d else None


def keep(name: str, space: str, new: list, places: Path = built.PLACES) -> None:
    f = folder(places) / f"{name}.json"
    _write(f, {**_read(f), space: built.put(json.dumps(sorted(new, key=lambda r: r["id"]), sort_keys=True).encode())})


def by_hand(place: str, places: Path = built.PLACES) -> tuple[set, set]:
    """(ids a saved edit of the place changed, ids one took out), for a place with no last export on record."""
    changed, gone = set(), set()
    for d in ("agent-edits", "edits"):
        for f in sorted((Path(places) / place / d).glob("*.json")):
            doc = json.loads(f.read_text())
            for op in doc.get("ops") or [] if isinstance(doc, dict) else []:
                i = op.get("id") or (op.get("ref") or {}).get("id")
                if op.get("op") == "ref.remove":
                    gone.add(i)
                elif i:
                    changed.add(i)
                    gone.discard(i)
    return changed, gone


def groups(*rows: dict) -> list[tuple]:
    keys = {k for r in rows for k in r} - {"id", *TOLD}
    return [POSE, *((k,) for k in sorted(keys - set(POSE)))]


def _same(a: dict, b: dict, g: tuple) -> bool:
    def said(r):
        return [r.get(k) or None if k in ("flags", "why") else r.get(k) for k in g]
    return said(a) == said(b)


def fields(was: dict, new: dict, there: dict, take: bool = False) -> tuple[dict, list[str]]:
    """What stands with the kit's changes since `was` in it; the fields both changed, which stand as ours."""
    out, clash = dict(there), []
    for g in groups(was, new, there):
        if _same(new, was, g) or _same(new, there, g):
            continue
        if not _same(there, was, g) and not take:
            clash.append("where it stands" if g == POSE else g[0])
            continue
        for k in g:
            if k in new:
                out[k] = new[k]
            else:
                out.pop(k, None)
    for k in TOLD:
        if k in new:
            out[k] = {**(there.get(k) or {}), **new[k]} if isinstance(new[k], dict) else new[k]
    if out.get("base") != there.get("base") and not new.get("emittance"):
        out.pop("emittance", None)          # the glow was that glass's
    return out, clash


def _untold(new: dict, there: dict, hand: bool, posed) -> dict:
    """What the last export is taken to have been, for a row with none on record: as it stands where nobody of ours touched it, as this export
    has it where the kit's own mark says it did not move the piece, and unknown (so a clash) where we did and it differs."""
    was = dict(there)
    if (there.get("kit") or {}).get("pose"):
        if not posed(there):
            same = (new.get("kit") or {}).get("pose") == there["kit"]["pose"]
            was.update({k: new.get(k) if same else UNKNOWN for k in POSE})
    elif hand:
        was.update({k: UNKNOWN for k in POSE})
    for k in there.keys() - {"id", *POSE, *TOLD}:
        if k in OURS:
            was[k] = new.get(k)
        elif hand:
            was[k] = UNKNOWN
    return was


def rows(place: str, space: str, there: list, new: list, take=(), places: Path = built.PLACES, record: bool = True) -> tuple[list, dict]:
    """(the space's rows now, {"changed", "added", "gone": counts, "clash": [(id, what)]}). A row neither export has is ours and stays."""
    from tools.places.kit_intake import untouched
    was, old, fresh, take = last(place, space, places), {r["id"]: r for r in there}, {r["id"]: r for r in new}, set(take)
    known = was is not None
    hand, out_by_hand = (set(), set()) if known else by_hand(place, places)
    n: dict = {"changed": 0, "added": 0, "gone": 0, "clash": []}
    if not known:
        was = {i: _untold(fresh[i], r, i in hand, untouched) for i, r in old.items() if i in fresh}
        was |= {i: r if i not in hand and (untouched(r) or not (r.get("kit") or {}).get("pose")) else {**r, "pos": None}
                for i, r in old.items() if i not in fresh and r.get("kit") and not r.get("layout")}
        was |= {i: fresh[i] for i in out_by_hand if i in fresh and i not in old}
    stay, left = [], []
    for r in there:                 # what the kit took out goes, unless we changed it since
        if r["id"] in fresh or r["id"] not in was:
            stay.append(r)
        elif r["id"] in take or all(_same(r, was[r["id"]], g) for g in groups(was[r["id"]]) if g[0] not in OURS):
            n["gone"] += 1
        else:
            stay.append(r)
            left.append(r)
            n["clash"].append((r["id"], "the kit took it out"))
    out, added = [], []
    for r in stay:
        if r["id"] not in fresh:
            out.append(r)
            continue
        got, clash = fields(was.get(r["id"], fresh[r["id"]]), fresh[r["id"]], r, r["id"] in take)
        n["changed"] += got != r
        n["clash"] += [(r["id"], w) for w in clash]
        out.append(got)
    for r in new:
        if r["id"] in old:
            continue
        if r["id"] in was and r["id"] not in take:        # we took it out: said only where the kit has changed it since
            if known and fields(was[r["id"]], r, was[r["id"]])[0] != was[r["id"]]:
                n["clash"].append((r["id"], "we took it out, and the kit changed it"))
            continue
        twin = next((q for q in left if q.get("base") == r.get("base") and math.dist((was[q["id"]].get("pos") or q["pos"]), r["pos"]) < NEAR), None)
        if twin and r["id"] not in take:            # the kit moved a piece we moved too: ours stands, and no second one beside it
            left.remove(twin)
            n["clash"].append((r["id"], f"the kit moved it, and so did we ({twin['id']})"))
            continue
        added.append(r)
    n["added"] = len(added)
    if record:
        keep(place, space, new, places)
    return out + added, n


def told(place: str, space: str, n: dict) -> str:
    said = f"{place} {space}: {n['changed']} rows changed by the kit, {n['added']} new, {n['gone']} taken out"
    return said + "".join(f"\n  CLASH {i}: {w}: ours stands (`--take {i}` for the kit's)" for i, w in n["clash"])


class Files:
    """An export's models and pictures taken in by the same rule. `take(...)` copies; `settle()`, once whatever else is done to
    them on the way in is done (cut, lit), writes down what each is now and accepts them as the built ones."""

    def __init__(self, namespace: str, derived: Path, places: Path = built.PLACES):
        self.ns, self.dest, self.places = namespace, Path(derived) / f"argonia-{namespace}", places
        self.record = folder(places) / f"files-{namespace}.json"
        self.last, self.copied, self.clash, self.untold = _read(self.record), [], [], []

    def take(self, data: Path, left=lambda name: False, named=(), whole: bool = False) -> list[str]:
        """The files the kit changed, copied over ours. `left`: names not taken yet; `named`: pieces whose clash the kit wins;
        `whole`: the export holds what the kit changed and nothing else (its own tools/changed.py)."""
        for sub in ("meshes", "textures"):
            for f in sorted((data / sub).rglob("*")) if (data / sub).is_dir() else ():
                rel = str(f.relative_to(data))
                if not f.is_file() or left(f.name):
                    continue
                to, was, asked = self.dest / rel, self.last.get(rel), any(w and w in f.name for w in named)
                sent = built.sha(f.read_bytes())
                if to.is_file():
                    if was and was[0] == sent and not asked:
                        continue
                    ours = built.sha(to.read_bytes())
                    if ours == sent:
                        self.last[rel] = [sent, ours]
                        continue
                    if not asked and was and was[1] not in (None, ours):
                        self.clash.append(rel)
                        continue
                    if not asked and not was and not whole:
                        self.untold.append(rel)
                        continue
                to.parent.mkdir(parents=True, exist_ok=True)
                part = to.with_name(to.name + ".part")
                shutil.copy2(f, part)
                part.replace(to)
                self.last[rel] = [sent, None]
                self.copied.append(rel)
        if self.copied:
            _write(self.record, self.last)      # a run stopped here leaves each as the kit's, not as a change of ours
        return self.copied

    def settle(self, why: str) -> None:
        moved = [k for k, v in self.last.items() if v[1] is None]
        for k in moved:
            f = self.dest / k
            self.last[k] = [self.last[k][0], built.sha(f.read_bytes()) if f.is_file() else None]
        if self.last:
            _write(self.record, self.last)
        if moved or self.copied:
            built.accept_models(self.dest.name, why, self.places, only=[*moved, *self.copied])

    def told(self) -> str:
        said = f"{self.ns}: {len(self.copied)} files the kit changed taken in"
        said += "".join(f"\n  CLASH {k}: we changed it since: ours stands (`--take {Path(k).stem}` for the kit's)" for k in self.clash)
        if self.untold:
            said += (f"\n  {len(self.untold)} files are not the export's and no last export is on record to say who changed them: ours stand. `--take` with the "
                     f"pieces the kit's commits say it changed takes those: " + ", ".join(sorted({Path(k).stem.split("_lod_")[0] for k in self.untold})[:40]))
        return said
