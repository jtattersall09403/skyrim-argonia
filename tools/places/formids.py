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
