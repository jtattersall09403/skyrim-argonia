"""What is built of each place, part by part: it stays as it was made, and a change is an edit of the parts it names.

    python -m tools.places built check [<place> ...]                       what is built against its record, exit 1 on a difference
    python -m tools.places built edit <place> <part> ... --why "<why>"     the change of the place's files made into what is built
                                      [--again]                            a walking mesh, a block or a joined square named, made again; any other part only on his ask, quoted
                                      --changed                            in place of parts: all its files say that is not built
    python -m tools.places built parts <place>                             the parts of a place
    python -m tools.places built changed <place>                           what its files say that is not built yet, and the edit that builds it
    python -m tools.places built fetch [<place> ...]                       the stored parts this machine lacks, from the bucket
    python -m tools.places built over <main before> <the branch as checked> <main now>   after a rebase: a branch's edits made over main's
    python -m tools.places built models <folder> ... --why "<why>"         the kit models as they are on disk now, taken as the built ones

A place's record is `newworld/built/places/<place>.json`: the digest of each made part, and of each of the place's files as
they were when the parts were made; every edit stands with its reason in `newworld/built/edits/<place>.jsonl`. The made parts themselves lie in the store,
`~/.argonia/built/`, each under its own digest, where every tree and the play machine's update read them; each goes once to
the bucket. The parts: `room:<space>`, `street:<layout>`, `outside:<x>,<y>` (what stands in that cell), `ground:<x>,<y>`,
`mesh:<space>` and `mesh:<x>,<y>` (the walking mesh), `block:<name>`, `joined:<square>`, `person:<id>`, `people`, `stock`,
`boats` (the rides it offers) and `place`. The kit models a place is made of are held the same way, a file a folder: `newworld/built/models/<folder>.json`.

Nothing else decides what is made: no key, no version, no record elsewhere. The game file is written from the stored
parts (tools/places/build.py); a part with a record is used as it is, a place with no record is made whole once, and the
edit (tools/places/built_edit.py) makes only what it names and what that touches."""
from __future__ import annotations

import argparse
import base64
import datetime
import fcntl
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
import time
import zlib
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "newworld" / "places"
BUCKET = "s3://argonia-private-050977237313/nw/built-places"
LISTS = ("refs", "interiors", "land", "clear", "cells", "own", "boats", "shrines", "notes", "travel_waiting")
ID = re.compile(r"^ANP_.*?_([0-9A-HJKMNP-TV-Z]{26})(?:_|$)")


def store() -> Path:
    return Path(os.environ.get("ARGONIA_BUILT") or Path.home() / ".argonia" / "built")


def records(places: Path = PLACES) -> Path:
    """Where the records of a tree's places lie: beside its places folder."""
    return Path(places).parent / "built" / "places"


def edits_file(pid: str, places: Path = PLACES) -> Path:
    return Path(places).parent / "built" / "edits" / f"{pid}.jsonl"


def model_records(places: Path = PLACES) -> Path:
    return Path(places).parent / "built" / "models"


# ---- the store ------------------------------------------------------------------------------------------------------

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def blob(digest: str) -> Path:
    return store() / digest[:2] / digest


def put(data: bytes) -> str:
    """Stored under its digest, once; sent to the bucket by `send`."""
    d = sha(data)
    f = blob(d)
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_name(f".{d}.{os.getpid()}.{time.monotonic_ns()}")
        tmp.write_bytes(zlib.compress(data, 6))
        tmp.replace(f)
    return d


class Lost(RuntimeError):
    pass


def get(digest: str) -> bytes:
    """A stored object, from the bucket when this machine lacks it; one that is not what its name says is refused."""
    f = blob(digest)
    if not f.exists() and not fetch([digest]):
        raise Lost(f"{digest[:12]} is neither in {store()} nor in the bucket")
    try:
        data = zlib.decompress(f.read_bytes())
    except zlib.error as e:
        raise Lost(f"{f} cannot be read ({e})") from None
    if sha(data) != digest:
        raise Lost(f"{f} is not what was stored: it was changed on the disk")
    return data


def offline() -> bool:
    return os.environ.get("ARGONIA_BUILT_LOCAL") == "1" or bool(os.environ.get("ARGONIA_BUILT"))


def fetch(digests) -> bool:
    """The objects this machine lacks, taken from the bucket; True when none is lacking any more."""
    want = [d for d in dict.fromkeys(digests) if not blob(d).exists()]
    if want and not offline():
        def one(d):
            f = blob(d)
            f.parent.mkdir(parents=True, exist_ok=True)
            tmp = f.with_name(f".{d}.{os.getpid()}.part")
            if subprocess.run(["aws", "s3", "cp", "--only-show-errors", f"{BUCKET}/{d}", str(tmp)], capture_output=True).returncode == 0:
                tmp.replace(f)
        with ThreadPoolExecutor(8) as pool:
            list(pool.map(one, want))
    return all(blob(d).exists() for d in want)


def send() -> int:
    """Every stored object not yet in the bucket, sent there once and never taken away. How many went."""
    if offline():
        return 0
    f = store() / "sent.txt"
    sent = set(f.read_text().split()) if f.exists() else set()
    new = sorted(p.name for p in store().glob("[0-9a-f][0-9a-f]/*") if len(p.name) == 64 and p.name not in sent)

    def one(d):
        r = subprocess.run(["aws", "s3", "cp", "--only-show-errors", str(blob(d)), f"{BUCKET}/{d}"], capture_output=True, text=True)
        return d if r.returncode == 0 else None
    if len(new) > 200:       # a first record: one listing for all, and only what the bucket lacks goes
        import tempfile
        with tempfile.TemporaryDirectory(dir=store()) as t:
            for d in new:
                os.link(blob(d), Path(t) / d)
            r = subprocess.run(["aws", "s3", "sync", "--only-show-errors", "--size-only", t, BUCKET], capture_output=True, text=True)
        went = new if r.returncode == 0 else []
    else:
        with ThreadPoolExecutor(8) as pool:
            went = [d for d in pool.map(one, new) if d]
    if went:
        with f.open("a") as h:
            h.write("".join(f"{d}\n" for d in went))
    if len(went) < len(new):
        print(f"built: {len(new) - len(went)} stored parts did not reach the bucket; the next edit or check sends them", file=sys.stderr)
    return len(went)


# ---- a plan as parts ------------------------------------------------------------------------------------------------

def name_of(path: str, row) -> str:
    """What a row of a plan is, for life: its form id, its cell, the thing it says."""
    if not isinstance(row, dict):
        return str(row) if isinstance(row, str) else json.dumps(row, sort_keys=True)
    if path == "navmesh.navm":
        fid = struct.unpack_from("<I", base64.b64decode(row["record"]), 12)[0]
        return f"{row['space']}|{','.join(map(str, row.get('cell') or []))}|{fid:08X}"
    if path in ("land", "cells"):
        return f"{row['x']},{row['y']}"
    if path == "people.owned_beds":
        return row["bed"]
    if path == "stock.taken_out":
        return f"{row.get('holder')}|{row.get('item')}"
    if path == "boats":
        return "boats"
    if path == "shrines":
        return str(row.get("ref_id"))
    return str(row.get("fk") or json.dumps(row, sort_keys=True))


def flat(plan: dict) -> dict[tuple[str, str], tuple[int, object]]:
    """{(where in the plan, what it is): (its place in that list, the row)}; a value that is no list is one row, `#`. The lists
    are the plan's own, and those of its `people`, `stock` and `navmesh`."""
    out: dict = {}

    def rows(path, v):
        seen: dict = defaultdict(int)
        for i, r in enumerate(v):
            n = name_of(path, r)
            seen[n] += 1
            out[path, n if seen[n] == 1 else f"{n}#{seen[n]}"] = (i, r)
        out[path, "#"] = (-1, [])          # an empty list is a list
    for k, v in plan.items():
        if k in LISTS and isinstance(v, list):
            rows(k, v)
        elif k in ("people", "stock", "navmesh", "foes") and isinstance(v, dict):
            out[k, "#"] = (-1, {})
            for q, w in v.items():
                rows(f"{k}.{q}", w) if isinstance(w, list) and not (k == "navmesh" and q == "masters") else out.__setitem__((f"{k}.{q}", "#"), (-1, w))
        else:
            out[k, "#"] = (-1, v)
    return out


def whole(rows: dict) -> dict:
    """The plan its rows make: `flat` undone."""
    plan: dict = {}
    lists: dict = defaultdict(list)
    for (path, name), (i, v) in rows.items():
        head, _, rest = path.partition(".")
        if name != "#":
            lists[path].append((i, v))
        elif rest:
            plan.setdefault(head, {})[rest] = v if v != [] else []
        elif v != {} or head not in plan:
            plan[head] = v if v not in ([], {}) else type(v)()
    for path, got in lists.items():
        head, _, rest = path.partition(".")
        v = [r for _, r in sorted(got, key=lambda x: x[0])]
        if rest:
            plan.setdefault(head, {})[rest] = v
        else:
            plan[head] = v
    return plan


def person_part(who: str) -> str:
    return f"person:{who.rpartition('.')[2]}"


def part_of(path: str, name: str, row, where: dict[str, str]) -> str:
    """The part a row belongs to. `where`: {form id: its part}, for a row that only points at another."""
    head = path.partition(".")[0]
    if head in ("boats", "travel_waiting"):
        return "boats"
    if name == "#":
        return head if head in ("people", "stock") else "place"
    if path == "refs":
        if ".block." in str(row.get("id")):
            word = str(row["id"]).split(".block.", 1)[1]
            return f"joined:{word.removeprefix('joined.')}" if word.startswith("joined.") else f"block:{word}"
        if row["space"] != "exterior":
            return f"room:{row['space']}"
        return f"street:{row['layout']}" if row.get("layout") else f"outside:{row['cell'][0]},{row['cell'][1]}"
    if path == "interiors":
        return f"room:{row['space']}"
    if path == "navmesh.navm":
        return f"mesh:{row['cell'][0]},{row['cell'][1]}" if row["space"] == "exterior" else f"mesh:{row['space']}"
    if path == "land":
        return f"ground:{row['x']},{row['y']}"
    if path == "clear":
        return f"ground:{row['cell'][0]},{row['cell'][1]}"
    if path == "own":
        return where.get(str(row.get("fk")), "place")
    if head == "people":
        if isinstance(row, dict) and row.get("person"):
            return person_part(str(row["person"]))
        if isinstance(row, dict) and (m := ID.match(str(row.get("edid")))):
            return person_part(m.group(1))
        return where.get(str(row.get("owner")) if isinstance(row, dict) else "", "people")
    return "stock" if head == "stock" else "place"


def split(rows: dict) -> dict[str, list]:
    """{part: [[path, name, place in the list, row], ...]}, every row in one part."""
    where = {}
    for (path, name), (_, r) in rows.items():
        if path == "refs" and name != "#" and ".block." in str(r.get("id")):
            where[r["base"]] = part_of(path, name, r, {})
        elif path == "people.npcs" and name != "#":
            where[r["fk"]] = part_of(path, name, r, {})
    out: dict = defaultdict(list)
    for (path, name), (i, r) in sorted(rows.items(), key=lambda x: (x[0][0], x[1][0], x[0][1])):
        out[part_of(path, name, r, where)].append([path, name, i, r])
    return dict(out)


def dumped(rows: list) -> bytes:
    return json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()


def text_of(plan: dict) -> bytes:
    """A plan as the build has always written it (build.atomic_json)."""
    return (json.dumps(plan, indent=None, sort_keys=True) + "\n").encode()


# ---- a place's own files --------------------------------------------------------------------------------------------

PROSE = {"notes", "relations", "personality", "age_band_why", "status", "tier"}     # of a person's source row: nothing the build reads
_memo: dict = {}


def once(key, stamp, fn):
    """What a table of all places says, read once a process while the table stands."""
    if key not in _memo or _memo[key][0] != stamp:
        _memo[key] = (stamp, fn())
    return _memo[key][1]


def stood(f: Path):
    st = f.stat() if f.exists() else None
    return st and (st.st_size, st.st_mtime_ns)


def tables(places: Path) -> Path:
    return Path(places).parent / "story" / "data" / "db"


def table(places: Path, name: str) -> list[dict]:
    f = tables(places) / f"{name}.jsonl"
    from tools.places.stock.plan import table_rows
    return once(("table", str(f)), stood(f), lambda: table_rows(name, tables(places)))


def people_source(pid: str, places: Path) -> Path:
    from tools.places import identities
    return identities.source(pid, places)


def own_files(pid: str, places: Path = PLACES) -> dict[str, bytes]:
    """Every file the place is made from, by its path in the place's folder, and what it is made from beside it: `@people`, its
    people's source; `@stock`, its own rows of the stock tables; `@scenes`, the stock its hearings change; `@pieces`, the
    rows of the kit table its things stand on."""
    from tools.places import build as B, kit_table
    from tools.places.stock import hearing_stock, plan as stockplan
    pdir, nw = Path(places) / pid, Path(places).parent
    out = {str(p.relative_to(pdir)): p.read_bytes() for p in sorted(pdir.rglob("*")) if p.is_file() and B.built_name(str(p.relative_to(pdir)))}
    if (f := people_source(pid, places)).is_file():
        out["@people"] = f.read_bytes()
    if (nw / "sources/stock/places" / f"{pid}.json").is_file():
        out["@stock"] = json.dumps(stockplan.rows_read(pid, lambda t: table(places, t)), sort_keys=True).encode()
    if Path(places).name == "places" and (g := hearing_stock.gates(pid, Path(places).parents[1])):
        out["@scenes"] = json.dumps(g, sort_keys=True).encode()
    kits = nw / "sources/own/kit_statics"
    keys = {k.decode() for n, v in out.items() if n.endswith("refs.jsonl") for k in re.findall(rb"ArgoniaOwn\.esp:0[EF][0-9A-F]{4}", v)}
    if keys:
        rows = once(("kit", str(kits)), [stood(f) for f in kit_table.files(kits)], lambda: kit_table.read(kits))
        out["@pieces"] = json.dumps({k: rows[k] for k in sorted(keys) if k in rows}, sort_keys=True, indent=0).encode()
    return out


def own_lines(pid: str, places: Path) -> dict[str, bytes]:
    """The lines of the stock and people tables that are the place's, for making its files as they were again."""
    from tools.places.stock.plan import READS
    word, out = re.compile(rf'"{re.escape(pid)}[".]'), {}
    for t in READS:
        f = tables(places) / f"{t}.jsonl"
        if t == "lock_level" or not f.exists():
            continue
        lines = once(("lines", str(f)), stood(f), lambda f=f: f.read_text(encoding="utf-8").splitlines())
        out[f"db/{t}.jsonl"] = "\n".join(ln for ln in lines if word.search(ln)).encode()
    return out


# ---- the record -----------------------------------------------------------------------------------------------------

def record(pid: str, places: Path = PLACES) -> dict | None:
    f = records(places) / f"{pid}.json"
    return json.loads(f.read_text()) if f.exists() else None


def written(rec: dict) -> str:
    """A record's text: a line a part and a line a file, so two edits of different parts merge as lines."""
    def lines(d):
        return "{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(d.items())) + "\n }"
    return "{\n" + ",\n".join(f' {json.dumps(k)}: {lines(rec[k])}' for k in ("parts", "files", "beside")) + "\n}\n"


def whole_id(rec: dict) -> str:
    """One short name for all that is built of a place."""
    return hashlib.sha256(json.dumps(rec["parts"], sort_keys=True).encode()).hexdigest()[:16]


def save(pid: str, rec: dict, edit: dict, places: Path = PLACES) -> Path:
    f = records(places) / f"{pid}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(written(rec))
    tmp.replace(f)
    e = edits_file(pid, places)
    e.parent.mkdir(parents=True, exist_ok=True)
    with e.open("a") as h:
        h.write(json.dumps({"at": now(), **edit}, sort_keys=True) + "\n")
    return f


@contextmanager
def alone(pid: str):
    """One hand at a time on what is built of a place, whatever tree it works in."""
    store().mkdir(parents=True, exist_ok=True)
    with open(store() / f".{pid}.lock", "w") as h:
        fcntl.flock(h, fcntl.LOCK_EX)
        yield


def now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def accept(pid: str, plan: dict, problems: list, why: str, places: Path = PLACES, files: dict[str, bytes] | None = None,
           named: list[str] | None = None, like: dict | None = None, again: bool = False) -> dict:
    """The plan put into the store part by part and the place's record moved to it. The one writer of a record. `files`: what
    it was made from (else the place's files as they stand); `like`: the record whose files it is still made from."""
    was = record(pid, places)
    rows = flat({k: v for k, v in plan.items() if not k.startswith("_")})
    text = text_of({k: v for k, v in plan.items() if not k.startswith("_")})
    if text_of(whole(rows)) != text:
        raise SystemExit(f"built: {pid}'s plan does not come back whole from its parts: nothing recorded")
    parts = {k: put(dumped(v)) for k, v in split(rows).items()}
    files = own_files(pid, places) if files is None and like is None else files
    rec = {"parts": parts, **({k: like[k] for k in ("files", "beside")} if like else {
        "files": {k: put(v) for k, v in files.items()},
        "beside": {**{k: put(v) for k, v in own_lines(pid, places).items()}, "problems": put(json.dumps(list(problems)).encode())}})}
    if was != rec:
        old = (was or {}).get("parts") or {}
        save(pid, rec, {"why": why, "parts": sorted(named) if named else ["the whole place"], **({"again": True} if again else {}),
                        **({"made": sorted(k for k in parts if parts[k] != old.get(k)), "gone": sorted(old.keys() - parts.keys())} if was else {})}, places)
    return rec


def rows_of(rec: dict) -> dict:
    """A place's rows from its stored parts, each read against its digest."""
    fetch(rec["parts"].values())
    out = {}
    for d in rec["parts"].values():
        for path, name, i, r in json.loads(get(d)):
            out[path, name] = (i, r)
    return out


def plan_of(pid: str, places: Path = PLACES) -> dict | None:
    rec = record(pid, places)
    return whole(rows_of(rec)) if rec else None


def files_of(rec: dict) -> dict[str, bytes]:
    fetch(rec["files"].values())
    return {k: get(d) for k, d in rec["files"].items()}


def lay(pid: str, out: Path, places: Path = PLACES) -> Path:
    """The place's stored plan put where the tools read it (`<out>/shards/<place>/`), written only when it is not there as it
    is. Beside it what else was said of it: its problems, the cells it stands in."""
    from tools.places import build as B
    rec = record(pid, places)
    if rec is None:
        raise SystemExit(f"{pid} has never been made: python -m tools.places build {pid}")
    sh = Path(out) / "shards" / pid
    f, mark, me = sh / "plan.json", sh / "built.json", whole_id(rec)
    was = _read(mark) or {}
    if not (f.exists() and was.get("built") == me and file_sha(f) == was.get("plan")):
        plan = whole(rows_of(rec))
        text = text_of(plan)
        sh.mkdir(parents=True, exist_ok=True)
        mark.unlink(missing_ok=True)
        (sh / "trial.json").unlink(missing_ok=True)
        tmp = f.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_bytes(text)
        tmp.replace(f)
        B.atomic_json(sh / "world.json", {"cells": plan["world"]["asked"]})
        (sh / "problems.json").write_bytes(get(rec["beside"]["problems"]))
        mark.write_text(json.dumps({"built": me, "plan": sha(text)}))
    return f


def _read(f: Path):
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return None


# ---- files kept known by their size and time ------------------------------------------------------------------------

class Known:
    """The digest of a file, read once while its size and time stand."""

    def __init__(self):
        self.f = store() / "known.json"
        self.got, self.new = _read(self.f) or {}, False

    def __call__(self, p: Path) -> str:
        st = p.stat()
        was = self.got.get(str(p))
        if not was or was[:2] != [st.st_size, st.st_mtime_ns]:
            h = hashlib.sha256()
            with open(p, "rb") as q:
                for b in iter(lambda: q.read(1 << 20), b""):
                    h.update(b)
            was = self.got[str(p)] = [st.st_size, st.st_mtime_ns, h.hexdigest()]
            self.new = True
        return was[2]

    def keep(self) -> None:
        if self.new:
            self.f.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.f.with_suffix(f".{os.getpid()}")
            tmp.write_text(json.dumps(self.got))
            tmp.replace(self.f)


def file_sha(p: Path) -> str:
    k = Known()
    d = k(p)
    k.keep()
    return d


# ---- the kit models -------------------------------------------------------------------------------------------------

def derived() -> Path:
    from tools.places.kit_intake import DERIVED
    return DERIVED


def models_in(folder: str) -> dict[str, Path]:
    """The folder's models and pictures by their path in it."""
    d = derived() / folder
    return {str(p.relative_to(d)): p for sub in ("meshes", "textures") for p in sorted((d / sub).rglob("*"))
            if p.suffix.lower() in (".nif", ".dds", ".hkx", ".tri", ".egm")}


def model_folders(places: Path = PLACES) -> list[str]:
    """The derived folders the places' built pieces come from: each kit's, and the squares joined from them."""
    ns = {f.stem for f in (Path(places).parent / "sources/own/kit_statics").glob("*.json")}
    return sorted(f"argonia-{n}" for n in {*ns, "joined"} if (derived() / f"argonia-{n}" / "meshes").is_dir())


def model_record(folder: str, places: Path = PLACES) -> dict | None:
    return _read(model_records(places) / f"{folder}.json")


def accept_models(folder: str, why: str, places: Path = PLACES, only=None) -> list[str]:
    """The folder's models as they are on the disk become the built ones (`only`: those alone). Which changed."""
    known, was = Known(), model_record(folder, places)
    disk = models_in(folder)
    now_ = {k: known(disk[k]) for k in (disk if only is None else set(only) & disk.keys())}
    known.keep()
    old = (was or {}).get("models") or {}
    got = now_ if only is None else {**{k: v for k, v in old.items() if k not in set(only)}, **now_}
    moved = sorted(k for k in got.keys() | old.keys() if got.get(k) != old.get(k))
    if moved or was is None:
        f = model_records(places) / f"{folder}.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text('{"models": {\n' + ",\n".join(f" {json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(got.items())) + "\n}}\n")
        e = edits_file(folder, places)
        e.parent.mkdir(parents=True, exist_ok=True)
        with e.open("a") as h:
            h.write(json.dumps({"at": now(), "why": why, "models": len(moved)}, sort_keys=True) + "\n")
        with _taken().open("a") as h:          # the disk is every tree's: another tree's check knows this edit was one
            h.write("".join(f"{folder}/{k} {got.get(k)}\n" for k in moved))
    return moved


def _taken() -> Path:
    store().mkdir(parents=True, exist_ok=True)
    return store() / "models-taken.txt"


def send_models(places: Path = PLACES) -> int:
    """Each built model not yet in the bucket, sent once."""
    if offline():
        return 0
    f, known = store() / "sent-models.txt", Known()
    sent = set(f.read_text().split()) if f.exists() else set()
    new = {}
    for folder in model_folders(places):
        disk = models_in(folder)
        for k, d in ((model_record(folder, places) or {}).get("models") or {}).items():
            if d not in sent and k in disk and known(disk[k]) == d:
                new[d] = disk[k]
    known.keep()

    def one(x):
        r = subprocess.run(["aws", "s3", "cp", "--only-show-errors", str(x[1]), f"{BUCKET}/models/{x[0]}"], capture_output=True)
        return x[0] if r.returncode == 0 else None
    if len(new) > 200:       # a first record: one run for all
        import tempfile
        with tempfile.TemporaryDirectory(dir=store()) as t:
            for d, p in new.items():
                os.link(p, Path(t) / d)
            r = subprocess.run(["aws", "s3", "sync", "--only-show-errors", "--size-only", t, f"{BUCKET}/models"], capture_output=True)
        went = list(new) if r.returncode == 0 else []
    else:
        with ThreadPoolExecutor(8) as pool:
            went = [d for d in pool.map(one, new.items()) if d]
    if went:
        with f.open("a") as h:
            h.write("".join(f"{d}\n" for d in went))
    return len(went)


def fetch_models(folder: str, places: Path = PLACES) -> list[str]:
    """The folder's models that are gone from the disk or are not the built ones, put back from the bucket."""
    from tools.places.assets.resolve import to_write
    rec, known, back = model_record(folder, places), Known(), []
    for k, d in ((rec or {}).get("models") or {}).items():
        p = derived() / folder / k
        if p.exists() and known(p) == d:
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".part")
        if subprocess.run(["aws", "s3", "cp", "--only-show-errors", f"{BUCKET}/models/{d}", str(tmp)], capture_output=True).returncode == 0:
            to_write(derived())
            tmp.replace(p)
            back.append(k)
    known.keep()
    return back


# ---- what the files say that is not built yet -----------------------------------------------------------------------

def rows_in(text: bytes | None) -> list:
    return [json.loads(ln) for ln in (text or b"").decode("utf-8").splitlines() if ln.strip()]


def by_id(rows: list) -> dict[str, dict]:
    out: dict = {}
    for r in rows:
        k = str(r.get("id") or r.get("ref") or r.get("cell") or json.dumps(r, sort_keys=True))
        while k in out:
            k += "'"
        out[k] = r
    return out


GROUND = ("land.jsonl", "paths.jsonl", "paint.jsonl", "clear.jsonl")


def changes(was: dict[str, bytes], is_: dict[str, bytes]) -> list[tuple[str, str]]:
    """[(the part a changed row of the place's files belongs to, the row's id or the file)], from the files as they were and
    as they are."""
    out = []
    for f in sorted(was.keys() | is_.keys()):
        a, b = was.get(f), is_.get(f)
        if a == b:
            continue
        space = f.split("/")[1] if f.startswith("spaces/") and f.count("/") >= 2 else None
        if f in ("@pieces",):
            x, y = json.loads(a or b"{}"), json.loads(b or b"{}")
            out += [("piece", (y.get(k) or x[k])["kit"]) for k in sorted(x.keys() | y.keys()) if k in x and k in y and x[k] != y[k]]
        elif f == "@people":
            x, y = (by_id([{k: v for k, v in r.items() if k not in PROSE} for r in json.loads(t or b"{}").get("people") or []]) for t in (a, b))
            out += [(person_part(k), k) for k in sorted(x.keys() | y.keys()) if x.get(k) != y.get(k)]
        elif f in ("@stock", "@scenes"):
            out.append(("stock", "stock"))
        elif f.endswith(".jsonl"):
            x, y = by_id(rows_in(a)), by_id(rows_in(b))
            for k in sorted(x.keys() | y.keys()):
                if x.get(k) == y.get(k):
                    continue
                for r in {json.dumps(r, sort_keys=True): r for r in (x.get(k), y.get(k)) if r}.values():
                    if space == "exterior" and f.endswith("refs.jsonl"):
                        out.append((f"street:{r['layout']}" if r.get("layout") else "outside", k))
                    elif space:
                        out.append((f"room:{space}", k))
                    elif f == "people.jsonl":
                        out.append((person_part(k), k))
                    else:
                        out.append(("ground" if f in GROUND else f.removesuffix(".jsonl"), k))
        elif space:
            out.append((f"room:{space}", f))
        else:
            out.append(({"place.json": "place", "kit_blocks.json": "blocks"}.get(f, f.removesuffix(".json")), f))
    return list(dict.fromkeys(out))


def covered(named, part: str, row: str) -> bool:
    """Whether a named part or thing covers a changed row."""
    return part in named or row in named or part.split(":")[0] + ":*" in named or part == "blocks" \
        or part == "piece" and (f"piece:{row}" in named) or part.startswith("person:") and "people" in named \
        or part == "outside" and any(n.startswith("outside:") for n in named) or part == "ground" and any(n.startswith("ground:") for n in named)


def command(pid: str, ch: list[tuple[str, str]]) -> str:
    parts = sorted({p if p != "piece" else f"piece:{r}" for p, r in ch if p != "blocks"} or {"blocks"})
    return f"python -m tools.places built edit {pid} {' '.join(repr(p) if ' ' in p else p for p in parts)} --why \"<why>\""


def unbuilt(pid: str, places: Path = PLACES) -> list[tuple[str, str]]:
    """What the place's files say that no edit has made yet; nothing is read but the digests when there is none."""
    rec = record(pid, places)
    if rec is None:
        return []
    files = own_files(pid, places)
    now_ = {k: sha(v) for k, v in files.items()}
    off = [k for k in now_.keys() | rec["files"].keys() if now_.get(k) != rec["files"].get(k)]
    return changes({k: get(rec["files"][k]) for k in off if k in rec["files"]}, {k: files[k] for k in off if k in files}) if off else []


def behind(pdir: Path, shard: Path) -> list[str]:
    """Why the plan in `shard` is not of the place's files as they are: what they say is not built, or an edit was made since."""
    if (mark := _read(Path(shard) / "trial.json")) and mark.get("of") == trial_id(pdir.name, pdir.parent):
        return []            # a draft check's plan, with these very files made in it
    if ch := unbuilt(pdir.name, pdir.parent):
        return [f"{r} is not built" for _, r in ch]
    rec = record(pdir.name, pdir.parent)
    return [] if rec and (_read(Path(shard) / "built.json") or {}).get("built") == whole_id(rec) else ["it was edited since"]


def trial_id(pid: str, places: Path) -> str:
    """What a trial of the place's unbuilt change stands on: what is built, its files, and the code that makes it."""
    h = hashlib.sha256(pid.encode())
    for f in sorted(records(places).glob("*.json")):
        h.update(f"{f.name} {file_sha(f)}\n".encode())
    for k, v in sorted(own_files(pid, places).items()):
        h.update(f"{k} {sha(v)}\n".encode())
    for f in sorted([*(ROOT / "tools/places").rglob("*.py"), *(ROOT / "tools/navmesh").rglob("*.py")]):
        h.update(f"{f.relative_to(ROOT)} {file_sha(f)}\n".encode())
    return h.hexdigest()


def over(old: str, tree: str, base: str, places: Path = PLACES) -> list[str]:
    """A branch's edits made again over main's, after a rebase from `old` to `base` in which both changed what is built of one
    place, or main took a form id of the branch's: main's records stand, and the branch's own change is made in them.
    `tree`: the branch as it was checked. The places edited again."""
    root = Path(places).parents[1]

    def git(*a):
        return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True).stdout
    at = str(records(places).relative_to(root))
    own = {Path(f).stem for f in git("diff", "--name-only", old, tree, "--", at).split()}
    theirs = {Path(f).stem for f in git("diff", "--name-only", old, base, "--", at).split()}

    def shifted(pid):
        for f in (Path(places) / pid).glob("formids*.json"):
            was = json.loads(git("show", f"{tree}:{f.relative_to(root)}") or "{}")
            if any(was.get(k, v) != v for k, v in json.loads(f.read_text()).items()):
                return True
        return False
    if not own & theirs and not any(map(shifted, own)):
        return []
    from tools.places import build as B, built_edit
    mine = {}
    for pid in sorted(own):
        said = set(git("show", f"{base}:{edits_file(pid, places).relative_to(root)}").splitlines())
        mine[pid] = [json.loads(ln) for ln in edits_file(pid, places).read_text().splitlines() if ln not in said] if edits_file(pid, places).exists() else []
        f, text = records(places) / f"{pid}.json", git("show", f"{base}:{at}/{pid}.json")
        f.write_text(text) if text else f.unlink(missing_ok=True)
    done = []
    for pid, rows in mine.items():
        rows = [r for r in rows if not str(r["why"]).startswith("beside ")]
        why = rows[-1]["why"] if rows else "the branch's change"
        if record(pid, places) is None:
            rc = B.main([pid, "--places-dir", str(places), "--alone"])
        else:
            parts = sorted({p for p, _ in unbuilt(pid, places)})
            rc = built_edit.edit(pid, parts, why, places=places) if parts else 0
            for r in rows:
                rc = rc or (built_edit.edit(pid, r["parts"], r["why"], again=True, places=places) if r.get("again") else 0)
            if not parts and not any(r.get("again") for r in rows):
                continue
        if rc:
            raise SystemExit(f"built over: {pid}'s change could not be made over main's (above)")
        done.append(pid)
    return done


# ---- the check ------------------------------------------------------------------------------------------------------

def check(pids: list[str], places: Path = PLACES, outs: list[Path] = (), models: bool = True) -> list[str]:
    """What is not as its record says, each in a line with what cures it."""
    bad, known = [], Known()
    for pid in pids:
        rec = record(pid, places)
        if rec is None:
            bad.append(f"{pid}: never made: python -m tools.places build {pid}")
            continue
        for part, d in rec["parts"].items():
            f = blob(d)
            if not f.exists():
                bad.append(f"{pid}: {part} is not in the store: python -m tools.places built fetch {pid}")
            elif known(f) not in _sound(known, f, d):
                bad.append(f"{pid}: {part} was changed on the disk ({f}), no edit asked for it: move that file away, then "
                           f"python -m tools.places built fetch {pid}")
        for out in outs:
            f = Path(out) / "shards" / pid / "plan.json"
            mark = _read(f.parent / "built.json") or {}
            if f.exists() and mark.get("built") == whole_id(rec) and known(f) != mark.get("plan"):
                bad.append(f"{pid}: its plan in {f.parent} was changed by a hand or a tool, no edit asked for it: python -m tools.places build {pid} "
                           "lays the built one again")
        if ch := unbuilt(pid, places):
            bad.append(f"{pid}: its files say what is not built ({', '.join(f'{p} {r}' if r != p else p for p, r in ch[:4])}"
                       f"{f' and {len(ch) - 4} more' if len(ch) > 4 else ''}): {command(pid, ch)}")
    taken = set(_taken().read_text().splitlines()) if models and _taken().exists() else set()
    for folder in model_folders(places) if models else ():
        rec = model_record(folder, places)
        if rec is None:
            bad.append(f"{folder}: its models have no record: python -m tools.places built models {folder} --why \"<why>\"")
            continue
        disk = models_in(folder)
        off = [k for k, d in rec["models"].items() if k not in disk or known(disk[k]) != d]
        off = [k for k in off if f"{folder}/{k} {known(disk[k]) if k in disk else None}" not in taken]
        if off:
            bad.append(f"{folder}: {len(off)} models are not the built ones, {off[0]} the first: made again by an edit, "
                       f"python -m tools.places built models {folder} --why \"<why>\"; by nobody's order, python -m tools.places built fetch {folder}")
    known.keep()
    return bad


def _sound(known: Known, f: Path, d: str) -> set[str]:
    """The digest of the stored file (as it lies there, compressed) that is known to hold `d`: read whole once."""
    key = f"in:{d}"
    now_ = known(f)
    if known.got.get(key) != now_:
        try:
            if sha(zlib.decompress(f.read_bytes())) == d:
                known.got[key], known.new = now_, True
        except zlib.error:
            pass
    return {known.got.get(key)}


# ---- the command ----------------------------------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places built", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("check", "fetch", "changed", "parts", "edit", "models", "over"):
        p = sub.add_parser(name)
        p.add_argument("names", nargs="*" if name in ("check", "fetch") else "+")
        p.add_argument("--places-dir", type=Path, default=PLACES)
        if name in ("edit", "models"):
            p.add_argument("--why", required=True, help="what the change is for, in a sentence")
        if name == "edit":
            p.add_argument("--again", action="store_true", help="a walking mesh, a block or a joined square named, made again though nothing of it changed; any other part only on his ask, quoted in --why")
            p.add_argument("--changed", action="store_true", help="every part the place's files say something new of, each listed")
            p.add_argument("--keep-going", action="store_true", help="accept what planning finds wrong, each said")
    a = ap.parse_args(argv)
    from tools.places import build as B, variant
    places = a.places_dir
    if a.cmd == "check":
        t0 = time.time()
        pids = a.names or variant.game_places(places)
        bad = check(pids, places, [B.OUT], models=not a.names)
        print("\n".join(bad))
        print(f"built check: {len(pids)} places, {len(bad)} not as built, {time.time() - t0:.0f} s")
        return 1 if bad else 0
    if a.cmd == "edit":
        from tools.places import built_edit
        from tools.places.placing.asked import NOT_HIS, his_ask
        pid, *parts = a.names
        if a.again and (whole := [p for p in parts if p.split(":")[0] not in ("mesh", "block", "joined", "piece")] or not parts) and not his_ask(a.why):
            print(f"{pid}: {', '.join(whole) if parts else 'the place'}: {NOT_HIS}")
            return 1
        if a.changed:
            ch = unbuilt(pid, places)
            if parts or a.again or not ch:
                print(f"{pid}: --changed goes alone" if parts or a.again else f"{pid}: everything its files say is built")
                return 2 if parts or a.again else 0
            parts = sorted({p for p, _ in ch})
            print(f"{pid}: {', '.join(parts)}")
        elif not parts:
            ap.error("name the parts, or --changed")
        return built_edit.edit(pid, parts, a.why, again=a.again, places=places, keep_going=a.keep_going)
    if a.cmd == "over":
        print(" ".join(over(*a.names, places=places)))
        return 0
    if a.cmd == "models":
        for folder in a.names:
            print(f"{folder}: {len(accept_models(folder, a.why, places))} models taken as built")
        send_models(places)
        return 0
    if a.cmd == "fetch":
        rc = 0
        for n in a.names or variant.game_places(places) + model_folders(places):
            if n.startswith("argonia-"):
                print(f"{n}: {len(fetch_models(n, places))} models put back")
            elif rec := record(n, places):
                ok = fetch([*rec["parts"].values(), *rec["files"].values(), *rec["beside"].values()])
                print(f"{n}: {'every part is here' if ok else 'parts are lacking in the bucket too'}")
                rc |= not ok
        return int(rc)
    pid = a.names[0]
    if a.cmd == "changed":
        ch = unbuilt(pid, places)
        print("\n".join(f"{p}\t{r}" for p, r in ch) or f"{pid}: everything its files say is built")
        if ch:
            print(command(pid, ch))
        return 1 if ch else 0
    rec = record(pid, places) or {"parts": {}}
    print("\n".join(sorted(rec["parts"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
