"""A place's form ids, stable for life (tools/places/build.py `Ids` gives them out): the map {key: local form id}
kept beside the place files as `formids.json`, and when it grows past PART_BYTES as further parts `formids.1.json`,
`formids.2.json` ... The parts are one map: keys sorted, `formids.json` filled first, each part at most about
PART_BYTES, so the same map always writes the same files, and a map under the limit is the one file it always was
(the text `json.dumps(map, sort_keys=True)` and a newline). A key in two parts is an error. Every reader of a place's
form ids reads them through `read`."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

PART_BYTES = 700_000
FIRST = "formids.json"
PART = re.compile(r"^formids\.(\d+)\.json$")


def part_paths(pdir: Path) -> list[Path]:
    """The place's form-id files in order: formids.json, then formids.1.json, formids.2.json ..."""
    pdir = Path(pdir)
    more = sorted(((int(m.group(1)), p) for p in pdir.glob("formids.*.json") if (m := PART.match(p.name))))
    return ([pdir / FIRST] if (pdir / FIRST).exists() else []) + [p for _, p in more]


def is_part(name: str) -> bool:
    return name == FIRST or bool(PART.match(name))


def read(pdir: Path) -> dict[str, int]:
    """The place's whole map; ValueError when a key stands in two parts."""
    out: dict[str, int] = {}
    for p in part_paths(pdir):
        for k, v in json.loads(p.read_text(encoding="utf-8")).items():
            if k in out:
                raise ValueError(f"{p}: form id key {k} is in two parts of the place's form ids")
            out[k] = v
    return out


def texts(ids: dict[str, int], limit: int = PART_BYTES) -> list[str]:
    """The map's parts as text: keys sorted, each part filled to at most about `limit` bytes before the next."""
    keys = sorted(ids)
    whole = json.dumps({k: ids[k] for k in keys}, sort_keys=True) + "\n"
    if len(whole.encode("utf-8")) <= limit:
        return [whole]
    parts, cur, size = [], {}, 2
    for k in keys:
        item = len(json.dumps({k: ids[k]}).encode("utf-8"))   # '{"k": v}': the entry and its separator, near enough
        if cur and size + item > limit:
            parts.append(cur)
            cur, size = {}, 2
        cur[k] = ids[k]
        size += item
    if cur:
        parts.append(cur)
    return [json.dumps(p, sort_keys=True) + "\n" for p in parts]


def write(pdir: Path, ids: dict[str, int], limit: int = PART_BYTES) -> list[Path]:
    """Write the map in its parts (atomically each), taking away parts no longer needed. Returns the files written."""
    pdir = Path(pdir)
    pdir.mkdir(parents=True, exist_ok=True)
    got = texts(ids, limit)
    names = [FIRST] + [f"formids.{i}.json" for i in range(1, len(got))]
    for name, text in zip(names, got):
        p = pdir / name
        tmp = p.with_suffix(".json.tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, p)
    for p in part_paths(pdir):
        if p.name not in names:
            p.unlink()
    return [pdir / n for n in names]


# ---- one form id, one form ----------------------------------------------------------------------------------------
# Two keys may share an id only as an alias (build.py Ids.alias): `door:<room>` for the ref leading into a room, and
# `ref:<formid_key>` for a row that names its own key. Any other two keys on one id are two records with one FormKey,
# and the plugin's write fails. Two lanes working one place each take the next free id from the same map, so their new
# keys meet on the same ids; the landing settles it (`settle`, run by tooling/land.sh after its rebase).

def aliases(pdir: Path) -> set[str]:
    """The alias keys the place's rows name (`ref:<formid_key>`)."""
    out: set[str] = set()
    for f in Path(pdir).rglob("*.jsonl"):
        if f.name == "refs.jsonl" or f.parent == Path(pdir):
            out |= {f"ref:{k}" for k in re.findall(r'"formid_key":\s*"([^"]+)"', f.read_text(encoding="utf-8"))}
    return out


def is_alias(key: str, al: set[str]) -> bool:
    return key.startswith("door:") or key in al


def clashes(pdir: Path, ids: dict[str, int] | None = None) -> dict[int, list[str]]:
    """{form id: its keys} for every id two keys hold that are not aliases."""
    ids = read(pdir) if ids is None else ids
    al = aliases(pdir)
    by: dict[int, list[str]] = {}
    for k, v in ids.items():
        if not is_alias(k, al):
            by.setdefault(v, []).append(k)
    return {v: sorted(ks) for v, ks in by.items() if len(ks) > 1}


def renumber(pdir: Path, keys: list[str], ids: dict[str, int] | None = None, floor: int = 0) -> dict[str, tuple[int, int]]:
    """Give each key a fresh id above the place's highest, its aliases (keys on its old id that are aliases) moving
    with it; writes the map. Returns {key: (old, new)}."""
    ids = read(pdir) if ids is None else ids
    al = aliases(pdir)
    top = max([*ids.values(), floor])
    moved: dict[str, tuple[int, int]] = {}
    for k in keys:
        if k not in ids or k in moved:
            continue
        old = ids[k]
        top += 1
        others = [a for a, v in ids.items() if v == old and a != k]
        ids[k] = top
        moved[k] = (old, top)
        for a in others:   # an alias of this key goes with it only when no other non-alias key keeps the old id
            if is_alias(a, al) and not any(v == old and not is_alias(b, al) for b, v in ids.items() if b != a):
                ids[a] = top
    write(pdir, ids)
    return moved


def settle(pdir: Path, base: dict[str, int]) -> dict[str, tuple[int, int]]:
    """This tree's NEW keys (not in `base`, main's map) that share an id with a key main holds under another name are
    given fresh ids above both maps' highest, so a lane's pieces never take ids another lane landed first."""
    ids = read(pdir)
    al = aliases(pdir)
    held = {v for k, v in base.items() if not is_alias(k, al)}
    new = [k for k in sorted(ids) if k not in base and not is_alias(k, al) and ids[k] in held]
    if not new:
        return {}
    return renumber(pdir, new, ids, floor=max(base.values()))   # counted on from both maps' highest


def _base_map(ref: str, place: str, root: Path) -> dict[str, int]:
    import subprocess
    names = subprocess.run(["git", "-C", str(root), "ls-tree", "--name-only", f"{ref}:newworld/places/{place}"],
                           capture_output=True, text=True).stdout.split()
    out: dict[str, int] = {}
    for n in names:
        if is_part(n):
            t = subprocess.run(["git", "-C", str(root), "show", f"{ref}:newworld/places/{place}/{n}"],
                               capture_output=True, text=True).stdout
            out.update(json.loads(t) if t.strip() else {})
    return out


def main(argv: list[str] | None = None) -> int:
    """python -m tools.places.formids renumber <place> <key> ...   fresh ids for these keys (the later of a clash)
    python -m tools.places.formids settle <main ref> [<place> ...]  this tree's new keys off main's ids (land.sh)
    python -m tools.places.formids clashes [<place> ...]           every id two non-alias keys hold; exit 1 on any"""
    import sys
    argv = sys.argv[1:] if argv is None else argv
    root = Path(__file__).resolve().parents[2]
    places = root / "newworld" / "places"
    if len(argv) >= 3 and argv[0] == "renumber":
        for k, (o, n) in renumber(places / argv[1], argv[2:]).items():
            print(f"{argv[1]}: {k} {o:06X} -> {n:06X}")
        return 0
    if (len(argv) >= 2 and argv[0] == "settle") or (argv[:1] == ["clashes"]):
        names = argv[2:] if argv[0] == "settle" else argv[1:]
        pids = names or sorted(p.name for p in places.iterdir() if (p / FIRST).exists())
        bad = 0
        for pid in pids:
            if not (places / pid / FIRST).exists():
                continue
            if argv[0] == "settle":
                for k, (o, n) in settle(places / pid, _base_map(argv[1], pid, root)).items():
                    print(f"newworld/places/{pid}: {k} {o:06X} -> {n:06X} (main holds {o:06X})")
            else:
                for v, ks in clashes(places / pid).items():
                    print(f"newworld/places/{pid}: form id {v:06X} held by {', '.join(ks)}: `python -m tools.places."
                          f"formids renumber {pid} <the later key>`")
                    bad = 1
        return bad
    print(main.__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
