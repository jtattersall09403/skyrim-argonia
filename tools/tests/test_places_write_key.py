"""The places build writes the plugin again only when what the writer reads changed (tools/places/build.py
write_key): a shard's plan, the items, the world file or the tool itself; a heavy-lock wait is counted."""
import json
import os

from tools.places import build, heavy_lock


def test_write_key_follows_every_input(tmp_path, monkeypatch):
    tool = tmp_path / "tool.dll"
    tool.write_bytes(b"tool v1")
    monkeypatch.setattr(build, "TOOL", tool)
    esp = tmp_path / "plugin" / "X.esp"
    esp.parent.mkdir()
    (esp.parent / "items.json").write_text("[]")
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    a.write_text('{"refs": [1]}')
    b.write_text('{"refs": [2]}')
    k0 = build.write_key(esp, [str(a), str(b)], "w1")
    assert build.write_key(esp, [str(a), str(b)], "w1") == k0                  # nothing changed: the same key
    a.write_text('{"refs": [1, 3]}')
    k1 = build.write_key(esp, [str(a), str(b)], "w1")
    assert k1 != k0                                                              # a plan changed
    assert build.write_key(esp, [str(a), str(b)], "w2") != k1                   # the world file changed
    assert build.write_key(esp, [str(a)], "w1") != k1                           # a shard went
    (esp.parent / "items.json").write_text("[1]")
    k2 = build.write_key(esp, [str(a), str(b)], "w1")
    (esp.parent / "music.json").write_text("{}")
    assert build.write_key(esp, [str(a), str(b)], "w1") != k2                   # the hall and tavern pieces
    (esp.parent / "music.json").unlink()
    assert k2 != k1                                                              # the items changed
    tool.write_bytes(b"tool v2")
    assert build.write_key(esp, [str(a), str(b)], "w1") == k2                   # the tool's bytes alone: no key
    from tools import output_versions as V
    monkeypatch.setattr(V, "version", lambda step, check=None: f"{step}-v99")
    assert build.write_key(esp, [str(a), str(b)], "w1") != k2                   # its declared output version
    ids = tmp_path / "copyids.json"
    ids.write_text("{}")
    kc = build.write_key(esp, [str(a), str(b)], "w1", ids)
    ids.write_text('{"ids": 1}')
    assert build.write_key(esp, [str(a), str(b)], "w1", ids) != kc              # a copied record's id
    (tmp_path / "other").mkdir()
    (tmp_path / "other" / "items.json").write_text("[1]")
    k3 = build.write_key(esp, [str(a), str(b)], "w1")
    assert build.write_key(tmp_path / "other" / "X.esp", [str(a), str(b)], "w1") != k3   # another plugin path


def test_a_plan_made_again_to_the_same_records_writes_nothing(tmp_path):
    """`stats` (the planning's seconds and tallies) is read by no part of the writer; every other field is."""
    esp = tmp_path / "X.esp"
    (tmp_path / "items.json").write_text("[]")
    p = tmp_path / "plan.json"
    plan = {"refs": [1], "land": [], "notes": [], "stats": {"plan_s": 79.7}}

    def key(**now):
        p.write_text(json.dumps({**plan, **now}))
        return build.write_key(esp, [str(p)], "w")
    k = key()
    assert key(stats={"plan_s": 214.7}) == k
    assert all(key(**{f: [2]}) != k for f in plan if f != "stats") and key(foes=[1]) != k
    assert not [f for f in (build.TOOL_PROJ).glob("*.cs") if '"stats"' in f.read_text()]     # the writer still reads none


def test_a_lock_wait_is_counted(tmp_path, monkeypatch):
    import json
    import threading
    monkeypatch.setenv("ARGONIA_PLACES_LOCK_FILE", str(tmp_path / "lock"))
    monkeypatch.delenv("ARGONIA_PLACES_NO_LOCK", raising=False)
    d = heavy_lock.lock_dir()
    (d / "running").mkdir(parents=True)
    other = d / "running" / "x"
    # a job charged more than the machine has free (a job charged nothing never holds another back), then it ends
    other.write_text(json.dumps({"kind": "big kind", "pid": os.getpid(), "cwd": "/", "est": 512.0 * 2**30}))
    threading.Timer(0.4, other.unlink).start()
    was = heavy_lock.WAITED
    with heavy_lock.heavy_lock():
        pass
    assert heavy_lock.WAITED - was >= 0.3


def test_a_tools_answer_is_kept_by_what_it_reads(tmp_path, monkeypatch):
    tool = tmp_path / "tool.dll"
    tool.write_bytes(b"tool v1")
    monkeypatch.setattr(build, "TOOL", tool)
    monkeypatch.setattr(build, "OUT", tmp_path / "out")
    w = tmp_path / "world.esm"
    w.write_bytes(b"world 1")
    k = build.tool_cache("world_facts", [[[1, 2]], build.file_sha(w)])
    assert build.tool_cache("world_facts", [[[1, 2]], build.file_sha(w)]) == k
    assert build.tool_cache("world_facts", [[[1, 3]], build.file_sha(w)]) != k       # other cells
    w.write_bytes(b"world 2, longer")
    assert build.tool_cache("world_facts", [[[1, 2]], build.file_sha(w)]) != k       # another world file
    tool.write_bytes(b"tool v2, longer")
    k2 = build.tool_cache("world_facts", [[[1, 2]], build.file_sha(w)])
    assert k2 != k                                                                  # another tool
    monkeypatch.setattr(build, "TOOL_CACHE_KEEP", 3)
    for i in range(5):
        src = tmp_path / f"a{i}.json"
        src.write_text(str(i))
        os.utime(src, (1000 + i, 1000 + i))   # kept in this order, whatever the clock's grain
        build.kept_answer(src, k2.parent / f"{i}.json")
    assert sorted(f.name for f in k2.parent.glob("*.json")) == ["2.json", "3.json", "4.json"]


def test_an_answer_let_go_by_another_build_stops_nothing(tmp_path, monkeypatch):
    """Two builds and the tidying share one cache: a file gone between the listing and its date is passed over."""
    d = tmp_path / "kind"
    d.mkdir()
    (d / "gone.json").symlink_to(tmp_path / "let-go")   # listed, and its date cannot be read
    src = tmp_path / "a.json"
    src.write_text("1")
    build.kept_answer(src, d / "a.json", 1)
    assert (d / "a.json").read_text() == "1"


def test_a_plan_is_shared_only_under_its_own_key(tmp_path, monkeypatch, capsys):
    """shared_shard copies another out's plan of the place when its key is the key this build would plan under, never
    otherwise; kept_problems lists a kept plan's problems and stops a build that does not keep going."""
    import json
    pdir = tmp_path / "places" / "p"
    pdir.mkdir(parents=True)
    other, mine = tmp_path / "other", tmp_path / "mine"
    src = other / "shards" / "p"
    src.mkdir(parents=True)
    (src / "plan.json").write_text('{"refs": [{"id": "r1"}]}')
    (src / "world.json").write_text(json.dumps({"cells": [[0, 0]]}))
    (src / "problems.json").write_text('["a door with no way in"]')
    (src / "files.json").write_text("{}")
    monkeypatch.setattr(build, "shard_homes", lambda pid: [other])
    monkeypatch.setattr(build, "world_stamp", lambda pid, cells: {"key": "w"})
    monkeypatch.setattr(build, "place_key", lambda pdir, wk, legacy=False, code=None, once=None: f"K:{wk}")
    (src / "key.txt").write_text("K:old")
    assert build.shared_shard("p", pdir, mine, False) is None                 # planned under another key: not taken
    (src / "key.txt").write_text("K:w")
    assert build.shared_shard("p", pdir, mine, True) is None                  # asked without a navmesh: another key
    assert build.shared_shard("p", pdir, mine, False) == src
    dst = mine / "shards" / "p"
    assert (dst / "plan.json").read_text() == '{"refs": [{"id": "r1"}]}' and (dst / "key.txt").read_text() == "K:w"
    assert build.kept_problems("p", dst, keep_going=True)
    assert not build.kept_problems("p", dst, keep_going=False)
    assert "p: a door with no way in" in capsys.readouterr().out
    assert build.shared_shard("p", pdir, other, False) is None                # never from itself


def test_the_quest_check_never_writes_the_plugin_twice_for_the_recipes_it_holds_off(tmp_path, monkeypatch):
    """The recipes held off are read from the plugin as last written, so the first write moved its own key and the next
    quest check wrote it again with every plan standing (2026-12-25, 248 s)."""
    esp = tmp_path / "p.esp"
    def key(held, items=()):
        (tmp_path / "items.json").write_text(json.dumps({"items": list(items), "held_off": held}))
        return build.write_key(esp, [], "w")
    monkeypatch.delenv("ARGONIA_PLACES_HELD_OFF_STANDS", raising=False)
    assert key([]) != key(["stew"])
    monkeypatch.setenv("ARGONIA_PLACES_HELD_OFF_STANDS", "1")
    assert key([]) == key(["stew"]) != key([], ["a sword"])
