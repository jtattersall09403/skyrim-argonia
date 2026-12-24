"""One form id, one form: two lanes adding a piece each to one place never land two records on one FormKey
(2026-12-09: main's plugin write failed, 'Two records with the same FormKey 016347')."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from tools.places import formids as F

REPO = Path(__file__).resolve().parents[2]


def put(pdir, ids):
    pdir.mkdir(parents=True, exist_ok=True)
    F.write(pdir, ids)


def test_two_keys_on_one_id_are_a_clash_an_alias_is_not(tmp_path):
    p = tmp_path / "p"
    put(p, {"ref:p.A": 1, "ref:p.B": 1, "ref:p.C": 2, "door:Hut": 2, "ref:fk-1": 3, "ref:p.D": 3})
    (p / "spaces/Hut").mkdir(parents=True)
    (p / "spaces/Hut/refs.jsonl").write_text('{"id": "p.D", "formid_key": "fk-1"}\n')
    assert F.clashes(p) == {1: ["ref:p.A", "ref:p.B"]}
    moved = F.renumber(p, ["ref:p.B"])
    assert moved == {"ref:p.B": (1, 4)} and F.clashes(p) == {}


def test_two_lanes_adding_a_piece_each_land_on_two_ids(tmp_path):
    env = {"GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@b", "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@b",
           "GIT_CONFIG_GLOBAL": "/dev/null", "PATH": "/usr/bin:/bin"}
    r = tmp_path / "r"
    sh = lambda c: subprocess.run(["bash", "-c", c], cwd=r, env=env, check=True, capture_output=True, text=True).stdout  # noqa: E731
    pdir = r / "newworld/places/p"
    put(pdir, {"ref:p.OLD": 10})
    (r / "tooling").mkdir()
    for f in ("ledgers.py", "jsonl_id_merge.py", "git_merge_setup.sh", "atlas_merge.py"):
        shutil.copy(REPO / "tooling" / f, r / "tooling" / f)
    shutil.copy(REPO / ".gitattributes", r / ".gitattributes")
    sh("git init -q -b main && bash tooling/git_merge_setup.sh && git add -A && git commit -qm base && git checkout -qb lane")
    put(pdir, {"ref:p.OLD": 10, "ref:p.LANE": 11})                      # the lane's piece takes the next free id
    sh("git commit -qam 'lane: a piece' && git checkout -q main")
    put(pdir, {"ref:p.OLD": 10, "ref:p.MAIN": 11})                      # another lane landed first, on the same id
    sh("git commit -qam 'main: a piece' && git checkout -q lane && git rebase -q main")
    assert F.clashes(pdir) == {11: ["ref:p.LANE", "ref:p.MAIN"]}       # the keyed merge keeps both keys
    main_ids = json.loads(sh("git show main:newworld/places/p/formids.json"))
    moved = F.settle(pdir, main_ids)                                     # the landing's step after its rebase
    assert moved == {"ref:p.LANE": (11, 12)} and F.clashes(pdir) == {}
    assert F.read(pdir)["ref:p.MAIN"] == 11                              # main's ids never move
    sys.path.insert(0, str(REPO / "tooling"))
    import ledgers
    put(pdir, {**F.read(pdir), "ref:p.LANE": 11})
    assert ledgers.id_clashes(r, ["newworld/places/p/formids.json"])     # the lane check fails such a tree


def test_the_landing_settles_form_ids_before_it_asks_whether_the_check_holds():
    s = (REPO / "tooling/land.sh").read_text()
    assert s.index("tools.places.formids settle") < s.index("--holds origin/main")
    assert "tools.places.formids clashes" in s


def test_two_copied_records_on_one_id_are_found_before_the_build(tmp_path):
    """2026-12-24: a rebase kept both lanes' rows of copyids.json; only the plugin's writer said so, minutes in."""
    (tmp_path / "copyids.json").write_text(json.dumps({"ids": {"copy": {"A": "0x001838", "B": "0x001839"}}}))
    assert F.copy_clashes(tmp_path) == []
    (tmp_path / "copyids.json").write_text(json.dumps({"ids": {"copy": {"A": "0x001839", "B": "0x001839"}}}))
    assert len(F.copy_clashes(tmp_path)) == 1


def test_a_lanes_new_copied_records_move_off_the_ids_main_took(tmp_path):
    base = {"blocks": {"copy": "0x001000-0x00BFFF"}, "ids": {"copy": {"A": "0x001000", "M": "0x001001"}}}
    mine = {**base, "ids": {"copy": {"A": "0x001000", "L": "0x001001", "M": "0x001001", "N": "0x001002"}}}
    (tmp_path / "copyids.json").write_text(json.dumps(mine))
    assert F.settle_copies(tmp_path, base) == {"L": ("0x001001", "0x001003")}
    assert F.copy_clashes(tmp_path) == [] and F.settle_copies(tmp_path, base) == {}
