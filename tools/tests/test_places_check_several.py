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


def test_load_navs_copies_shared_plugin_navs(monkeypatch, tmp_path):
    n = C.Nav.__new__(C.Nav)
    n.fk, n.space, n.cell = "f", "exterior", (0, 0)
    a = C.load_navs(tmp_path, {}, None, {"f": n})
    a["f"].space = "changed"
    assert n.space == "exterior"
