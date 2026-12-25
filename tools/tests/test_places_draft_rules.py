"""The draft check rule by rule (tools/places/draft/check.py over rulerows.py): each rule a kept row of its own, read again
only for what it read or ran, over inputs made once a run by the first rule that asks. On a made-up place."""
import functools
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import places_fixture as F  # noqa: E402

from tools.places.draft import check, io, lights, rowcache, rulerows, run  # noqa: E402

WAS: dict = {}         # the place's files as drafted
LIVE = {n for n, r in rulerows.RULES.items() if r.live}


@pytest.fixture(scope="module")
def drafted(tmp_path_factory):
    root = F.build(tmp_path_factory.mktemp("rules"))
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(io, "CATALOGUE", F.catalogue(root))
        mp.setattr(io, "_stations", None)
        mp.setattr(lights, "_lights", None)
        run.draft("fx", root / "bundles", root / "places", record=(F.RECORD, F.GIVES))
        yield root


@pytest.fixture
def place(drafted, monkeypatch):
    """The made-up place as drafted, its rules kept in one store for all the tests here; called, it gives (the findings,
    the rules read, the inputs made)."""
    root, pdir = drafted, drafted / "places" / "fx"
    WAS.update({} if WAS else {f: f.read_bytes() for f in pdir.rglob("*") if f.is_file()})
    for f in [f for f in pdir.rglob("*") if f.is_file()]:
        f.write_bytes(WAS[f]) if f in WAS else f.unlink()
    for k in ("ARGONIA_DRAFT_ROWS", "ARGONIA_BUNDLE_PARSED", "ARGONIA_DRAFT_PIECES", "ARGONIA_GLAZE_STORE", "ARGONIA_CACHE"):
        monkeypatch.setenv(k, str(root.parent / "state" / k))
    for k in ("ARGONIA_DRAFT_NOCACHE", "ARGONIA_ROWCACHE_VERIFY"):
        monkeypatch.delenv(k, raising=False)
    own = rowcache._volatile
    monkeypatch.setattr(rowcache, "_volatile", lambda p: own(p) and not p.startswith(f"{root}/"))
    monkeypatch.setattr(check, "cacheable", lambda *_a: True)
    of = check.rules_of

    def once():
        seen = []
        monkeypatch.setattr(check, "rules_of", lambda *a, **k: seen.append(of(*a, **k)) or seen[-1])
        bad = check._read_only(lambda: check.check("fx", root / "bundles", root / "places", gives=F.GIVES))
        monkeypatch.setattr(check, "rules_of", of)
        return bad, set(seen[0].ran), set(seen[0].inputs.made)

    def edit(name, change):
        f = root / "places" / "fx" / name
        rows = [json.loads(x) for x in f.read_text().splitlines()]
        change(rows)
        f.write_text("".join(json.dumps(r) + "\n" for r in rows))
    once.edit, once.root = edit, root
    return once


def fresh(place, monkeypatch) -> list[str]:
    """The findings with nothing kept and every rule given inputs of its own run."""
    with monkeypatch.context() as mp:
        mp.setenv("ARGONIA_DRAFT_NOCACHE", "1")
        return place()[0]


EXT = "spaces/exterior/refs.jsonl"


def test_each_change_reads_only_the_rules_that_read_it(place, monkeypatch):
    first, ran, _ = place()
    assert ran | LIVE == ran and first == fresh(place, monkeypatch) and first
    # nothing changed: no rule but the ones that ask git or the player's plugins, and no input made at all
    again, ran, made = place()
    assert again == first and ran == LIVE and not made
    # a word of one person's: only what reads the people
    place.edit("people.jsonl", lambda rows: rows[0].update(name=f"{rows[0].get('name')} "))
    bad, ran, _ = place()
    assert bad == fresh(place, monkeypatch)
    assert {"services and beds", "stalls"} <= ran
    assert not ran & {"doors read", "floating", "units", "seat", "lights", "signs fixed", "clear", "land", "beds", "evening rooms", "outdoors built"}
    # a plant moved: what reads the outdoors, never the doors, the rooms or the people alone
    place.edit(EXT, lambda rows: next(r for r in rows if r["kind"] == "plant")["pos"].__setitem__(0, 40100.0))
    bad, ran, _ = place()
    assert bad == fresh(place, monkeypatch)
    assert {"floating", "seat", "outdoors built"} <= ran
    assert not ran & {"doors read", "plants' places at doors", "source refs", "land", "services and beds", "voices", "quest bodies"}
    # a door moved: the doors again
    place.edit(EXT, lambda rows: next(r for r in rows if r["kind"] == "door")["pos"].__setitem__(0, 40100.0))
    bad, ran, _ = place()
    assert bad == fresh(place, monkeypatch) and "doors read" in ran
    # an accepted or owed file that was not there before is asked for by its name alone: every rule asks again
    (place.root / "places" / "fx" / "fires_owed.jsonl").write_text("")
    assert "fires" in place()[1]


def test_a_check_with_faults_says_them_in_the_order_the_rules_are_written(place):
    def spoil(rows):
        rows[0]["pos"][2] += 900
        next(r for r in rows if r["kind"] == "door")["door"].pop("arrival", None)
    place.edit(EXT, spoil)
    (place.root / "places/fx/land.jsonl").write_text(json.dumps({"cell": [10, 0], "verts": [[4, 30, 400.0]], "why": "t"}) + "\n")
    bad = place()[0]
    at = [next(i for i, b in enumerate(bad) if w in b) for w in ("not seated", "(bound ", "waterline", "has no arrival point")]
    assert at == sorted(at) and place()[0] == bad
    assert check.summary["patch_cells"] == 1 and "streets" in check.summary      # measures come from kept rows too


def test_only_reads_the_same_rows(place, monkeypatch):
    place()
    seen = []
    of = check.rules_of
    monkeypatch.setattr(check, "rules_of", lambda *a, **k: seen.append(of(*a, **k)) or seen[-1])
    monkeypatch.setattr(rowcache, "_valid", lambda _e: True)
    got = check.scoped("fx", {"seat", "floating", "lights", "signs", "kits", "blocks", "promises", "doors", "serves"},
                       place.root / "bundles", place.root / "places")
    assert isinstance(got, list) and not set(seen[0].ran) and not seen[0].inputs.made


def test_a_plant_where_it_matters_to_a_door_reads_the_doors_again(place):
    """Over a door that lies flat, and one whose own name says it is a door's leaf."""
    def flat(rows):
        d = next(r for r in rows if r["kind"] == "door")
        d["rot"] = [1.5707963, 0, 0]
        next(r for r in rows if r["kind"] == "plant")["pos"][:2] = [d["pos"][0] + 100, d["pos"][1]]
    place.edit(EXT, flat)
    place()
    place.edit(EXT, lambda rows: next(r for r in rows if r["kind"] == "plant")["pos"].__setitem__(0, 39900.0))
    assert "doors read" in place()[1]


def test_no_rule_changes_what_the_rules_share(place):
    """A rule that wrote into a shared input would be missed by the next one where its own row stands."""
    from tools.places.check_reads import digest
    R = check.rules_of("fx", place.root / "bundles", place.root / "places", F.GIVES)
    names = ("place", "refs", "bases", "land", "ledger", "paths", "folk", "world", "built", "all_bases")
    was = {n: digest(getattr(R.inputs, n)) for n in names}
    for part in ("place", "promises", "people"):
        R.part(part)
    assert was == {n: digest(getattr(R.inputs, n)) for n in names}


# ---- what a row stands on when another read it first -------------------------------------------------------------------
_TABLE: dict = {}
AT = [None]


def _tabled():
    if "v" not in _TABLE:
        _TABLE["v"] = AT[0].read_text()
    return _TABLE["v"]


@functools.lru_cache(maxsize=None)
def _cached_read():
    return AT[0].read_text()


def _plain_read():
    return AT[0].read_text()


READ = [None]


def _first(_C):
    return [READ[0]()]


def _second(_C):
    return [READ[0]()]


def _told(_C):
    return READ[0]()


def _asks(C):
    return [C.told]


def _apart(_C):
    return ["nothing read"]


def _takes(_C, first):
    return [f"took {len(first[0])}"]


@pytest.mark.parametrize("read", ["_tabled", "_cached_read", "_plain_read"])
def test_a_file_read_behind_a_table_by_one_rule_counts_for_the_next(place, tmp_path, monkeypatch, read):
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    AT[0], READ[0] = place.root / "places" / "fx" / "told.txt", globals()[read]
    AT[0].write_text("one")
    monkeypatch.setattr(rulerows, "RULES", {})
    monkeypatch.setitem(rulerows.MAKERS, "told", _told)
    for name, fn in (("first", _first), ("second", _second), ("shared", _asks), ("shared again", _asks), ("apart", _apart)):
        rulerows.rule(name)(fn)
    rulerows.rule("takes", takes=("first",))(_takes)

    def go():
        _TABLE.clear()
        _cached_read.cache_clear()
        R = check.rules_of("fx", place.root / "bundles", place.root / "places", F.GIVES)
        return R.part("place")[0], R.ran
    assert go()[1] == ["first", "second", "shared", "shared again", "apart", "takes"]
    assert go()[1] == []
    AT[0].write_text("two")
    bad, ran = go()
    assert bad == ["two", "two", "two", "two", "nothing read", "took 3"]
    assert ran == ["first", "second", "shared", "shared again", "takes"]
    AT[0].write_text("one ")
    AT[0].write_text("one")          # back as it was: every row kept for it stands
    assert go() == (["one", "one", "one", "one", "nothing read", "took 3"], [])


def test_the_worlds_database_counts_by_its_tables(tmp_path):
    from tools.argonia_world import db
    for p in (tmp_path / db.SCHEMA, tmp_path / db.DB_DIR / "place.jsonl"):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("")
    assert [Path(p).name for p in rulerows._tables(f"file:{tmp_path / db.OUT}?mode=ro")] == [Path(db.SCHEMA).name, "place.jsonl"]
    assert rulerows._tables(":memory:") == []


def test_where_a_plant_counts_for_a_door(monkeypatch, tmp_path):
    """The seat of a carried building's door, a door that lies flat, and a plant named a door's leaf; nowhere else."""
    from types import SimpleNamespace

    from tools.places.draft import doors
    at = {"rot": [0, 0, 0], "scale": 2.0}
    refs = [{"id": "h", "src": "S1", "base": "house", "kind": "building", "pos": [1000, 0, 0], **at},
            {"id": "own", "base": "house", "kind": "building", "pos": [9000, 0, 0], **at},
            {"id": "hatch", "base": "hatch", "kind": "door", "pos": [5000, 0, 0], **at},
            {"id": "door", "base": "door", "kind": "door", "pos": [7000, 0, 0], **at},
            {"id": "ivy", "base": "ivy", "kind": "plant", "pos": [0, 0, 0], **at}, {"id": "fern", "base": "fern", "kind": "plant", "pos": [0, 0, 0], **at}]
    bases = {"house": {"edid": "House"}, "hatch": {"bounds": [[-50, -50, 0], [50, 50, 5]]}, "door": {"bounds": [[-50, -5, 0], [50, 5, 200]]},
             "ivy": {"edid": "IvyDoorCurtain"}, "fern": {"edid": "Fern"}}
    monkeypatch.setattr(doors, "place_inputs", lambda *_a: (refs, bases, None))
    monkeypatch.setattr(doors, "with_catalogue", lambda _r, b: b)
    monkeypatch.setattr(doors, "maker_placements", lambda _b: {"m": [{"frame": "S1", "rel": [100, 10, 0]}]})
    C = SimpleNamespace(place_id="p", places=tmp_path, bundles=tmp_path, pdir=tmp_path)
    got = check._plant_places(C, "")
    assert got == {"spots": [[1200.0, 20.0, 5.0], [5000.0, 0.0, check.HATCH_OVER]], "leaves": ["ivy"]}

    def key(plants):
        f = tmp_path / EXT
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("".join(json.dumps({"id": "x", "kind": "plant", "base": b, "pos": [*p, 0]}) + "\n" for b, p in plants))
        return check._plants_at_doors(C, got)
    none = key([])
    assert key([("fern", (0, 0))]) == key([("fern", (1300, 20))]) == none
    assert len({none, key([("fern", (1201, 20))]), key([("fern", (5100, 90))]), key([("ivy", (0, 0))])}) == 4


def test_the_row_cache_tries_the_interpreter_before_any_row_is_recorded(monkeypatch):
    """Tried first inside a row, it could say that code which ran never had, and leave that code out of the row's key."""
    tried = []
    monkeypatch.setattr(rulerows, "_watched", [False])
    monkeypatch.setattr(rulerows.sys, "addaudithook", lambda _h: None)
    monkeypatch.setattr(rowcache, "_tells", lambda: tried.append(len(rowcache._runs)))
    rulerows.watch()
    rulerows.watch()
    assert tried == [0]
