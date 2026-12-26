#!/usr/bin/env python3
"""The tracked ledgers: what keys each one's rows, how two copies of one row are settled, and the check that every
ledger holds one row a key and no conflict marker.

    python3 tooling/ledgers.py check [<path> ...]     every ledger (or those named): exit 1 on a doubled key or a
                                                     conflict marker, each said with its file, key and lines
    python3 tooling/ledgers.py single <path> ...     rewrite each named ledger one row a key (the settled copy)

A rebase merges a ledger by its rows' keys (merge=jsonl-id, tooling/jsonl_id_merge.py, registered for every worktree
by tooling/git_merge_setup.sh), so another lane's rows and changes come in and nobody is handed a conflict. A ledger
merged by plain lines doubles any row the two sides each wrote: an old unclosed copy of a red lesson beside its
closed row read as owed again (2026-12-08). The lane check (`make land`) runs `check` on every ledger.
"""
from __future__ import annotations

import fnmatch
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MARKERS = ("<<<<<<<", "=======", ">>>>>>>", "|||||||")
OWED_FIELDS = ("key", "door", "id")   # tools/places/owedlist.py FIELDS: the field an owed list keys its rows by


def _line(r: dict, ln: str) -> str:
    return ln.strip()


def _id(r: dict, ln: str) -> str:
    return str(r.get("id", ln.strip()))


def _slug(r: dict, ln: str) -> str:
    return str(r.get("slug", ln.strip()))


def _item(r: dict, ln: str) -> str:
    # an owner item is rewritten in place as it moves (owner_inbox.py); acks and statuses are events
    return f"item {r.get('issue')}.{r.get('k')}" if r.get("kind") == "item" else ln.strip()


def _owed(r: dict, ln: str) -> str:
    k = next((str(r[f]) for f in OWED_FIELDS if f in r), None)
    if k is None:
        return ln.strip()
    return f"{k}|{r['fault']}" if "fault" in r else k


# (path glob, row key); the first that matches. Event logs key by the whole line: the same event twice is a double.
LEDGERS: list[tuple[str, object]] = [
    ("docs/red-lessons.jsonl", _id),
    ("docs/rulings-index.jsonl", _id),
    ("docs/asks.jsonl", _slug),
    ("docs/owner-items.jsonl", _item),
    ("docs/work-status.jsonl", _line),
    ("docs/work-dropped.jsonl", _line),
    ("docs/asks-merged.jsonl", _line),
    ("docs/projection-history.jsonl", _line),
    ("docs/place-progress-history.jsonl", _line),
    ("newworld/places/rulings.jsonl", _id),
    ("newworld/places/walks.jsonl", _line),
    ("newworld/places/*/rulings.jsonl", _id),
    ("newworld/places/*/walk-faults.jsonl", _id),
    ("newworld/places/*/timelog.jsonl", _line),
    ("newworld/places/*/*_owed.jsonl", _owed),
]
FORMIDS = "newworld/places/*/formids*.json"   # a JSON object: one key once


def key_of(path: str):
    p = str(path)
    for g, k in LEDGERS:
        if fnmatch.fnmatch(p, g) or fnmatch.fnmatch(p, "*/" + g):
            return k
    return None


def _rank(r: dict) -> tuple:
    """How far a red lesson's copy went: reopened past a closing, closed, green, then unclosed."""
    return (r.get("again", 0), r.get("state") == "closed", bool(r.get("green_sha")), bool(r.get("lesson")))


def settle(path: str, a: dict, b: dict) -> dict:
    """Of two copies of one row in one file, the one that stands: a red lesson's furthest copy (a closed row over an
    unclosed copy of it), otherwise the later."""
    if str(path).endswith("red-lessons.jsonl") and _rank(a) != _rank(b):
        return max(a, b, key=_rank)
    return b


def said(v: dict) -> tuple:
    """What a stated item says, whenever it was said: the same figure for the same reason is one statement."""
    return bool(v.get("none")), v.get("pct"), v.get("why")


def join_items(a: dict, b: dict, base: dict | None = None) -> dict:
    """Two copies of one place's stated progress (docs/place-progress/<place>.json) as one: each item the one stated later, the rest from the later copy.
    A copy that says of an item only what `base`, their common start, said has not stated it, whatever hour it bears: the other's stands."""
    new, old = (b, a) if b.get("at", "") > a.get("at", "") else (a, b)
    items = dict(new.get("items") or {})
    was = (base or {}).get("items") or {}
    for k, v in (old.get("items") or {}).items():
        same = [k in was and said(x) == said(was[k]) for x in (v, items.get(k, {}))]
        if k not in items or (same[1] if same[0] != same[1] else since(v) > since(items[k])):
            items[k] = v
    return {**new, "items": items}


def since(v: dict) -> str:
    """When a stated item was first said (`since`); a figure said again as it stands keeps that hour, so it never outdoes a newer one."""
    return v.get("since") or v.get("at", "")


def single(path: str, lines: list[str]) -> list[str]:
    """The ledger's lines one a key, each key where it first stood, holding its settled copy."""
    kf = key_of(path) or _line
    order: list[str] = []
    got: dict[str, tuple[dict, str]] = {}
    for ln in lines:
        if not ln.strip():
            continue
        r = json.loads(ln)
        k = kf(r, ln)
        if k in got:
            keep = settle(path, got[k][0], r)
            got[k] = (keep, ln if keep is r else got[k][1])
        else:
            order.append(k)
            got[k] = (r, ln)
    return [got[k][1].rstrip("\n") for k in order]


def faults(path: Path, rel: str) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return []
    out = [f"{rel}:{i}: a conflict marker ({ln[:7]}): settle the rows by key, then run `python3 tooling/ledgers.py "
           f"single {rel}`" for i, ln in enumerate(text.splitlines(), 1) if ln.startswith(MARKERS)]
    if out:
        return out
    if fnmatch.fnmatch(rel, FORMIDS):
        seen: dict = {}
        dup: list[str] = []

        def pairs(kv):
            for k, _ in kv:
                if k in seen:
                    dup.append(k)
                seen[k] = 1
            return dict(kv)
        try:
            json.loads(text, object_pairs_hook=pairs)
        except ValueError as e:
            return [f"{rel}: not JSON ({e})"]
        return [f"{rel}: key {k!r} twice: keep the one the plugin was written with" for k in dup]
    kf = key_of(rel)
    if kf is None:
        return []
    where: dict[str, list[int]] = {}
    for i, ln in enumerate(text.splitlines(), 1):
        if not ln.strip():
            continue
        try:
            r = json.loads(ln)
        except ValueError:
            out.append(f"{rel}:{i}: not a JSON row")
            continue
        where.setdefault(kf(r, ln), []).append(i)
    out += [f"{rel}: key {k[:90]!r} on lines {', '.join(map(str, n))}: one row a key; `python3 tooling/ledgers.py "
            f"single {rel}` keeps the settled copy" for k, n in where.items() if len(n) > 1]
    return out


def split_ids(root: Path, rels: list[str]) -> list[str]:
    """A form id key in two parts of one place's form ids (a merge of each part alone can leave one so)."""
    out = []
    for place in sorted({Path(r).parent for r in rels if fnmatch.fnmatch(r, FORMIDS)}):
        where: dict[str, list[str]] = {}
        for f in sorted((root / place).glob("formids*.json")):
            try:
                for k in json.loads(f.read_text(encoding="utf-8") or "{}"):
                    where.setdefault(k, []).append(f.name)
            except ValueError:
                continue
        out += [f"{place}: form id key {k!r} in {' and '.join(n)}: keep it in one" for k, n in where.items() if len(n) > 1]
    return out


def id_clashes(root: Path, rels: list[str]) -> list[str]:
    """Two keys of one place on one form id that are not aliases (any parts): two records with one FormKey, and the
    plugin's write fails. Two lanes each taking the next free id meet so; the landing settles a lane's new keys."""
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    try:
        from tools.places import formids
    except ImportError:   # a tree without the place tools (a test's own repo)
        return []
    out = []
    for place in sorted({Path(r).parent for r in rels if fnmatch.fnmatch(r, FORMIDS)}):
        try:
            got = formids.clashes(root / place)
        except ValueError:
            continue   # a key in two parts: split_ids says it
        out += [f"{place}: form id {v:06X} held by {', '.join(ks)}: `python -m tools.places.formids renumber "
                f"{place.name} <the later key>`" for v, ks in got.items()]
    return out


def every(root: Path = REPO) -> list[str]:
    globs = [g for g, _ in LEDGERS] + [FORMIDS]
    return sorted({str(p.relative_to(root)) for g in globs for p in root.glob(g) if p.is_file()})


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    verb, paths = (a[0], a[1:]) if a else ("check", [])
    if verb == "single":
        for rel in paths:
            p = REPO / rel if not Path(rel).is_absolute() else Path(rel)
            lines = p.read_text(encoding="utf-8").splitlines()
            new = single(rel, lines)
            p.write_text("".join(ln + "\n" for ln in new), encoding="utf-8")
            print(f"{rel}: {len([x for x in lines if x.strip()])} rows, {len(new)} kept")
        return 0
    if verb != "check":
        print(__doc__)
        return 2
    rels = paths or every()
    bad = [f for rel in rels for f in faults(REPO / rel, rel)] + split_ids(REPO, rels) + id_clashes(REPO, rels)
    for f in bad:
        print(f)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
