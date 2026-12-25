"""A place's whole draft check at a landing blocks on what the branch changed; what the merge base has too is main's
(2026-12-25: Ysan took in two cells and was asked for 37 findings, all but a few on main already)."""
import json
import subprocess

import pytest

from tools.places import lanecheck as L
from tools.places.draft import whole as W


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "STATE", tmp_path / "state")
    r = tmp_path / "r"
    f = r / "newworld/places/ysan/spaces/exterior/refs.jsonl"
    f.parent.mkdir(parents=True)
    f.write_text('{"id": "ysan.A", "pos": [1, 1, 0]}\n{"id": "ysan.B", "pos": [2, 2, 0]}\n')
    g = lambda *a: subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True)
    g("init", "-q"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    g("add", "-A"); g("commit", "-qm", "base"); g("branch", "base")
    f.write_text('{"id": "ysan.A", "pos": [1, 1, 0]}\n{"id": "ysan.B", "pos": [9, 9, 0]}\n')
    g("commit", "-qam", "b moved")
    return r


def test_a_finding_the_merge_base_has_never_blocks_and_the_build_is_still_asked(repo, capsys):
    here = {"fast": ["seat: ysan.A floats 12 units"], "build": ["check people: ysan.A is cut off, 50 units away"]}
    base = {"fast": ["seat: ysan.A floats 14 units"], "build": ["check people: ysan.A is cut off, 51 units away"]}
    assert W.run("ysan", "base", repo, lambda p, ph: here[ph], lambda p, mb, ph, r: base[ph]) == 0
    assert "PASS, 2 of main's" in capsys.readouterr().out
    assert [json.loads(x)["rule"] for x in (L.STATE / L.MAINS).read_text().splitlines()] == ["whole", "whole"]


def test_a_new_finding_and_one_on_a_changed_row_block(repo, capsys):
    clean = lambda p, mb, ph, r: ["check seat: ysan.B floats", "check doors: d is an island"]
    assert W.run("ysan", "base", repo, lambda p, ph: [] if ph == "fast" else ["check seat: ysan.B floats"], clean) == 1
    assert W.run("ysan", "base", repo, lambda p, ph: ["ground: cell torn"], clean) == 1
    assert "1 of this branch" in capsys.readouterr().out


def test_the_merge_base_is_not_asked_of_a_clean_place(repo):
    assert W.run("ysan", "base", repo, lambda p, ph: [], lambda *a: pytest.fail("asked")) == 0
