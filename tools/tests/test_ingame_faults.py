"""tools/ingame/faults.py: add, list, state, retakes, tally on made-up stills."""
import hashlib
import json
import shutil

import pytest

from tools.ingame import fault_origin as FO
from tools.ingame import faults as F

O = {"origin": "missed", "evidence": "the previous walk did not look here", "doubt": "seen from two more angles and nearer: the same"}
DOUBT = O["doubt"]


PLUGIN, WORLD = b"the places plugin", b"the world file"
H = lambda b: hashlib.sha256(b).hexdigest()


def _still(d, n, label, pos, cell="Wilderness 0A107C6A", ws="ArgoniaBlackMarsh 0A000800", day="2026-12-03", stamp=...):
    """A still's sidecar; its stamp is what hand.sh reads from the game's Data (default: the tree's own build)."""
    side = {"taken": f"{day}T10:00:00Z", "state": {
        "pos": pos, "facing": {"x": 5.0, "z": 90.0}, "cell": cell, "worldspace": ws, "hour": 9.5}}
    if stamp is ...:
        stamp = {"plugin": H(PLUGIN), "world": H(WORLD)}
    if stamp is not None:
        side["stamp"] = stamp
    (d / f"{n:03d}-{label}.json").write_text(json.dumps(side))


@pytest.fixture
def env(tmp_path, monkeypatch):
    out = tmp_path / "out"
    (out / "places" / "plugin").mkdir(parents=True)
    (out / "places" / "plugin" / "ArgoniaNWPlaces.esp").write_bytes(PLUGIN)
    (out / "newworld" / "plugin").mkdir(parents=True)
    (out / "newworld" / "plugin" / "ArgoniaNewWorld.esm").write_bytes(WORLD)
    monkeypatch.setattr(F, "OUT", out)
    monkeypatch.setattr(F, "BUILDS", tmp_path / "no-builds.jsonl")
    monkeypatch.setattr(F, "DEPLOYS", tmp_path / "no-deploys.jsonl")
    places, stills = tmp_path / "places", tmp_path / "stills"
    (places / "town").mkdir(parents=True)
    stills.mkdir()
    _still(stills, 1, "gate", [0.0, 0.0, 10.0])
    _still(stills, 2, "far", [5000.0, 0.0, 10.0])
    _still(stills, 3, "near", [100.0, 0.0, 10.0])
    _still(stills, 4, "room", [1.0, 2.0, 3.0], cell="ANP_Hut 1B000001", ws="")
    _still(stills, 5, "again", [0.0, 0.0, 10.0], day="2026-12-04")
    return places, stills


def test_add_reads_the_spot(env):
    places, stills = env
    r = F.add("town", 1, "a disc on its rim", "r2c2", "118.36", places=places, stills=stills, **O)
    assert r["id"] == "F001" and r["spot"]["pos"] == [0.0, 0.0, 10.0] and r["spot"]["heading"] == 90.0
    assert r["spot"]["pitch"] == 5.0 and r["spot"]["cell"].startswith("Wilderness") and r["owner_item"] == "118.36"
    assert F.read("town", places)[0]["name"] == "001-gate"


def test_states_and_list(env):
    places, stills = env
    F.add("town", 1, "a", places=places, stills=stills, **O)
    with pytest.raises(SystemExit):
        F.move("town", "F001", "seen", n=5, places=places, stills=stills, doubt=DOUBT)   # only a cured row is seen
    with pytest.raises(SystemExit):
        F.move("town", "F001", "cured", places=places, stills=stills, doubt=DOUBT)        # cured needs a note
    F.move("town", "F001", "cured", "moved it", places=places, stills=stills, doubt=DOUBT)
    assert F.move("town", "F001", "seen", n=5, places=places, stills=stills, doubt=DOUBT)["state"] == "seen"
    F.move("town", "F001", "reopen", n=5, what="still there", places=places, stills=stills, doubt=DOUBT)
    F.add("town", 2, "b", places=places, stills=stills, **O)
    F.move("town", "F002", "not-a-fault", "a real shrine", places=places, stills=stills, doubt=DOUBT)
    rows = F.read("town", places)
    assert [r["state"] for r in rows] == ["reopened", "not-a-fault"] and len(rows[0]["log"]) == 4
    assert "F001  reopened    missed" in F.table(rows)


def test_retakes_walk_order_and_rooms(env):
    places, stills = env
    for n in (1, 2, 3, 4):
        F.add("town", n, f"f{n}", places=places, stills=stills, **O)
        F.move("town", f"F{n:03d}", "cured", "done", places=places, stills=stills, doubt=DOUBT)
    lines = F.retakes("town", places)
    assert [ln.split()[1] for ln in lines] == ["retake-town-F001", "retake-town-F003", "retake-town-F002",
                                              "retake-town-F004"]
    assert all("|hour=12'" in ln for ln in lines if "retake-" in ln)   # walk 3's retakes came out at 08:20
    assert "pos=0.0,0.0,170.0|drop=1|angle=5.0,90.0|view=first" in lines[0] and "coc" not in lines[0]
    # a stand inside a room is reached from anywhere: its own line goes into the room, then to the spot (F025, F038 in
    # Helstrom's Stew Pot were jumped to within the street's cell)
    assert "-Console 'coc ANP_Hut' -Cmd 'pos=1.0,2.0,163.0" in lines[3]


def test_retakes_of_a_name_with_no_place_folder_is_refused_not_empty(env):
    places, _ = env
    with pytest.raises(SystemExit, match="no place 'karsh-naal'"):
        F.retakes("karsh-naal", places)
    assert F.retakes("town", places) == []   # a real place with nothing to retake is still empty


def test_tally_by_session(env):
    places, stills = env
    F.add("town", 1, "a", places=places, stills=stills, **O)
    F.move("town", "F001", "cured", "x", places=places, stills=stills, doubt=DOUBT)
    F.move("town", "F001", "seen", n=5, places=places, stills=stills, doubt=DOUBT)
    t = F.tally(places)
    assert "town: 1 rows; open 0, cured 0, seen 1" in t
    assert "walk 2026-12-03: open 1" in t and "walk 2026-12-04: seen 1" in t


def test_add_needs_an_origin(env):
    places, stills = env
    with pytest.raises(SystemExit):
        F.add("town", 1, "a", places=places, stills=stills)
    with pytest.raises(SystemExit):
        F.add("town", 1, "a", places=places, stills=stills, origin="guess", evidence="x")
    r = F.add("town", 1, "a", places=places, stills=stills, origin="new-scope", evidence="ruling 2026-12-03", doubt=DOUBT)
    assert r["origin"]["kind"] == "new-scope"
    F.set_origin("town", "F001", "missed", "the earlier still shows it", places=places)
    assert F.read("town", places)[0]["origin"]["kind"] == "missed"


def _repo(tmp_path):
    """A git repo whose place has one ref, moved by a commit that says it cures F001; returns it and the first commit."""
    import subprocess
    repo = tmp_path / "repo"
    sp = repo / "newworld" / "places" / "town" / "spaces" / "exterior"
    sp.mkdir(parents=True)

    def run(*a, at="2026-12-03T09:00:00Z"):
        env = {"GIT_AUTHOR_DATE": at, "GIT_COMMITTER_DATE": at, "HOME": str(tmp_path), "PATH": "/usr/bin:/bin",
               "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
        return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True, env=env).stdout.strip()
    run("init", "-q")
    ref = {"id": "town.POST", "base": "X:1", "pos": [500.0, 1000.0, 0.0], "rot": [0, 0, 0], "scale": 1}
    (sp / "refs.jsonl").write_text(json.dumps(ref) + "\n")
    run("add", "-A"); run("commit", "-qm", "first")
    old = run("rev-parse", "HEAD")
    ref["pos"] = [500.0, 1200.0, 0.0]
    (sp / "refs.jsonl").write_text(json.dumps(ref) + "\n")
    run("add", "-A"); run("commit", "-qm", "town walk 1: the post moved, F001 cured", at="2026-12-03T15:00:00Z")
    return repo, old


def _rows(stills, n, label, what, heading):
    _still(stills, n, label, [0.0, 0.0, 10.0], day="2026-12-04")
    first = {"id": "F001", "still": 1, "name": "001-gate", "what": "a", "spot": F.still(1, stills)[1], "log": [{"at": "x", "state": "open"}]}
    row = {"id": "F002", "still": n, "name": f"{n:03d}-{label}", "what": what, "tile": None, "spot": F.still(n, stills)[1],
           "log": [{"at": "x", "state": "open"}]}
    row["spot"]["heading"] = heading
    return [first, row]


def test_propose_names_the_commit_and_its_cure(tmp_path, env):
    places, stills = env
    repo, old = _repo(tmp_path)
    rows = _rows(stills, 6, "post", "a post floats", 30.0)          # the post is 16 m north-east, in view
    p = FO.propose("town", rows[1], rows, places, stills, repo=repo, tables=tmp_path)
    assert p["origin"] == "regression" and p["cures"] == "F001", p
    assert any("POST" in ln and "moved" in ln for ln in p["evidence"])
    assert FO.propose("town", rows[1], rows, places, stills, repo=repo, tables=tmp_path, build=old)["origin"] == "missed"
    rows[1]["spot"]["heading"] = 210.0                                # looking away: nothing changed in view
    assert FO.propose("town", rows[1], rows, places, stills, repo=repo, tables=tmp_path)["origin"] == "missed"


def test_new_scope_by_a_ruling(tmp_path, env):
    places, stills = env
    (places / "rulings.jsonl").write_text(json.dumps({"id": "door-out", "words": "A door out to the world reads Argonia.",
                                                      "source": "owner, 2026-12-03", "touches": ["door"]}) + "\n")
    rows = _rows(stills, 6, "door", "The door out reads Black Marsh, not Argonia, to the world", 90.0)
    assert FO.propose("town", rows[1], rows, places, stills, repo=tmp_path, tables=tmp_path)["origin"] == "new-scope"


def test_void_walk_keeps_judgements_of_cures_in_the_build(env, monkeypatch):
    places, stills = env
    for i, n in enumerate((1, 3), 1):
        F.add("town", n, f"f{n}", places=places, stills=stills, **O)
        F.move("town", f"F{i:03d}", "cured", "done", places=places, stills=stills, doubt=DOUBT)
    rows = F.read("town", places)
    rows[0]["log"][1]["at"], rows[1]["log"][1]["at"] = "2026-12-03T12:00:00Z", "2026-12-03T13:00:00Z"
    F.write("town", rows, places)
    F.move("town", "F001", "seen", n=5, places=places, stills=stills, doubt=DOUBT)
    F.move("town", "F002", "reopen", n=5, what="still", places=places, stills=stills, doubt=DOUBT)
    F.add("town", 5, "new", places=places, stills=stills, **O)
    monkeypatch.setattr(F, "in_build", lambda sha, build, repo=None: sha == "early")
    out = F.void_walk("2026-12-04", "old plugin", build="b", places=places,
                      landed=lambda p, at: "early" if at.startswith("2026-12-03T12") else "late")
    rows = F.read("town", places)
    assert [r["state"] for r in rows] == ["seen", "cured", "open"] and out["town"] == 2
    assert rows[1]["log"][-1]["void"].startswith("old plugin") and "retake" in rows[2] and "void" not in rows[0]["log"][-1]


def test_churn_verdicts():
    assert FO.rates(0, 0, 0, 0, 5)["verdict"] == "first walk"
    assert FO.rates(2, 4, 3, 1, 2)["verdict"] == "circling"          # 2 regressions of 4 cures
    assert FO.rates(0, 4, 2, 2, 1)["verdict"] == "churning"           # net 2 - 3 = -1
    r = FO.rates(0, 4, 4, 0, 1)
    assert r["verdict"] == "progressing" and r["net"] == 3 and r["hold_rate"] == 1.0


def test_churn_counts_only_proven_walks(env):
    places, stills = env
    F.add("town", 1, "a", places=places, stills=stills, **O)
    F.move("town", "F001", "cured", "x", places=places, stills=stills, doubt=DOUBT)
    F.move("town", "F001", "seen", n=5, places=places, stills=stills, doubt=DOUBT)
    rs = F.read("town", places)
    rs[0]["log"][1]["at"] = "2026-12-03T12:00:00Z"
    F.write("town", rs, places)
    c = FO.churn(places, ["town"], [])
    assert c["places"]["town"][-1]["verdict"] == "build not proven" and c["total"]["seen"] == 0
    proven = [{"walk": d, "plugin_hash": "p", "tree_hash": "t"} for d in ("2026-12-03", "2026-12-04")]
    c = FO.churn(places, ["town"], proven)
    last = c["places"]["town"][-1]
    assert last["cures"] == 1 and last["seen"] == 1 and last["verdict"] == "progressing" and c["total"]["verdict"] == "progressing"
    assert "town" in FO.churn_text(c)


def test_a_walk_id_is_unique_and_names_its_place(env):
    import pytest
    places, stills = env
    with pytest.raises(SystemExit):
        F.walk("2026-12-04", "1-2", places=places)                       # a bare day is refused
    w = F.walk("2026-12-04-town-wildlife", "1-3", places=places, stills_dir=stills, tree="t")
    assert w["stills"] == "1-3" and w["plugin_hash"] == H(PLUGIN) and w["world_hash"] == H(WORLD) and w["tree_hash"] == "t"
    with pytest.raises(SystemExit):
        F.walk("2026-12-04-town-wildlife", "1-2", places=places, stills_dir=stills)   # never overwritten in silence
    assert F.walk("2026-12-04-town-wildlife", "1-4", places=places, stills_dir=stills, amend=True)["stills"] == "1-4"
    F.walk("2026-12-04-other-look", "1-2", places=places, stills_dir=stills)
    ws = F.walks(places)
    assert len(ws) == 2 and [w["walk"] for w in F.of_day(ws, "2026-12-04", "town")] == ["2026-12-04-town-wildlife"]


def test_churn_finds_a_rounds_walk_by_day_and_place(env):
    places, stills = env
    F.add("town", 1, "a", places=places, stills=stills, **O)
    other = [{"walk": "2026-12-04-elsewhere-x", "plugin_hash": "p", "tree_hash": "t"}]
    assert FO.churn(places, ["town"], other)["places"]["town"][-1]["verdict"] == "build not proven"
    day = F.read("town", places)[0]["spot"]["session"]
    mine = [{"walk": f"{day}-town-x", "plugin_hash": "p", "tree_hash": "t"}]
    assert FO.churn(places, ["town"], mine)["places"]["town"][-1]["proven"]


# ---- a still proves a build only by the hash its sidecar carries ----------------------------------------------------

def test_a_still_with_a_wrong_or_missing_stamp_is_refused(env):
    places, stills = env
    _still(stills, 6, "old", [0.0, 0.0, 10.0], day="2026-12-04", stamp={"plugin": H(b"an old plugin"), "world": H(WORLD)})
    _still(stills, 7, "none", [0.0, 0.0, 10.0], day="2026-12-04", stamp=None)
    _still(stills, 8, "oldworld", [0.0, 0.0, 10.0], day="2026-12-04", stamp={"plugin": H(PLUGIN), "world": H(b"an old world")})
    _still(stills, 9, "room", [1.0, 2.0, 3.0], cell="ANP_Hut 1B000001", ws="", day="2026-12-04", stamp={"plugin": H(PLUGIN)})
    for n in (6, 7, 8):
        with pytest.raises(SystemExit, match="build|plugin|world"):
            F.add("town", n, "x", places=places, stills=stills, **O)
    assert F.read("town", places) == []
    F.add("town", 1, "a", places=places, stills=stills, **O)
    F.move("town", "F001", "cured", "moved", places=places, stills=stills, doubt=DOUBT)
    for n in (6, 7, 8):
        for to in ("seen", "reopen"):
            if (n, to) == (8, "reopen"):
                continue
            with pytest.raises(SystemExit):
                F.move("town", "F001", to, n=n, what="w", places=places, stills=stills, doubt=DOUBT)
    assert F.read("town", places)[0]["state"] == "cured"
    # a failed cure seen on an older world file reopens its own row (no duplicate row for the same fault)
    assert F.move("town", "F001", "reopen", n=8, what="w", places=places, stills=stills, doubt=DOUBT)["state"] == "reopened"
    F.move("town", "F001", "cured", "again", places=places, stills=stills, doubt=DOUBT)
    assert F.move("town", "F001", "seen", n=9, places=places, stills=stills, doubt=DOUBT)["state"] == "seen"   # a room needs no world hash


def test_the_bench_plugin_counts_only_for_its_own_place(env, tmp_path):
    places, stills = env
    bench = F.OUT / "places" / "bench" / "plugin"
    bench.mkdir(parents=True)
    (bench / "ArgoniaNWPlaces.esp").write_bytes(b"a bench plugin")
    (bench / "bench.json").write_text(json.dumps({"bench": True, "place": "town"}))
    _still(stills, 6, "bench", [0.0, 0.0, 10.0], day="2026-12-04", stamp={"plugin": H(b"a bench plugin"), "world": H(WORLD)})
    assert F.add("town", 6, "x", places=places, stills=stills, **O)["id"] == "F001"
    (bench / "bench.json").write_text(json.dumps({"bench": True, "place": "elsewhere"}))
    with pytest.raises(SystemExit, match="no bench build"):
        F.add("town", 6, "y", places=places, stills=stills, **O)


def test_a_walk_takes_its_hashes_from_the_sidecars_and_refuses_a_bad_still(env):
    places, stills = env
    _still(stills, 6, "old", [0.0, 0.0, 10.0], day="2026-12-04", stamp={"plugin": H(b"an old plugin"), "world": H(WORLD)})
    with pytest.raises(SystemExit):
        F.walk("2026-12-04-town-x", "1-6", places=places, stills_dir=stills)
    assert F.walks(places) == []
    with pytest.raises(SystemExit, match="no stills"):
        F.walk("2026-12-04-town-x", "40-50", places=places, stills_dir=stills)


def test_no_hash_is_typed_on_the_command_line():
    assert "--plugin-hash" not in F.__doc__
    with pytest.raises(SystemExit):
        F.main(["walk", "2026-12-04-town-x", "--stills", "1-2", "--plugin-hash", "abc"])


def test_a_row_keeps_every_stand_it_was_judged_from(env):
    places, stills = env
    r = F.add("town", 1, "a post in the ground", places=places, stills=stills, also=[3, 4], **O)
    assert r["still"] == 1 and [e["still"] for e in r["also"]] == [3, 4]
    with pytest.raises(SystemExit):   # an extra stand of another build is refused like the first
        _still(stills, 6, "old", [0.0, 0.0, 10.0], stamp={"plugin": "0" * 64, "world": "0" * 64})
        F.add("town", 2, "b", places=places, stills=stills, also=[6], **O)
    F.move("town", "F001", "cured", "moved it", places=places, stills=stills, doubt=DOUBT)
    lines = F.retakes("town", places)
    assert sorted(ln.split()[1] for ln in lines if "retake-" in ln) == ["retake-town-F001", "retake-town-F001-b", "retake-town-F001-c"]
    ev = F.move("town", "F001", "seen", n=5, also=[3], places=places, stills=stills, doubt=DOUBT)["log"][-1]
    assert ev["also"][0]["still"] == 3


def test_a_ruling_reopens_a_row_with_no_still_and_seen_still_needs_one(env):
    places, stills = env
    F.add("town", 1, "a", places=places, stills=stills, **O)
    F.move("town", "F001", "not-a-fault", "a real shrine", places=places, stills=stills, doubt=DOUBT)
    origin = F.read("town", places)[0]["origin"]
    r = F.reopen_by_ruling("town", "F001", "the owner saw it (2026-12-04)", places=places)
    assert r["state"] == "open" and r["origin"] == origin and r["log"][-1]["note"].startswith("the owner")
    with pytest.raises(SystemExit):
        F.reopen_by_ruling("town", "F001", " ", places=places)
    with pytest.raises(SystemExit):
        F.move("town", "F001", "seen", places=places, stills=stills, doubt=DOUBT)   # a seen still is still needed


def test_a_still_of_an_earlier_build_stands_while_the_place_is_unchanged(env, tmp_path, monkeypatch):
    places, stills = env
    old = b"the plugin the bench made before a cure"
    led = tmp_path / "builds.jsonl"
    led.write_text(json.dumps({"place": "town", "commit": "abc1234", "esp_sha256": H(old), "world_sha256": H(WORLD)}) + "\n")
    monkeypatch.setattr(F, "BUILDS", led)
    _still(stills, 9, "earlier", [0.0, 0.0, 10.0], stamp={"plugin": H(old), "world": H(WORLD)})
    monkeypatch.setattr(F, "stands", lambda c, p, s, repo=None: True)
    assert F.add("town", 9, "a", places=places, stills=stills, **O)["state"] == "open"
    w = F.walk("2026-12-04-town-bench", "9", places=places, stills_dir=stills)
    assert w["built_from"] == "abc1234" and w["plugin_hash"] == H(old)
    monkeypatch.setattr(F, "stands", lambda c, p, s, repo=None: False)   # a cure changed the place near it since
    # a fault's first still is evidence for the build it was walked on: the row keeps that build, and its re-check is a
    # still of a later build (a re-check, unlike a fault, is refused on the old build)
    r = F.add("town", 9, "b", places=places, stills=stills, **O)
    assert r["walked_on"] == {"commit": "abc1234", "plugin": H(old)}
    F.move("town", r["id"], "cured", "cured it", places=places, stills=stills, doubt=DOUBT)
    with pytest.raises(SystemExit, match="changed near it since"):
        F.move("town", r["id"], "seen", n=9, places=places, stills=stills, doubt=DOUBT)
    assert F.move("town", r["id"], "seen", n=1, places=places, stills=stills, doubt=DOUBT)["state"] == "seen"
    _still(stills, 10, "unknown", [0.0, 0.0, 10.0], stamp={"plugin": H(b"no bench made this"), "world": H(WORLD)})
    with pytest.raises(SystemExit, match="no bench build"):
        F.add("town", 10, "c", places=places, stills=stills, **O)


def test_a_change_sets_aside_only_the_stills_near_it(tmp_path):
    import subprocess
    git = lambda *c: subprocess.run(["git", "-C", str(tmp_path), *c], check=True, capture_output=True, text=True)  # noqa: E731
    d = tmp_path / "newworld/places/town"
    (d / "spaces/exterior").mkdir(parents=True)
    (d / "place.json").write_text(json.dumps({"agent_edits": ["a"], "name": "town"}))
    (d / "spaces/exterior/refs.jsonl").write_text('{"id":"r1","pos":[0,0,0]}\n{"id":"r2","pos":[50000,0,0]}\n')
    git("init", "-q"), git("config", "user.email", "t@t"), git("config", "user.name", "t")
    git("add", "."), git("commit", "-qm", "built")
    c = git("rev-parse", "HEAD").stdout.strip()
    (d / "spaces/exterior/refs.jsonl").write_text('{"id":"r1","pos":[0,0,30]}\n{"id":"r2","pos":[50000,0,0]}\n')
    (d / "place.json").write_text(json.dumps({"agent_edits": ["a", "b"], "name": "town"}))
    (d / "timelog.jsonl").write_text("x\n")
    for owed in ("doors_owed.jsonl", "scales_owed.jsonl", "torchbugs_owed.json"):   # a check's ratchet, not built
        (d / owed).write_text("{}\n")
    git("add", "."), git("commit", "-qm", "a cure beside r1")
    ws = "ArgoniaBlackMarsh 0A000800"
    assert not F.stands(c, "town", {"pos": [100.0, 0.0, 0.0], "worldspace": ws}, repo=tmp_path)
    assert F.stands(c, "town", {"pos": [50000.0, 100.0, 0.0], "worldspace": ws}, repo=tmp_path)
    (d / "place.json").write_text(json.dumps({"agent_edits": ["a", "b"], "name": "a new name"}))
    git("add", "."), git("commit", "-qm", "the record itself")
    assert not F.stands(c, "town", {"pos": [50000.0, 100.0, 0.0], "worldspace": ws}, repo=tmp_path)


def test_a_stand_row_for_an_owner_item_is_cured_and_retaken_from_every_planned_stand_at_its_hour(tmp_path):
    places = tmp_path / "places"
    (places / "p").mkdir(parents=True)
    row = F.stand("p", "the cage sunk", "118.28", "cage seated, door hung",
                  ["100,200,50@270", "300,400@0,5", "500,600,10@90,0,21"], places, ground=lambda x, y: 7.0)
    assert row["state"] == "cured" and row["spot"]["pos"] == [100.0, 200.0, 50.0] and len(row["also"]) == 2
    assert row["also"][0]["spot"]["pos"][2] == 7.0          # z from the ground where it is left out
    lines = F.retakes("p", places)
    assert len(lines) == 3
    assert any("hour=21" in ln and "angle=0.0,90.0" in ln for ln in lines)
    assert sum("hour=12" in ln for ln in lines) == 2
    with pytest.raises(SystemExit):
        F.parse_at("1,2,3")                                  # no heading


def test_more_stands_for_a_row_and_open_rows_are_retaken(env):
    places, stills = env
    F.add("town", 1, "a crate twice", places=places, stills=stills, **O)         # open: retaken too
    F.add("town", 2, "ruled fine", places=places, stills=stills, **O)
    F.move("town", "F002", "not-a-fault", "the tent's own poles", places=places, stills=stills, doubt=DOUBT)
    with pytest.raises(SystemExit):
        F.more("town", "F001", [], places=places)
    F.more("town", "F001", ["200,0@270,5", "0,200@180,5,18"], places=places, ground=lambda x, y: 7.0)
    F.more("town", "F001", ["1,2,3@90"], cell="ANP_Hut 1B000001", places=places)
    lines = F.retakes("town", places)
    ids = sorted(ln.split()[1] for ln in lines if "retake-" in ln)
    assert ids == ["retake-town-F001", "retake-town-F001-b", "retake-town-F001-c", "retake-town-F001-d"]
    assert "|hour=18'" in next(ln for ln in lines if "F001-c" in ln) and "coc ANP_Hut" in "".join(lines)
    assert "pos=200.0,0.0,167.0" in next(ln for ln in lines if "F001-b" in ln)


def test_a_deployed_build_proves_its_stills_from_any_worktree(env, tmp_path):
    places, stills = env
    _still(stills, 6, "deployed", [0.0, 0.0, 10.0], day="2026-12-04", stamp={"plugin": H(b"deployed"), "world": H(b"dw")})
    with pytest.raises(SystemExit, match="no bench build"):
        F.add("town", 6, "x", places=places, stills=stills, **O)
    built = tmp_path / "built"
    (built / "places" / "plugin").mkdir(parents=True)
    (built / "places" / "plugin" / "build.json").write_text(json.dumps(
        {"esp_sha256": H(b"deployed"), "world_sha256": H(b"dw"), "places": {"town": {}}}))
    (built / "places" / "plugin" / "ArgoniaNWPlaces.esp").write_bytes(b"deployed")
    r = F.record_deploy(built)
    assert r["places"] == ["town"] and len(r["commit"]) == 40
    assert F.add("town", 6, "x", places=places, stills=stills, **O)["name"] == "006-deployed"
    assert F.deploy_of(H(b"deployed"), "elsewhere") is None


def test_a_deploy_proves_a_place_from_its_plugin_file_when_its_record_does_not_name_it(env, tmp_path, monkeypatch):
    places, stills = env
    esp = tmp_path / "ArgoniaNWPlaces.esp"
    esp.write_bytes(b"TES4....EDID\x18\x00ANP_town_Guard1\x00CELL")
    sha = F.sha256(esp)
    _still(stills, 8, "proven", [0.0, 0.0, 10.0], day="2026-12-04", stamp={"plugin": sha, "world": H(b"dw")})
    built = tmp_path / "built"
    (built / "places" / "plugin").mkdir(parents=True)
    (built / "places" / "plugin" / "build.json").write_text(json.dumps(
        {"esp_sha256": sha, "world_sha256": H(b"dw"), "places": {"elsewhere": {}}}))
    shutil.copy(esp, built / "places" / "plugin" / "ArgoniaNWPlaces.esp")
    F.record_deploy(built)
    monkeypatch.setattr(F, "deployed_plugins", lambda repo=None: [esp])
    assert F.deploy_of(sha, "town")["proven_from"] == str(esp)
    assert F.deploy_of(sha, "other-town") is None
    assert F.add("town", 8, "x", places=places, stills=stills, **O)["name"] == "008-proven"
    esp.write_bytes(b"changed")   # the file of that sha is gone: nothing proves it
    assert F.deploy_of(sha, "town") is None
    assert F.plugin_holds(esp, "town") is False


def test_a_deploy_holds_every_place_its_plugin_was_written_from(env, tmp_path):
    places, stills = env
    _still(stills, 7, "held", [0.0, 0.0, 10.0], day="2026-12-04", stamp={"plugin": H(b"both"), "world": H(b"dw")})
    built = tmp_path / "built"
    (built / "places" / "plugin").mkdir(parents=True)
    (built / "places" / "plugin" / "build.json").write_text(json.dumps(
        {"esp_sha256": H(b"both"), "world_sha256": H(b"dw"), "places": {"elsewhere": {}}, "held": ["elsewhere", "town"]}))
    (built / "places" / "plugin" / "ArgoniaNWPlaces.esp").write_bytes(b"both")
    assert F.record_deploy(built)["places"] == ["elsewhere", "town"]
    assert F.add("town", 7, "x", places=places, stills=stills, **O)["name"] == "007-held"


def test_an_unseen_fault_is_entered_with_its_evidence(env):
    places, stills = env
    r = F.add("town", None, "the location has no map marker", places=places, stills=stills, **O)
    assert r["unseen"] and r["still"] is None and F.read("town", places)[0]["state"] == "open"
    with pytest.raises(SystemExit):
        F.add("town", None, "x", places=places, stills=stills, origin=O["origin"], evidence="")


def test_a_deployed_plugin_is_kept_past_the_next_build(env, tmp_path, monkeypatch):
    places, stills = env
    esp_bytes = b"TES4....EDID\x18\x00ANP_town_Guard1\x00CELL"
    sha = H(esp_bytes)
    _still(stills, 9, "kept", [0.0, 0.0, 10.0], day="2026-12-04", stamp={"plugin": sha, "world": H(b"dw")})
    built = tmp_path / "built" / "places" / "plugin"
    built.mkdir(parents=True)
    built.joinpath("ArgoniaNWPlaces.esp").write_bytes(esp_bytes)
    built.joinpath("build.json").write_text(json.dumps({"esp_sha256": sha, "world_sha256": H(b"dw"), "places": {}}))
    F.record_deploy(tmp_path / "built")
    built.joinpath("ArgoniaNWPlaces.esp").write_bytes(b"the next build")   # out/places/plugin rebuilt
    assert F.add("town", 9, "x", places=places, stills=stills, **O)["name"] == "009-kept"
    with pytest.raises(SystemExit, match="nothing to record"):
        F.record_deploy(tmp_path / "built")


def test_a_still_is_named_by_number_name_or_path(tmp_path):
    (tmp_path / "3329-ck.json").write_text(json.dumps({"state": {}}))
    for n in (3329, "3329-ck", str(tmp_path / "3329-ck.jpg"), "/elsewhere/3329-ck.json"):
        assert F.still(n, tmp_path)[0] == "3329-ck"


def test_a_seen_still_counts_when_the_build_it_was_taken_on_holds_the_cure(env, tmp_path, monkeypatch):
    places, stills = env
    old = b"a deploy laid after the cure"
    led = tmp_path / "deploys.jsonl"
    led.write_text(json.dumps({"places": ["town"], "commit": "deploycommit", "esp_sha256": H(old)}) + "\n")
    monkeypatch.setattr(F, "DEPLOYS", led)
    monkeypatch.setattr(F, "stands", lambda c, p, s, repo=None: False)   # the place's files moved since, elsewhere
    r = F.add("town", 1, "a fault", places=places, stills=stills, **O)
    F.move("town", r["id"], "cured", "cured it", places=places, stills=stills, cure="curecommit", doubt=DOUBT)
    assert F.read("town", places)[0]["log"][-1]["cure"] == "curecommit"
    _still(stills, 11, "after", [0.0, 0.0, 10.0], stamp={"plugin": H(old), "world": H(WORLD)})
    monkeypatch.setattr(F, "holds", lambda commit, cure, repo=None: False)
    with pytest.raises(SystemExit, match="newer fix"):   # the machine's build lacks the cure: it waits for the next update
        F.move("town", r["id"], "seen", n=11, places=places, stills=stills, doubt=DOUBT)
    monkeypatch.setattr(F, "holds", lambda commit, cure, repo=None: (commit, cure) == ("deploycommit", "curecommit"))
    got = F.move("town", r["id"], "seen", n=11, places=places, stills=stills, doubt=DOUBT)
    assert got["state"] == "seen" and got["log"][-1]["built_from"] == "deploycommit"


def test_a_seen_still_counts_by_the_proof_plugin_it_stamps(env, tmp_path, monkeypatch):
    places, stills = env
    kept = tmp_path / "proof"
    kept.mkdir()
    (kept / "kept.jsonl").write_text(json.dumps({"esp": "p.esp", "sha256": H(b"proof"), "commit": "proofcommit"}) + "\n")
    monkeypatch.setenv("ARGONIA_PROOF_KEPT", str(kept))
    monkeypatch.setattr(F, "stands", lambda c, p, s, repo=None: False)
    r = F.add("town", 1, "a builder fault", places=places, stills=stills, **O)
    F.move("town", r["id"], "cured", "the builder's cure, commit curecommit", places=places, stills=stills, cure="curecommit", doubt=DOUBT)
    _still(stills, 12, "proof", [0.0, 0.0, 10.0], stamp={"plugin": H(b"another"), "world": H(WORLD), "proof": H(b"proof")})
    monkeypatch.setattr(F, "holds", lambda commit, cure, repo=None: commit == "proofcommit")
    assert F.move("town", r["id"], "seen", n=12, places=places, stills=stills, doubt=DOUBT)["log"][-1]["built_from"] == "proofcommit"


def test_the_cure_is_read_from_a_cured_rows_note_where_it_names_a_commit():
    import subprocess
    head = subprocess.run(["git", "rev-parse", "--short=9", "HEAD"], capture_output=True, text=True).stdout.strip()
    assert F.cure_of({"log": [{"state": "cured", "note": f"landed ({head}); shown"}]}) == head
    assert F.cure_of({"log": [{"state": "cured", "note": "no commit named"}]}) is None


def test_a_lane_commit_named_in_a_note_is_found_as_it_landed(tmp_path):
    import subprocess
    env = {"HOME": str(tmp_path), "PATH": "/usr/bin:/bin", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    git = lambda *a: subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True, text=True, env=env).stdout.strip()  # noqa: E731
    git("init", "-q"); git("commit", "-q", "--allow-empty", "-m", "base")
    git("checkout", "-q", "-b", "lane"); git("commit", "-q", "--allow-empty", "-m", "the cure")
    lane = git("rev-parse", "HEAD")
    git("checkout", "-q", "-"); git("commit", "-q", "--allow-empty", "-m", "other")
    git("commit", "-q", "--allow-empty", "-m", "the cure")   # the cure as it landed, rebased
    main = git("rev-parse", "HEAD")
    assert F.landed(lane, tmp_path) == main[:12] and F.landed(main, tmp_path) == main


def test_the_same_fault_found_again_reopens_its_row(tmp_path):
    from tools.ingame import faults as FA
    p = tmp_path / "places"; (p / "town").mkdir(parents=True)
    r1 = FA.add("town", None, "the gate floats", "r1c2", None, "seat", places=p, origin=FA.ORIGINS[0], evidence="walk 1")
    rows = FA.read("town", p); rows[0]["state"] = "cured"; FA.write("town", rows, p)
    r2 = FA.add("town", None, "The gate  floats", None, None, None, places=p, origin=FA.ORIGINS[0], evidence="walk 2")
    rows = FA.read("town", p)
    assert len(rows) == 1 and r2["id"] == r1["id"] and rows[0]["state"] == "open"
    assert rows[0]["log"][-1]["state"] == "reopened"


def test_teach_closes_a_seen_quest_fault(env, tmp_path):
    places, stills = env
    repo = tmp_path / "repo"
    (repo / "skill").mkdir(parents=True)
    (repo / "skill" / "SKILL.md").write_text("x")
    F.add("town", 1, "the jailer does not speak first", places=places, stills=stills, **O)
    rows = F.read("town", places)
    rows[0]["quest"] = "MN05"
    F.write("town", rows, places)
    F.move("town", "F001", "cured", "condition dropped", places=places, stills=stills, doubt=DOUBT)
    F.move("town", "F001", "seen", n=5, places=places, stills=stills, doubt=DOUBT)
    assert [r["id"] for _, r in F.untaught(places)] == ["F001"]
    with pytest.raises(SystemExit):
        F.teach("town", "F001", "skill/SKILL.md", places=places, repo=repo)   # a check, a block or why none
    with pytest.raises(SystemExit):
        F.teach("town", "F001", "skill/NONE.md", check="speaks first", places=places, repo=repo)
    F.teach("town", "F001", "skill/SKILL.md", check="speaks first", places=places, repo=repo)
    assert F.untaught(places) == [] and F.read("town", places)[0]["taught"]["check"] == "speaks first"


def test_teach_refuses_a_place_fault(env, tmp_path):
    places, stills = env
    (tmp_path / "s.md").write_text("x")
    F.add("town", 1, "a disc on its rim", places=places, stills=stills, **O)
    with pytest.raises(SystemExit):
        F.teach("town", "F001", "s.md", check="seat", places=places, repo=tmp_path)


def test_unreachable_fault_needs_route_evidence(env, tmp_path):
    places, stills = env
    for what in ("the hold's door is unreachable on foot", "no way to the stair", "Blocked by a crate"):
        with pytest.raises(SystemExit):
            F.add("town", 1, what, places=places, stills=stills, **O)
    ev = tmp_path / "route.txt"
    ev.write_text("no: A is on an island of 12 triangles; the nearest it comes to B is 300 units off")
    r = F.add("town", 1, "the hold's door is unreachable on foot", places=places, stills=stills, route_evidence=str(ev), **O)
    assert r["id"] == "F001"
    assert F.add("town", 3, "a disc on its rim", places=places, stills=stills, **O)["id"] == "F002"


def test_a_block_forced_past_is_recorded_and_never_seen_through_a_forcing(env):
    places, stills = env
    r = F.add("town", 1, "the hall door will not open", places=places, stills=stills, forced="unlock", **O)
    assert r["forced"] == "unlock"
    F.move("town", "F001", "cured", "the door's lock fixed", places=places, stills=stills, doubt=DOUBT)
    with pytest.raises(SystemExit):
        F.move("town", "F001", "seen", n=5, places=places, stills=stills, forced="unlock", doubt=DOUBT)
    assert F.move("town", "F001", "seen", n=5, places=places, stills=stills, doubt=DOUBT)["state"] == "seen"


def test_a_log_entry_with_no_state_is_refused_and_a_note_goes_in_the_row(env):
    places, stills = env
    F.add("town", 1, "a disc on its rim", places=places, stills=stills, **O)
    rows = F.read("town", places)
    rows[0]["log"].append({"at": "2026-12-07T10:00:00Z", "note": "merge refused"})   # two of these stopped the board
    with pytest.raises(SystemExit, match="faults note town"):
        F.write("town", rows, places)
    assert len(F.read("town", places)[0]["log"]) == 1                                   # nothing was written
    rows[0]["log"][-1] = {"state": "cured", "note": "no time"}
    with pytest.raises(SystemExit, match="not events|Not events"):
        F.write("town", rows, places)
    r = F.note("town", "F001", "merge into the earlier row refused", places=places)
    r = F.note("town", "F001", "kept here", places=places)
    assert r["note"].splitlines()[0].endswith("merge into the earlier row refused") and r["note"].endswith("kept here")
    assert [e["state"] for e in F.read("town", places)[0]["log"]] == ["open"] and r["state"] == "open"


def test_a_planned_stand_in_a_room_keeps_its_cell_and_the_walkers_stand_is_what_a_reopen_records(env):
    places, stills = env
    r = F.stand("town", "a dark seam in the floor", "118.40", "seam closed", ["5,6,7@90"], places=places,
                cell="ANP_StewPot 1B0153FE")
    assert r["spot"]["cell"] == "ANP_StewPot 1B0153FE" and r["spot"]["worldspace"] == ""
    assert "-Console 'coc ANP_StewPot' -Cmd 'pos=5.0,6.0,167.0" in F.retakes("town", places)[0]
    F.add("town", 1, "a disc on its rim", places=places, stills=stills, **O)
    F.move("town", "F002", "cured", "done", places=places, stills=stills, doubt=DOUBT)
    row = F.move("town", "F002", "reopen", None, 3, "still on its rim", places=places, stills=stills, doubt=DOUBT)   # judged from 3
    assert row["spot"]["pos"] == [0.0, 0.0, 10.0] and row["log"][-1]["spot"]["pos"] == [100.0, 0.0, 10.0]
    assert "pos=100.0,0.0,170.0" in [ln for ln in F.retakes("town", places) if "F002" in ln][0]   # starts there next


def test_a_row_marked_a_look_only_says_why_and_keeps_its_state(env):
    places, stills = env
    F.add("town", 1, "read whether the banner's mark shows", places=places, stills=stills, **O)
    r = F.look_only("town", "F001", "stand before the banner and read its mark", places=places)
    assert r["look"] is True and r["state"] == "open" and "a look in the game only" in r["note"]
    with pytest.raises(SystemExit):
        F.look_only("town", "F001", " ", places=places)


def test_a_new_scope_row_is_born_waiting_for_its_walk(env):
    """2026-12-08: fault:helstrom:F076, a row written for the walk to judge (new scope, nothing to fix), read
    "not started"; a new-scope row is born a look."""
    places, stills = env
    r = F.add("town", None, "the tower door fills its arch: read it in the game", places=places, stills=stills,
              origin="new-scope", evidence="the door agent's restore of the tower door")
    assert r["look"] is True and r["state"] == "open"
    r2 = F.add("town", None, "a door sunk 30", places=places, stills=stills, origin="missed",
               evidence="the door check")
    assert not r2.get("look")


def test_a_row_closed_on_the_owners_word_is_done_as_it_is_and_a_session_never_reopens_it(env, monkeypatch):
    """2026-12-09: fault:helstrom:F050, reopened by the walk, closed by the owner ("Close this, I'm fine with it"):
    done, accepted as it is (never "seen fixed"), his words kept, a one-off."""
    places, stills = env
    F.add("town", 1, "the Hist not in sight from the gate", places=places, stills=stills, **O)
    with pytest.raises(SystemExit):
        F.accept("town", "F001", " ", "owner, chat", places=places)
    r = F.accept("town", "F001", "Close this, I'm fine with it", "owner, chat, 2026-12-09", 1, places=places)
    ev = r["log"][-1]
    assert r["state"] == "accepted" and ev["words"] == "Close this, I'm fine with it" and ev["still"] == 1 and ev["one_off"]
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tooling"))
    import projection as P
    row = {**r, "place": "town", "events": [(P.ts(e["at"]), e["state"]) for e in r["log"]]}
    cards = P.board(P.ts(ev["at"]) + 1, [row], [], [], [])
    c = next(c for c in cards if c["id"] == "fault:town:F001")
    assert c["state"] == "done" and "owner's word" in c["line"]
    from tools.ingame import walklist as W
    real = F.read
    monkeypatch.setattr(F, "read", lambda place, *_a, **_k: real(place, places))
    assert "owner's word" in W.ledger("fault:town:F001", "reopen", "5", "still not in sight", None)


def test_a_still_of_the_play_machines_build_is_judged_whatever_main_changed_in_the_place_since(tmp_path, monkeypatch):
    """2026-12-09: `walklist seen fault:helstrom:F076 --still 11199` was refused because Helstrom changed on main since
    the update; fixes join main during the walk, and the walk judges what the play machine holds."""
    plug = "a" * 64
    deploys = tmp_path / "deploys.jsonl"
    deploys.write_text(json.dumps({"esp_sha256": plug, "places": ["town"]}) + "\n")
    monkeypatch.setattr(F, "DEPLOYS", deploys)
    monkeypatch.setattr(F, "stamp_of", lambda name, stills: {"plugin": plug})
    monkeypatch.setattr(F, "tree_plugins", lambda place, out: set())          # main is ahead of the machine
    monkeypatch.setattr(F, "build_of", lambda got, place: None)
    monkeypatch.setattr(F, "stands", lambda commit, place, spot: False)       # the place changed near the still
    monkeypatch.setattr(F, "holds", lambda commit, cure, repo=None: cure == "old")
    monkeypatch.setattr(F, "proof_of", lambda p: None)
    monkeypatch.setattr(F, "deploy_of", lambda got, place: {"commit": "machine"})
    got = F.prove_build("town", "11199-t9b", out=tmp_path)
    assert got["on_machine"] and got["built_from"] == "machine"
    assert F.prove_build("town", "11199-t9b", out=tmp_path, cure="old")["built_from"] == "machine"
    with pytest.raises(SystemExit, match="newer fix"):                        # a newer fix of this row since the update
        F.prove_build("town", "11199-t9b", out=tmp_path, cure="new")
    deploys.write_text(deploys.read_text() + json.dumps({"esp_sha256": "b" * 64}) + "\n")
    with pytest.raises(SystemExit, match="changed near it since"):            # an older update's still: taken again
        F.prove_build("town", "11199-t9b", out=tmp_path)


def test_a_look_waiting_for_its_walk_is_seen(env):
    places, stills = env
    F.add("town", None, "read the hatch in the game", places=places, stills=stills, origin="new-scope",
          evidence="the hatch made")
    assert F.move("town", "F001", "seen", n=1, places=places, stills=stills, doubt=DOUBT)["state"] == "seen"


def test_a_reopening_is_withdrawn_by_a_seen_of_the_same_session_and_never_by_another(env):
    places, stills = env
    F.add("town", 1, "a fault", places=places, stills=stills, **O)
    F.move("town", "F001", "cured", "cured it", places=places, stills=stills, doubt=DOUBT)
    F.move("town", "F001", "reopen", None, 3, "seen from outside the room", places=places, stills=stills, doubt=DOUBT)
    with pytest.raises(SystemExit, match="only a cured row"):              # another session's still
        F.move("town", "F001", "seen", n=5, places=places, stills=stills, doubt=DOUBT)
    assert F.move("town", "F001", "seen", n=1, places=places, stills=stills, doubt=DOUBT)["state"] == "seen"


def test_a_row_found_in_the_records_has_no_spot_and_every_reader_takes_it(env):
    """2026-12-09: `faults churn` crashed on rows added unseen (found in the records, no still yet: spot None), the
    ledger's own form for such a row."""
    from tools.ingame import fault_origin as FO
    places, stills = env
    F.add("town", 1, "a fault seen", places=places, stills=stills, **O)
    r = F.add("town", None, "a door locked at noon, found in the records", places=places, stills=stills,
              origin="missed", evidence="the routines check")
    assert r["spot"] is None and F.spot_of(r) == {}
    rows = F.read("town", places)
    assert FO.rounds(rows) and len(F.order(rows)) == 2


def test_a_missing_topic_or_barter_needs_the_whole_list_read(env, tmp_path):
    """2026-12-10: "no sale line" was reported from a still whose list was cut off at the top; the owner: the walk reads
    the whole topic list."""
    from tools.ingame import topics as T
    places, stills = env
    for what in ("Meshu-Ka has no barter option", "no 'What have you got for sale?' topic", "the sale line is missing"):
        with pytest.raises(SystemExit):
            F.add("town", 1, what, places=places, stills=stills, **O)
    shots = {}

    def hand(label, *args):
        p = tmp_path / f"{label}.jpg"
        p.write_text("x")
        shots[label] = args
        return str(p), {"menu": label.endswith(("-open", "-close")) and label.endswith("-open"), "prompt": "Meshu-Ka"}
    rec = T.read_list("mk", steps=3, hand=hand, out=tmp_path / "mk.json")
    assert shots["mk-top"][1] == ",".join(["W"] * T.PUSH) and shots["mk-bottom"][1] == ",".join(["S"] * T.PUSH)
    assert len(rec["steps"]) == 3 and rec["person"] == "Meshu-Ka"
    with pytest.raises(SystemExit):   # read, but its topics not yet written
        F.add("town", 1, "Meshu-Ka has no barter option", places=places, stills=stills, topics=rec["record"], **O)
    T.fill(tmp_path / "mk.json", ["This place", "Your work", "Directions"])
    r = F.add("town", 1, "Meshu-Ka has no barter option", places=places, stills=stills, topics=rec["record"], **O)
    assert r["topics"] == rec["record"]
    assert F.add("town", 3, "a disc on its rim", places=places, stills=stills, **O)["id"] == "F002"


def test_a_verdict_carries_the_walkers_doubt_and_trials_hold_their_predictions(env):
    """2026-12-10, the owner: every fault or 'good and done' first asks whether the look could be wrong and checks it;
    a sure fault gets trials of its cause, each with its prediction, until a cause is proven or no new idea is left."""
    places, stills = env
    for d in (None, "", "none", "looked"):
        with pytest.raises(SystemExit, match="doubt"):
            F.add("town", 1, "a disc on its rim", places=places, stills=stills, origin="missed", evidence="x", doubt=d)
    r = F.add("town", 1, "a disc on its rim", places=places, stills=stills, **O)
    assert r["doubt"] == DOUBT
    kw = dict(what="barter asked", on="Meshu-Ka", toggles="tgm on, tdetect off", predict="barter shown",
              result="no barter", still="13778", places=places)
    n, say = F.trial("town", r["id"], **kw)
    assert n == 1 and "trials open" in say
    with pytest.raises(SystemExit):
        F.trial("town", r["id"], **{**kw, "predict": ""})          # a trial without its prediction
    with pytest.raises(SystemExit):
        F.trial("town", r["id"], **{**kw, "result": "the stall cannot be reached"})
    assert F.trial("town", r["id"], **{**kw, "on": "a vanilla trader", "result": "barter shown"})[0] == 2
    with pytest.raises(SystemExit):
        F.trials_close("town", r["id"], "proven", "the vendor faction", proven_by=1, opposite=1, places=places)
    # a files reading joins the same file: no still, no toggles, its question and what the records hold
    assert F.trial("town", r["id"], "the vendor faction's list read in the dump", "ArgoniaNWPlaces.esp", "",
                   "the list is empty", "it holds 40 items", "", places=places, kind="files")[0] == 3
    with pytest.raises(SystemExit):   # a files reading never proves a cause alone
        F.trials_close("town", r["id"], "proven", "the vendor faction", proven_by=3, opposite=1, places=places)
    line = F.trials_close("town", r["id"], "proven", "the vendor faction", proven_by=1, opposite=3, places=places)
    assert "proven by trial 1" in line and "Closed" in F.trials_path("town", r["id"], places).read_text()
    assert "files side" in F.trials_close("town", r["id"], "files-side", "the toggles and the hour", places=places)


def test_a_visual_faults_console_moves_are_kept_restored_and_block_verdicts_until_then(env):
    """2026-12-10, the owner: a visual fault's trials may move things by console to find a seating that looks right,
    and must be able to reset."""
    places, stills = env
    r = F.add("town", 1, "a disc on its rim", places=places, stills=stills, **O)
    mv = stills / F.MOVES
    with pytest.raises(SystemExit):   # the originals are read before the first move
        F.trial_move("town", r["id"], "1C0123AB", "ANP_Room", "", moves=mv, places=places)
    F.trial_move("town", r["id"], "1C0123AB", "ANP_Room", "10,20,-5.5@0,0,90*1.0", moves=mv, places=places)
    F.trial_move("town", r["id"], "FF000801", "ANP_Room", "", placed=True, moves=mv, places=places)
    lines = F.restore_lines("town", r["id"], mv)
    assert lines[0].startswith("prid 1C0123AB|setpos x 10|setpos y 20|setpos z -5.5|setangle x 0")
    assert "setscale 1.0" in lines[0] and lines[1] == "prid FF000801|disable|markfordelete"
    with pytest.raises(SystemExit, match="console move"):   # no verdict while a move stands
        F.add("town", 2, "a second thing", places=places, stills=stills, **O)
    with pytest.raises(SystemExit):
        F.restored("town", r["id"], "carried on", mv)
    assert F.restored("town", r["id"], "fresh-game", mv) == 2 and F.restore_lines("town", r["id"], mv) == []
    assert F.add("town", 2, "a second thing", places=places, stills=stills, **O)["id"] == "F002"


def _seated(stills, n, label, facing, at):
    """A still in a hut with Vosh-Leera seated at `at`, the camera at F061's stand facing `facing`."""
    _still(stills, n, label, [8429.0, -3342.0, 6799.0], cell="ANP_SeekhatEldersHut 1D029476", ws="")
    p = stills / f"{n:03d}-{label}.json"
    d = json.loads(p.read_text())
    d["state"]["facing"] = {"x": 15.0, "z": facing}
    d["state"]["people"] = [{"name": "Vosh-Leera", "pos": at, "furniture": "1D00107B", "sitting": True}]
    p.write_text(json.dumps(d))


def test_a_person_called_invisible_must_stand_in_the_stills_frame(env):
    """F061: she sat at the cooking pot 97 degrees left of the view while the walker looked at an empty chair."""
    places, stills = env
    _seated(stills, 11, "chair", 151.0, [8505, -3287, 6799])     # the pot: 97 degrees left
    _seated(stills, 12, "side", 100.0, [8505, -3287, 6799])      # 46 degrees left: still outside the frame
    with pytest.raises(SystemExit, match="97 degrees left.*face heading 54"):
        F.add("town", 11, "Vosh-Leera is invisible while seated", also=[12], places=places, stills=stills, **O)
    assert F.read("town", places) == []
    _seated(stills, 13, "facing", 54.0, [8505, -3287, 6799])     # turned onto her: the row may be written
    r = F.add("town", 11, "Vosh-Leera is invisible while seated", also=[13], places=places, stills=stills, **O)
    assert r["id"] == "F001"


def test_a_fault_not_about_drawing_is_not_held_to_the_frame(env):
    places, stills = env
    _seated(stills, 11, "chair", 151.0, [8505, -3287, 6799])
    assert F.add("town", 11, "Vosh-Leera greets a known player as a stranger", places=places, stills=stills, **O)["id"] == "F001"


def test_class_sets_an_existing_rows_class(env):
    places, stills = env
    F.add("town", 1, "a disc on its rim", places=places, stills=stills, **O)
    with pytest.raises(SystemExit):
        F.set_class("town", "F001", "no such kind of fault at all", places=places)
    with pytest.raises(SystemExit):
        F.set_class("town", "F009", "new: a thing", places=places)
    r = F.set_class("town", "F001", "new: a disc on its rim", places=places)
    assert r["class"] == "a disc on its rim" and r["class_log"][-1]["class"] == "a disc on its rim"
    assert F.read("town", places)[0]["class"] == "a disc on its rim"
    assert not F.bad_events(F.read("town", places))


def test_churn_reads_a_row_whose_log_is_null():
    from tools.ingame import fault_origin as FO
    rows = [{"id": "F1", "log": None, "spot": {"session": "d1", "taken": "2026-12-23T18:00:00Z"}}]
    assert [r["found"] for r in FO.churn_place(rows, [], "somewhere")] == [1]
