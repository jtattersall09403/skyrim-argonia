"""A plan made under the key scheme before 2026-12-24 carried to the one now, by proof.

That scheme hashed the raw bytes of the stock plan's code, the people and stock sources, the scale and the whole table of
unique things into every place's key, so its key can no longer be made from this tree. The plan's keyparts.json still
holds its stock key: the commit whose files give exactly that key is the one the plan was made from. Where the parts
as they are taken now (stock.plan.key_of, the people's identities.build_part) are the same at that commit and here, the
plan's whole key is made again from that commit's raw parts; only when it is the held key to the last digit does the
plan stand (build.key_stands) and take the new key. A plan whose own rows moved since is stale, as it was.

Nothing here makes a new key. Delete this file and its two calls in build.py once no shard's keyparts.json has a stock
key without KEY_SCHEME.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

from tools.places.stock import plan as stockplan

ROOT = Path(__file__).resolve().parents[2]
DB, STOCK, PEOPLE = "newworld/story/data/db", "newworld/sources/stock", "newworld/sources/people"
TABLES = ("stock_container", "stock_container_item", "stock_container_key", "stock_loose", "person_item", "trader",
          "trader_item", "unique_item", "household", "person", "lock_level")
WHOLE = ("lock_level", "unique_item")
CODE = tuple(f"tools/places/stock/{n}.py" for n in ("plan", "split", "records"))
COMMITS = 400   # how far back a plan's commit is looked for


def before(parts: dict | None) -> bool:
    """Whether a plan's recorded key parts are of the scheme before."""
    s = (parts or {}).get("stock")
    return isinstance(s, str) and not s.startswith(stockplan.KEY_SCHEME)


def _git(*a: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True).stdout


@lru_cache(maxsize=None)
def _commits(head: str) -> tuple[str, ...]:
    paths = [f"{DB}/{t}.jsonl" for t in TABLES] + [STOCK, PEOPLE, *CODE]
    return tuple(_git("log", f"-{COMMITS}", "--format=%H", "--topo-order", head, "--", *paths).decode().split())


@lru_cache(maxsize=None)
def _tree(rev: str) -> dict[str, str]:
    """{path: blob} of the files the scheme before read, at a commit."""
    out = _git("ls-tree", "-r", rev, "--", DB, f"{STOCK}/scale.json", f"{STOCK}/places", PEOPLE, *CODE).decode()
    return {ln.split("\t", 1)[1]: ln.split()[2] for ln in out.splitlines()}


@lru_cache(maxsize=None)
def _blob(sha: str) -> bytes:
    return _git("cat-file", "blob", sha)


def _at(rev: str, path: str) -> bytes | None:
    sha = _tree(rev).get(path)
    return _blob(sha) if sha else None


@lru_cache(maxsize=64)
def _lines(sha: str) -> list[tuple[dict, str]]:
    return [(json.loads(ln), ln) for ln in _blob(sha).decode().splitlines() if ln.strip()]


def _rows(rev: str, table: str) -> list[tuple[dict, str]]:
    sha = _tree(rev).get(f"{DB}/{table}.jsonl")
    return _lines(sha) if sha else []


def stock_key(rev: str, pid: str) -> str:
    """The stock key of the scheme before, as the files of a commit gave it."""
    h, pre = hashlib.sha256(pid.encode()), pid + "."
    for p in (f"{STOCK}/places/{pid}.json", f"{PEOPLE}/{pid}.json", f"{STOCK}/scale.json", *CODE):
        if (b := _at(rev, p)) is not None:
            h.update(p.rsplit("/", 1)[1].encode() + b)
    for t in TABLES:
        if (b := _at(rev, f"{DB}/{t}.jsonl")) is not None:
            if t not in WHOLE:
                b = "\n".join(ln for r, ln in _rows(rev, t) if r.get("place_id") == pid or any(
                    str(r.get(k) or "").startswith(pre) for k in ("person_id", "id", "household_id"))).encode()
            h.update(f"{t}.jsonl".encode() + b)
    return h.hexdigest()[:16]


def _new_stock(rev: str, pid: str) -> str:
    if _at(rev, f"{STOCK}/places/{pid}.json") is None:
        return stockplan.KEY_SCHEME + "none"
    return stockplan.key_of(pid, lambda t: [r for r, _ in _rows(rev, t)], json.loads(_at(rev, f"{STOCK}/scale.json") or b"{}"))


def _new_people(rev: str, pid: str) -> str:
    """identities.build_part of the people source as a commit had it."""
    from tools.places import identities
    raw = _at(rev, f"{PEOPLE}/{pid}.json")
    if raw is None:
        return ""
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "sources/people").mkdir(parents=True)
        (Path(d) / "sources/people" / f"{pid}.json").write_bytes(raw)
        (Path(d) / "sources/people/lookups.json").write_bytes(_at(rev, f"{PEOPLE}/lookups.json") or b"{}")
        return identities.build_part(pid, Path(d) / "places")


def travel(pid: str) -> str:
    """The travel part as the scheme before took it, whole rows, from the tables as they are."""
    from tools.places import build as B
    routes = B.travel_routes(pid)
    ends = {f"{m}:{r['to_place_id']}": [B.stop_arrival(r["to_place_id"], m), B.return_operator(r["to_place_id"], m, pid)]
            for m, rs in routes.items() for r in rs}
    return json.dumps([[s for s in B.jsonl(B.DB / "travel_stop.jsonl") if s["place_id"] == pid], routes, ends], sort_keys=True)


@lru_cache(maxsize=None)
def _made_at(pid: str, held: str, commits: tuple) -> str | None:
    """The newest commit whose files give a plan's recorded stock key."""
    return next((r for r in commits if stock_key(r, pid) == held), None)


def old_parts(pdir: Path, held: str) -> dict | None:
    """The raw parts of the plan's key at the commit it was made from, when what the plan reads of the place's stock and
    people is the same there and here; None when it moved, or no commit gives the held stock key."""
    from tools.places import identities
    pid = pdir.name
    rid = pid.split("@")[0]
    rev = _made_at(pid, held, _commits(_git("rev-parse", "HEAD").decode().strip()))
    if rev is None or _new_stock(rev, pid) != stockplan.key(pid):
        return None
    if _new_people(rev, rid) != (identities.build_part(pid, pdir.parent) if identities.source(pid, pdir.parent).exists() else ""):
        return None
    raw = _at(rev, f"{PEOPLE}/{rid}.json")
    return {"stock": held, "travel": travel(pid), "people": hashlib.sha256(raw).hexdigest() if raw is not None else ""}
