"""What a run that furnishes or dresses may change: the rooms and streets it was asked for, and no other.

    furnished(place)                  -> the rooms that are furnished: a list was placed in each
    dressed(place)                    -> the streets and spaces that are dressed
    alone(place, rooms, spaces, ids)  a with-block: whatever the tools inside it write of another room or street is put back as it was; with `ids`, of
                                      every other thing of those rooms and streets too
    things()                          the rows of a list this run is an edit of (`--things`): only they are placed, taken out or placed anew
    his_ask(why)                      whether words quote what he asked for: only then is a whole room, street or place gone over again
    guarded(argv)                     a with-block for any command: what it writes of a built place past the things, rooms and streets its call says is put back

A room or street once furnished stays so. A change of the placing code, of a list or of a record elsewhere reaches the ones never furnished
and those asked for by name. Several of the tools a run goes on to (lamps, beds, stock, plants at the walls) read the whole place, so what
they wrote outside what was asked is put back here, once, for all of them.
"""
from __future__ import annotations

import contextlib
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
THINGS, ALONE = "ARGONIA_THINGS", "ARGONIA_ALONE"


def _rows(f: Path) -> list:
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []


def _laid(f: Path) -> set:
    return {json.loads(x).get("layout") for x in f.read_text().splitlines() if '"layout"' in x} - {None} if f.exists() else set()


def furnished(place: str, root: Path = ROOT) -> set:
    return {f.parent.name for f in (root / "newworld/places" / place / "spaces").glob("*/refs.jsonl") if f.parent.name != "exterior" and _laid(f)}


def dressed(place: str, root: Path = ROOT) -> set:
    return _laid(root / "newworld/places" / place / "spaces/exterior/refs.jsonl")


def things() -> set:
    """The rows of a list this run is an edit of, none when it is no edit (`placing rooms|carried|streets ... --things a,b` says them)."""
    return {w.strip() for w in os.environ.get(THINGS, "").split(",") if w.strip()}


def his_ask(why: str | None) -> bool:
    """Whether the words quote his ask: three words or more between quotation marks."""
    return any(len(q.split()) >= 3 for q in re.findall(r"[\"\u201c]([^\"\u201c\u201d]+)[\"\u201d]", why or ""))


NOT_HIS = ("made again whole only when he asked for that very thing: quote his words in it, '... \"<his words>\" ...'. A thing is changed by itself: "
           "`thing <place> move|remove|add`, or `--things` with the rows of the list that changed")


def takes_whole(named: list, stand, why: str | None, first=()) -> list:
    """Those of the rooms or streets asked for by name that this call may not go over again whole: each stands furnished, was not begun by the call
    itself (`first`), and nothing of his is quoted."""
    return [] if things() or his_ask(why) else [n for n in named if n in stand and n not in first]


def laid(base: Path, names) -> set:
    """The ids of what the last run of these rooms or streets put down or took out, from the strokes each left."""
    got: set = set()
    for n in names:
        f = base / n / "ops.json"
        for o in json.loads(f.read_text()) if f.exists() else []:
            got.add(o["id"] if o["op"] != "ref.add" else o["ref"]["id"])
    return got


def built(place: str, root: Path = ROOT) -> bool:
    return (root / "newworld/built/places" / f"{place}.json").exists()


def only(was: list, now: list, ours, key=lambda r: r["id"]) -> list:
    """The rows now, less every change of a row that is not `ours(row)`: one changed or taken out stands as it was, one new goes."""
    new, old, out = {key(r): r for r in now}, {key(r) for r in was}, []
    for r in was:
        q = new.get(key(r))
        if ours(r):
            out += [q] if q is not None else []
        else:
            out.append(r)
    return out + [r for r in now if key(r) not in old and ours(r)]


def _stock(was: dict, now: dict, rooms: set, ids: set, within: set = frozenset()) -> dict:
    """The place's stock now, its containers and loose things in rooms and streets nobody asked for as they were."""
    def ours(r):
        return r.get("space") in rooms or (r.get("ref") or r.get("id")) in (ids if r.get("space") == "exterior" else within)

    def named(rows):        # each row by the thing it is of; two of one thing by their order
        n: dict = {}
        out = []
        for r in rows:
            k = str(r.get("ref") or r.get("id"))
            n[k] = n.get(k, 0) + 1
            out.append(({"id": f"{k}#{n[k]}"}, r))
        return [dict(i, row=r) for i, r in out]
    for k in ("containers", "loose"):
        if was.get(k) != now.get(k):
            now[k] = [q["row"] for q in only(named(was.get(k) or []), named(now.get(k) or []), lambda q: ours(q["row"]))]
    return now


def _read(said: bytes) -> list:
    return [json.loads(x) for x in said.decode().splitlines() if x.strip()]


@contextlib.contextmanager
def alone(place: str, rooms, spaces=(), root: Path = ROOT, ids=None):
    """`ids()`: the ids of the things an edit was of, asked when the block ends; each one's light goes with it."""
    rooms, spaces = set(rooms), set(spaces)
    base, stock = root / "newworld/places" / place, root / "newworld/sources/stock/places" / f"{place}.json"
    inside = {f: f.read_bytes() for d in base.glob("spaces/*") if d.name != "exterior" and (ids or d.name not in rooms) for f in d.glob("*") if f.is_file()}
    out, paint = base / "spaces/exterior/refs.jsonl", base / "paint.jsonl"
    whole = {f: f.read_bytes() for f in (out, paint, stock) if f.exists()}
    held = os.environ.get(ALONE)
    os.environ[ALONE] = "1"
    try:
        yield
    finally:
        os.environ.pop(ALONE) if held is None else os.environ.update({ALONE: held})
        from tools.places.hands import write_rows
        named = {str(i).split(".")[-1] for i in ids()} if ids else None

        def mine(i) -> bool:
            i = str(i).split(".")[-1]
            return named is None or i in named or i.endswith("L") and i[:-1] in named

        def level(f, was, now, ours, key):
            if (want := only(was, now, ours, key)) == now:
                return
            if want == was:
                f.write_bytes(inside.get(f) or whole[f])
                return
            if f == paint:          # a new row may have been given the number of one put back
                from tools.places.paint import next_id
                took: set = set()
                for n, r in enumerate(want):
                    if r["id"] in took:
                        want[n] = r = dict(r, id=next_id(want))
                    took.add(r["id"])
            write_rows(f, want)
        for f, said in inside.items():
            if f.exists() and f.read_bytes() == said:
                continue
            if f.parent.name in rooms and f.name == "refs.jsonl" and f.exists():
                level(f, _read(said), _rows(f), lambda r: mine(r["id"]), lambda r: r["id"])
            else:
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(said)

        def moved(f):
            return f in whole and f.read_bytes() != whole[f]
        there = [*_read(whole.get(out, b"")), *_rows(out)]
        street = {r["id"] for r in there if r.get("layout") in spaces and mine(r["id"])}
        for f, ours, key in ((out, lambda r: r["id"] in street, lambda r: r["id"]),
                             (paint, lambda r: r.get("under") in street, lambda r: (r["under"], r.get("part")) if r.get("under") else r["id"])):
            if moved(f):
                level(f, _read(whole[f]), _rows(f), ours, key)
        if moved(stock):
            text = stock.read_text()
            within = {r["id"] for f, said in inside.items() if f.parent.name in rooms and f.name == "refs.jsonl" for r in [*_read(said), *_rows(f)] if mine(r["id"])} if ids else set()
            want = _stock(json.loads(whole[stock]), json.loads(text), set() if ids else rooms, street, within)
            if want == json.loads(whole[stock]):
                stock.write_bytes(whole[stock])
            elif want != json.loads(text):
                stock.write_text(json.dumps(want, ensure_ascii=False, indent=1) + "\n")


# ---- any command over a built place ------------------------------------------------------------------------------------------------------------

FILES = ("clear", "land", "paths", "people", "quests", "walk", "paint")
ITS_OWN = {"thing", "look", "studio", "built", "built-first", "edits", "interiors", "furnish", "finish", "finalise", "notes", "notes-batch", "lessons-now", "kit-intake",
           "rehouse", "build", "verify", "check", "handover", "units", "timelog"}         # each writes by the thing already, or only what a hand of his did


def _files_of(place: str, root: Path) -> dict:
    base = root / "newworld/places" / place
    return {f: f.read_bytes() for f in [*base.glob("spaces/*/refs.jsonl"), *(base / f"{k}.jsonl" for k in FILES)] if f.exists()}


@contextlib.contextmanager
def guarded(argv: list, root: Path = ROOT):
    """A command over a built place writes of the things, rooms, streets and people its call says, and of nothing else: each other row it changed, added
    or took out is put back and told, and the call fails. `--asked "<his words>"` in the call, which quotes his ask, lets it go over the whole."""
    words = {w.strip() for a in argv[1:] for w in str(a).split(",") if w.strip()}
    places = [] if not argv or argv[0].replace("_", "-") in ITS_OWN or os.environ.get(ALONE) or {"-h", "--help"} & set(argv) else [w for w in words if built(w, root)]
    was = {p: _files_of(p, root) for p in places}
    yield
    if any(his_ask(a) for a in argv[1:]):
        return
    off: dict = {}
    for place, files in was.items():
        named = {w.split(".")[-1] for w in words} - {place}

        def ours(r) -> bool:
            said = {r.get(k) for k in ("id", "ref", "under", "for", "layout", "src")} | {(r.get("seat") or {}).get("on")}
            return any(str(s) in words or str(s).split(".")[-1].removesuffix("L") in named for s in said if s)
        for f in {*files, *_files_of(place, root)}:
            said = files.get(f, b"")
            if f.exists() and f.read_bytes() == said or f.parent.name in words:
                continue
            key = (lambda r: (r["base"], *r["pos"])) if f.name == "clear.jsonl" else (lambda r: tuple(r["cell"])) if f.name == "land.jsonl" else lambda r: r["id"]
            a, b = _read(said), _rows(f)
            want = only(a, b, ours, key)
            if {key(r): r for r in want} == {key(r): r for r in b}:      # a new row stands where the file's order puts it, not last
                continue
            old, new = {key(r): r for r in a}, {key(r): r for r in b}
            off.setdefault(place, []).extend(f"{f.parent.name + '/' if f.name == 'refs.jsonl' else ''}{f.stem}: {k}" for k in old.keys() | new.keys() if old.get(k) != new.get(k) and not ours(old.get(k) or new[k]))
            if want == a:
                f.write_bytes(said) if f in files else f.unlink()
            else:
                from tools.places.hands import write_rows
                write_rows(f, want)
    if off:
        for place, rows in off.items():
            print(f"{place} is built and stays as it is: {len(rows)} things this call did not say are put back as they were: {'; '.join(map(str, rows[:6]))}{' ...' if len(rows) > 6 else ''}. "
                  f"Say the things, or the rooms or streets, that are to be changed; the whole of it is {NOT_HIS}")
        raise SystemExit(1)
