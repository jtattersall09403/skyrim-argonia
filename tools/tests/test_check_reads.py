"""The place checks' recorded reads (tools/places/check_reads.py): a check runs again exactly when something it read
moved."""
import copy

from tools.places import check_reads as CR


def _ctx(tmp_path):
    f = tmp_path / "rows.jsonl"
    f.write_text("a\n")
    return {"plan": {"refs": [{"id": "r1", "pos": [0, 0, 0]}], "people": {"actors": []}},
            "dump": {"refs": [{"fk": "1"}], "npcs": [{"fk": "n"}]}, "place_dir": tmp_path, "file": f}


def checks():
    def refs(ctx):
        return [r["id"] for r in ctx["plan"]["refs"]]

    def people(ctx):
        return list(ctx["plan"]["people"]["actors"]) + [n["fk"] for n in ctx["dump"]["npcs"]]

    def reader(ctx):
        return [ctx["file"].read_text()]

    def maker(ctx):
        ctx["made"] = len(ctx["dump"]["refs"])
        return []

    def taker(ctx):
        return [str(ctx["made"])]
    return {"refs": refs, "people": people, "reader": reader, "maker": maker, "taker": taker}


def recorded(ctx):
    rec = CR.Recorder()
    w = rec.wrap(ctx)
    for n, fn in checks().items():
        rec.run(n, fn, w)
    return CR.stamp(rec, w)


def test_an_unrelated_change_reruns_nothing(tmp_path):
    ctx = _ctx(tmp_path)
    reads = recorded(ctx)
    ctx2 = copy.deepcopy(ctx)
    ctx2["plan"]["land"] = [1]                 # a part no check read
    ctx2["dump"]["factions"] = [{"fk": "f"}]
    assert CR.moved(reads, ctx2, list(checks())) == {}


def test_a_read_part_reruns_exactly_its_checks(tmp_path):
    ctx = _ctx(tmp_path)
    reads = recorded(ctx)
    ctx2 = copy.deepcopy(ctx)
    ctx2["plan"]["refs"][0]["pos"] = [1, 0, 0]
    assert set(CR.moved(reads, ctx2, list(checks()))) == {"refs"}
    ctx3 = copy.deepcopy(ctx)
    ctx3["dump"]["npcs"].append({"fk": "m"})
    assert set(CR.moved(reads, ctx3, list(checks()))) == {"people"}


def test_a_file_read_reruns_its_reader(tmp_path, monkeypatch):
    monkeypatch.setattr(CR, "volatile", lambda p: False)   # the test's files lie in the temporary folder
    ctx = _ctx(tmp_path)
    reads = recorded(ctx)
    assert any(t.endswith("rows.jsonl") for t in reads["reader"]["files"])
    ctx["file"].write_text("b\n")
    assert set(CR.moved(reads, ctx, list(checks()))) == {"reader"}


def test_a_made_value_ties_its_reader_to_its_maker(tmp_path):
    ctx = _ctx(tmp_path)
    reads = recorded(ctx)
    assert reads["taker"]["made_by"] == ["maker"]
    ctx2 = copy.deepcopy(ctx)
    ctx2["dump"]["refs"].append({"fk": "2"})
    assert set(CR.moved(reads, ctx2, list(checks()))) == {"maker", "taker"}


def test_a_lazy_cache_on_a_value_is_no_change(tmp_path):
    class Mesh:
        def __init__(self):
            self.verts = [1, 2]
    a = CR.digest({"m": Mesh()})
    m = Mesh()
    m._g = "made at the first lookup"
    assert CR.digest({"m": m}) == a


def test_the_admissions_and_the_machines_files_are_no_read():
    assert CR.volatile("/proc/1/statm") and CR.volatile(CR.HOME + "/.argonia/locks/heavy/running/x")
    assert not CR.volatile(str(CR.ROOT / "newworld" / "places" / "helstrom" / "place.json"))


def test_no_check_to_rerun_runs_none(monkeypatch):
    """A narrow check with nothing moved ran every check (`names or CHECKS`): outpost 3.8 CPU s now, not 20."""
    from tools.places import check as C
    ran = []
    monkeypatch.setattr(C, "CHECKS", {"a": lambda ctx: ran.append("a") or [], "b": lambda ctx: ran.append("b") or []})
    monkeypatch.setattr(C, "accepted_checks", lambda ctx: {})
    C.run({}, [])
    assert ran == []
    C.run({}, None)
    assert ran == ["a", "b"]
