import json
from pathlib import Path

from tools.ingame import batch as B

H = "a" * 64


def st(label, room=None, move=False):
    return {"label": label, "args": {"Cmd": "x", "Wait": True}, "place": "p", "state": "open", "room": room, "move": move}


def test_chunks_restart_a_room_with_its_coc():
    s = [st("o1"), st("coc", move=True), st("r1", "R"), st("r2", "R"), st("r3", "R")]
    cs = B.chunks(s, 2)
    assert [[x["label"] for x in c] for c in cs] == [["o1", "coc", "r1"], ["coc", "r2", "r3"]]


def test_file_chunk_stamps_files_and_resumes(tmp_path, monkeypatch):
    got, stills, done = tmp_path / "got", tmp_path / "stills", tmp_path / "done.jsonl"
    got.mkdir()
    for f in ("stamp-start.txt", "stamp-end.txt"):
        (got / f).write_text(f"ArgoniaNWPlaces.esp {H.upper()}\nArgoniaNewWorld.esm {'b' * 64}\n")
    (got / "r1.jpg").write_bytes(b"x")
    (got / "r1.json").write_text("{}")
    calls = []
    monkeypatch.setattr(B.S, "main", lambda a: calls.append(a) or Path(a[0]).with_suffix(".json").write_text("{}"))
    filed = B.file_chunk(got, [st("r1"), st("r2")], stills, done)
    assert filed == ["001-r1"]
    assert calls[0][3] == H and calls[0][5] == "b" * 64
    assert B.done_keys(done) == {"r1@open"}


def test_file_chunk_refuses_a_changed_build(tmp_path):
    got = tmp_path
    (got / "stamp-start.txt").write_text(f"ArgoniaNWPlaces.esp {H}\n")
    (got / "stamp-end.txt").write_text(f"ArgoniaNWPlaces.esp {'c' * 64}\n")
    try:
        B.file_chunk(got, [], tmp_path / "s", tmp_path / "d")
    except SystemExit as e:
        assert "changed" in str(e)
    else:
        raise AssertionError


def test_take_one_job_per_chunk(tmp_path):
    seen = []

    class R:
        stdout = ""

    def runner(*a, env=None):
        seen.append(a[0])
        return R()
    B.take([st("a"), st("b")], runner)
    assert seen.count("desktop") == 1 and seen.count("get") == 1
