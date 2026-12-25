"""A draft check of one place leaves every other place's id files, and the copies' one register, byte for byte as they were
(2026-12-25: Ysan's left Thorn's changed, three worktrees in a row)."""
import json

import pytest

from tools.places import build as B
from tools.places import navgroup


class Written(Exception):
    pass


def _build(tmp_path, monkeypatch, *flags):
    """`build mine` with its neighbour planned beside it, each given a new form id, to the plugin's write; what changed."""
    root = tmp_path / "places"
    for n, pid in enumerate(("mine", "other")):
        (root / pid).mkdir(parents=True)
        (root / pid / "place.json").write_text("{}")
        (root / pid / "formids.json").write_text(json.dumps({f"ref:{pid}": B.BLOCK_FIRST + n * B.BLOCK_SIZE}))
    (root / "formid_blocks.json").write_text(json.dumps({"mine": 0, "other": 1}))
    (root / B.COPY_IDS).write_text('{"ids": {}}')

    def plan(pid, pdir, out, nonav, plan_only=False):
        ids = B.Ids(root, pid)
        ids(f"new:{pid}")
        B.save_ids(pid, ids)
        return {"world": {"asked": []}, "refs": [], "interiors": [], "land": [], "clear": [], "navmesh": {"navm": []}, "notes": []}

    def tool(verb, esp, world, _ids, copy_ids, *rest):
        if "--ids-kept" not in rest:
            B.Path(copy_ids).write_text('{"ids": {"copy": 1}}')
        raise Written

    for name, made in {
            "plan_place": plan, "tool": tool, "build_tool": lambda: None, "sha256": lambda f: "w", "shared_shard": lambda *a: None,
            "with_stale_members": lambda out, r, ids: ["mine", "other"], "beside": lambda out, r, ids: ids, "of_these_files": lambda *a: None,
            "world_stamp": lambda pid, cells: {"key": "w"}, "built_files": lambda d: {}, "key_parts": lambda *a: {}, "code_files": dict,
            "place_key": lambda *a, **k: "k", "key_suffix": lambda *a: "", "with_neighbours": lambda out, ids, games: games,
            "group_shards": lambda out, r, ids, games: list(ids), "unnamed_from_elsewhere": lambda *a: None,
            "written_shards": lambda *a, **k: [], "torn_for": lambda *a: ([], []), "torn_ground": lambda *a: [], "write_key": lambda *a: "k",
    }.items():
        monkeypatch.setattr(B, name, made)
    monkeypatch.setattr(navgroup, "group", lambda *a: set())
    before = {f.relative_to(root).as_posix(): f.read_bytes() for f in root.rglob("*") if f.is_file()}
    try:
        with pytest.raises(Written):
            B.main(["mine", *flags, "--places-dir", str(root), "--out", str(tmp_path / "out")])
    finally:
        B.IDS_KEPT_FOR[0] = None
    return {f.relative_to(root).as_posix() for f in root.rglob("*") if f.is_file() and before.get(f.relative_to(root).as_posix()) != f.read_bytes()}


def test_a_draft_check_writes_the_ids_of_its_own_place_alone(tmp_path, monkeypatch):
    assert _build(tmp_path, monkeypatch, "--alone") == {"mine/formids.json"}


def test_a_whole_build_writes_every_id_it_gives(tmp_path, monkeypatch):
    assert _build(tmp_path, monkeypatch, "--whole-plugin") == {"mine/formids.json", "other/formids.json", B.COPY_IDS}
