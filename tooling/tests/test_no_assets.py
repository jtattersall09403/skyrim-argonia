import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "guards"))
import no_assets as g  # noqa: E402


def refused(rel, data, allow=()):
    return g.check_file(rel, data, set(allow))


def test_one_byte_nif_refused():
    assert refused("x.nif", b"x")


@pytest.mark.parametrize("head", [b"TES4....", b"BSA\0xx", b"DDS xx", b"\x57\xe0\xe0\x57", b"FSB5xx",
                                  b"BND4xx", b"DCX\0xx", b"RIFF\0\0\0\0XWMA", b"Gamebryo File Format, V"])
def test_magic_refused_under_a_harmless_name(head):
    assert refused("notes.txt", head)


def test_wav_riff_without_xwma_is_only_an_extension_case():
    assert not refused("a.txt", b"RIFF\0\0\0\0WAVE")


def test_big_file_needs_allowlist():
    big = b"a" * 1_000_001
    assert refused("data.json", big)
    assert not refused("data.json", big, ["data.json"])


REFS = "newworld/places/p/spaces/exterior/refs.jsonl"
ROW = b'{"id": "p.0001", "kind": "static", "pos": [1.5, 2, 3], "rot": [0, 0, 90], "why": "a stall of the market"}\n'


def test_a_places_own_rows_are_judged_by_their_content_at_any_size():
    big = ROW * (3_000_000 // len(ROW))
    assert not refused(REFS, big)
    assert refused("newworld/places/p/other.jsonl", big) and refused("notes/refs.jsonl", big)      # no such class
    assert not refused("newworld/places/p/ledger.jsonl", b'{"src": "a", "space": "exterior", "status": "kept"}\n' * 30_000)


@pytest.mark.parametrize("bad, said", [
    (b'{"id": "p.1", "mesh": "' + b"QUJD" * 100 + b'"}\n', "unbroken word"),                      # an encoded file
    (b'{"id": "p.1", "verts": [' + b", ".join([b"[1.5, 2.5, 3.5]"] * 40) + b"]}\n", "numbers"),    # a model's points
    (b'{"id": "p.1", "why": "' + b"ab cd " * 900 + b'"}\n', "bytes"),
    (b'{"kind": "static"}\n', "no row of ours"), (b"[1, 2]\n", "no row of ours"), (b"\xff\x00\x01\n", "no JSON row")])
def test_one_row_that_is_not_ours_refuses_the_whole_file_and_says_which(bad, said):
    why = refused(REFS, ROW * 12_000 + bad)
    assert len(why) == 1 and said in why[0] and "line 12001" in why[0]


def test_a_game_file_under_a_row_files_name_is_refused():
    assert refused(REFS, b"TES4" + b"a" * 2_000_000) and refused(REFS, b"FUN_140abcdef() " + ROW)


@pytest.mark.parametrize("text", ["undefined8 x;", "call __thiscall", "FUN_140abcdef()", "DAT_1234abcd", "IDA Pro"])
def test_decompiler_text_refused(text):
    assert refused("a.md", text.encode())


def test_plain_text_passes():
    assert not refused("README.md", b"hello FUN_12 world")


def test_staged_and_tree_modes_in_a_real_repo(tmp_path):
    def run(*a):
        subprocess.run(["git", *a], cwd=tmp_path, check=True, capture_output=True)
    run("init", "-q")
    (tmp_path / "TES4_plugin.txt").write_bytes(b"TES4 header")
    (tmp_path / "ok.md").write_text("fine")
    run("add", "-A")
    assert any("TES4_plugin.txt" in b for b in g.scan("staged", tmp_path))
    assert not any("ok.md" in b for b in g.scan("tree", tmp_path))
    assert any("TES4_plugin.txt" in b for b in g.scan("tree", tmp_path))


@pytest.fixture
def lane(tmp_path):
    """git(...) in a repository whose branch `base` holds a clean file and one the guard would refuse; `lane` is checked out."""
    def run(*a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=tmp_path, check=True, capture_output=True)
    run("init", "-q", "-b", "base")
    (tmp_path / "ok.md").write_text("fine")
    (tmp_path / "old.nif").write_bytes(b"x")
    run("add", "-A")
    run("commit", "-qm", "base")
    run("checkout", "-qb", "lane")
    return run


def test_since_reads_only_what_the_branch_adds(lane, tmp_path):
    (tmp_path / "new.md").write_text("ours")
    lane("add", "-A")
    lane("commit", "-qm", "x")
    assert g.scan_since("base", tmp_path) == []        # old.nif is the base's: the deploy check's whole read names it
    assert any("old.nif" in b for b in g.scan("tree", tmp_path))


def test_since_refuses_a_file_a_later_commit_deleted(lane, tmp_path):
    (tmp_path / "a.nif").write_bytes(b"x")
    lane("add", "-A")
    lane("commit", "-qm", "in")
    lane("rm", "-q", "a.nif")
    lane("commit", "-qm", "out")
    assert g.scan("tree", tmp_path) == ["old.nif: banned extension .nif"]
    assert g.scan_since("base", tmp_path) == ["a.nif: banned extension .nif"]


def test_since_refuses_one_content_under_every_name_it_has(lane, tmp_path):
    (tmp_path / "a.txt").write_bytes(b"same")
    (tmp_path / "b.dds").write_bytes(b"same")
    lane("add", "-A")
    lane("commit", "-qm", "x")
    assert g.scan_since("base", tmp_path) == ["b.dds: banned extension .dds"]


def test_since_refuses_what_is_changed_staged_or_untracked(lane, tmp_path):
    (tmp_path / "loose.esp").write_bytes(b"x")
    (tmp_path / "staged.txt").write_bytes(b"DDS x")
    lane("add", "staged.txt")
    (tmp_path / "staged.txt").write_text("clean again in the folder, not in the index")
    (tmp_path / "ok.md").write_bytes(b"TES4 x")
    (tmp_path / "sub").mkdir()
    for at in (tmp_path, tmp_path / "sub"):            # from a folder below too
        assert [b.split(":")[0] for b in g.scan_since("base", at)] == ["loose.esp", "ok.md", "staged.txt"]


def test_since_takes_a_merges_own_files(lane, tmp_path):
    lane("checkout", "-qb", "other", "base")
    (tmp_path / "o.bsa").write_bytes(b"x")
    lane("add", "-A")
    lane("commit", "-qm", "o")
    lane("checkout", "-q", "lane")
    lane("merge", "-q", "--no-ff", "-m", "m", "other")
    assert g.scan_since("base", tmp_path) == ["o.bsa: banned extension .bsa"]


def test_since_reads_the_whole_tree_when_it_cannot_be_narrow(lane, tmp_path):
    assert g.scan_since("no-such-ref", tmp_path) == ["old.nif: banned extension .nif"]
    (tmp_path / "tooling/guards").mkdir(parents=True)
    (tmp_path / "tooling/guards/allowlist.txt").write_text("")   # a line taken out judges files the branch never touched
    assert g.scan_since("base", tmp_path) == ["old.nif: banned extension .nif"]


def test_the_landing_asks_since_and_the_deploy_check_the_tree():
    t = Path(g.__file__).resolve().parents[1]
    assert (t / "land_gate.py").read_text().count('no_assets.py", "--since"') == 2
    assert 'no_assets.py" --since origin/main' in (t / "land.sh").read_text()
    assert 'no_assets.py", "--tree"' in (t / "deploy_check.py").read_text()


def test_markdown_may_name_signatures_in_inline_code_only():
    assert not refused("a.md", b"we refuse `undefined8` and `FUN_140abcdef`")
    assert refused("a.md", b"```\nundefined8 x;\n```")
