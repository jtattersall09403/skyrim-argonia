"""tools/places/check.py main: several places in one call share one load (stubbed here: no world is read)."""
import pytest

from tools.places import check as C


def run(monkeypatch, argv, fails=(), boom=()):
    seen, shareds = [], []

    def one(a, pid, shared):
        seen.append(pid)
        shareds.append(shared)
        if pid in boom:
            raise RuntimeError("x")
        return 1 if pid in fails else 0
    monkeypatch.setattr(C, "check_one", one)
    return C.main(argv), seen, shareds


def test_one_place_exit_zero(monkeypatch):
    rc, seen, _ = run(monkeypatch, ["a"])
    assert (rc, seen) == (0, ["a"])


def test_several_share_one_dict(monkeypatch):
    rc, seen, sh = run(monkeypatch, ["a", "b", "c"])
    assert rc == 0 and seen == ["a", "b", "c"] and sh[0] is sh[1] is sh[2]


def test_stops_at_first_failure(monkeypatch):
    rc, seen, _ = run(monkeypatch, ["a", "b", "c"], fails={"b"})
    assert rc == 1 and seen == ["a", "b"]


def test_keep_going_runs_all_and_fails(monkeypatch):
    rc, seen, _ = run(monkeypatch, ["a", "b", "c", "--keep-going"], fails={"a"})
    assert rc == 1 and seen == ["a", "b", "c"]


def test_error_in_one_of_several_counts_as_failure(monkeypatch):
    rc, seen, _ = run(monkeypatch, ["a", "b", "--keep-going"], boom={"a"})
    assert rc == 1 and seen == ["a", "b"]


def test_one_place_error_raises(monkeypatch):
    with pytest.raises(RuntimeError):
        run(monkeypatch, ["a"], boom={"a"})


def _nav(fk, space, cell):
    n = C.Nav.__new__(C.Nav)
    n.fk, n.space, n.cell = fk, space, cell
    return n


def test_shared_navs_give_each_place_what_a_one_place_call_gives(monkeypatch, tmp_path):
    """Place B's room and exterior mesh are in the shared plugin: each place sees only its own, whatever ran before."""
    def plugin():
        return {"a1": _nav("a1", "exterior", (0, 0)), "ar": _nav("ar", "roomA", (0, 0)),
                "b1": _nav("b1", "exterior", (9, 9)), "br": _nav("br", "roomB", (9, 9))}
    plans = {"A": {"navmesh": {"navm": [{"cell": [0, 0]}]}, "interiors": [{"fk": "roomA"}]},
             "B": {"navmesh": {"navm": [{"cell": [9, 9]}]}, "interiors": [{"fk": "roomB"}]}}

    def view(pid, own):
        navs = C.load_navs(tmp_path, {}, plans[pid], own)
        return {k: (n.space, n.cell, getattr(n, "world", False)) for k, n in navs.items()}
    monkeypatch.setattr(C, "plugin_navs", lambda esp: plugin())
    alone = {p: view(p, None) for p in plans}
    shared = plugin()
    for first, second in (("A", "B"), ("B", "A")):
        for p in (first, second):
            assert view(p, shared) == alone[p]
    assert set(alone["A"]) == {"a1", "ar"} and set(alone["B"]) == {"b1", "br"}


def test_load_navs_copies_shared_plugin_navs(monkeypatch, tmp_path):
    n = C.Nav.__new__(C.Nav)
    n.fk, n.space, n.cell = "f", "exterior", (0, 0)
    a = C.load_navs(tmp_path, {}, None, {"f": n})
    a["f"].space = "changed"
    assert n.space == "exterior"


def test_list_prints_the_checks_and_needs_no_place(capsys):
    assert C.main(["--list"]) == 0
    assert capsys.readouterr().out.split() == list(C.CHECKS)


def test_only_names_are_validated(capsys):
    assert C.main(["a", "--only", "streets,nope"]) == 2
    assert "nope" in capsys.readouterr().err


def test_only_runs_those_checks_and_writes_nothing(monkeypatch, tmp_path, capsys):
    ran = []
    monkeypatch.setattr(C, "CHECKS", {"streets": lambda c: ran.append("streets") or [], "land": lambda c: ran.append("land") or ["x"],
                                      "seat": lambda c: ran.append("seat") or []})
    monkeypatch.setattr(C, "_plan_stands", lambda a: True)
    monkeypatch.setattr(C, "load", lambda pid, out, shared: {})
    monkeypatch.setattr(C, "accepted_checks", lambda ctx: [])
    rc = C.main(["fen", "--only", "streets,land", "--out", str(tmp_path), "--places-dir", str(tmp_path)])
    out = capsys.readouterr().out
    assert rc == 1 and ran == ["streets", "land"]
    assert "ok   streets" in out and "FAIL land (1)" in out and "not stamped" in out
    assert list(tmp_path.iterdir()) == []          # no check.json, no stamp
