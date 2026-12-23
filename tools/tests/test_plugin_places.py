"""Which places a plugin holds is read through one accessor, and the check before game files are called good reads
every place the plugin holds, never only those remade in the run (the two false "ready" verdicts of 2026-12-06)."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from tools.places.plugin_places import all_places, remade_this_run

ROOT = Path(__file__).resolve().parents[2]


def test_the_two_lists_are_never_confused_and_old_files_still_read():
    b = {"remade_this_run": {"camp": {"rebuilt": True}}, "all_places": ["camp", "helstrom"]}
    assert all_places(b) == ["camp", "helstrom"] and list(remade_this_run(b)) == ["camp"]
    old = {"places": {"camp": {}}, "held": ["camp", "helstrom"]}
    assert all_places(old) == ["camp", "helstrom"] and list(remade_this_run(old)) == ["camp"]


def test_no_reader_takes_a_build_json_list_by_its_key():
    for p in ("tools/places/faces.py", "tools/places/refresh.py", "tools/newworld/verify.py", "tools/ingame/faults.py",
              "infra/gpu-box/places_deploy.sh"):
        s = (ROOT / p).read_text()
        assert not re.search(r'b\.get\("(held|places)"\)', s), p


def _judge(tmp_path, checks):
    """Run the check that decides whether the game files are good on a plugin that remade only the camp."""
    s = (ROOT / "infra/gpu-box/places_deploy.sh").read_text()
    code = s[s.index("<<'PY' ||", s.index('VERDICTS_OUT=')):]
    code = code[code.index("\n") + 1:code.index("\nPY\n")]
    t = tmp_path
    (t / "tools/places").mkdir(parents=True)
    (t / "tools/__init__.py").write_text("")
    (t / "tools/places/__init__.py").write_text("")
    (t / "tools/places/plugin_places.py").write_text((ROOT / "tools/places/plugin_places.py").read_text())
    (t / "tools/places/verdicts.py").write_text((ROOT / "tools/places/verdicts.py").read_text())
    (t / "tools/questform").mkdir()
    (t / "tools/questform/__init__.py").write_text("")
    (t / "tools/questform/quest_table.py").write_text((ROOT / "tools/questform/quest_table.py").read_text())
    (t / "tools/places/refresh.py").write_text(
        "import json\n"
        "def deploy_faults(out): return []\n"
        "def current(*a, **k): return {}\n"
        "def stands(out, pid):\n"
        "    b = json.loads((out / 'plugin/build.json').read_text())\n"
        "    c = out / 'shards' / pid / 'check.json'\n"
        "    return c.exists() and json.loads(c.read_text()).get('esp_sha256') == b.get('esp_sha256')\n")
    # the deploy's check memoises these three readers (5c9b6ad6e); the fake tree gives them
    (t / "tools/places/build.py").write_text("def built_files(*a, **k): return {}\ndef checked_files(*a, **k): return {}\n")
    (t / "tools/places/worldparts.py").write_text("def stale(pid, esm): return []\n")
    (t / "tools/places/variant.py").write_text("def game_places(p): return ['camp', 'helstrom']\n")
    plug = t / "out/places/plugin"; plug.mkdir(parents=True)
    (plug / "ArgoniaNWPlaces.esp").write_bytes(b"esp")
    sha = hashlib.sha256(b"esp").hexdigest()
    (plug / "build.json").write_text(json.dumps({"esp_sha256": sha, "remade_this_run": {"camp": {}},
                                                 "all_places": ["camp", "helstrom"]}))
    for pid, res in checks.items():
        (t / "out/places/shards" / pid).mkdir(parents=True)
        (t / "out/places/shards" / pid / "check.json").write_text(json.dumps({"esp_sha256": sha, "results": res}))
    (t / "world.esm").write_bytes(b"w")
    r = subprocess.run([sys.executable, "-c", code, "world.esm", str(plug / "ArgoniaNWPlaces.esp")], cwd=t,
                       capture_output=True, text=True, env={"VERDICTS_OUT": str(t / "verdicts.json"), "PATH": "/usr/bin"})
    return r, json.loads((t / "verdicts.json").read_text())


GREEN = {"people": {"ok": True, "n": 0}, "streets": {"ok": True, "n": 0}}


def test_a_carried_over_place_with_a_red_check_holds_the_game_files_back(tmp_path):
    """Main at c750ef126: Helstrom carried over (not remade), its streets check red (5) against these game files."""
    r, table = _judge(tmp_path, {"camp": GREEN, "helstrom": {**GREEN, "streets": {"ok": False, "n": 5}}})
    assert r.returncode == 1 and "helstrom: its checks failed: streets 5" in r.stdout
    assert [p["place"] for p in table["places"]] == ["camp", "helstrom"]
    assert table["places"][1]["checks"]["streets"] == "red 5"


def test_a_red_check_other_than_faces_holds_the_game_files_back(tmp_path):
    """Main at 86d71008e: only a red faces check held game files back; Helstrom's red people check went through."""
    r, _ = _judge(tmp_path, {"camp": GREEN, "helstrom": {**GREEN, "people": {"ok": False, "n": 2}}})
    assert r.returncode == 1 and "helstrom: its checks failed: people 2" in r.stdout


def test_every_place_green_passes_with_its_table(tmp_path):
    r, table = _judge(tmp_path, {"camp": GREEN, "helstrom": GREEN})
    assert r.returncode == 0, r.stdout + r.stderr
    assert all(v == "green" for p in table["places"] for v in p["checks"].values())


def test_quest_rows_written_before_the_form_ids_row_read_green_when_the_seed_ran(tmp_path):
    from tools.questform.quest_table import rows
    (tmp_path / "out/questform-nw").mkdir(parents=True)
    (tmp_path / "out/questform-nw-verdicts.jsonl").write_text('{"quest": "", "check": "seed", "ok": true}\n')
    assert rows(tmp_path)[-1]["checks"]["form ids"] == "green"


def test_the_plans_owed_are_those_the_write_would_refuse_or_leave_out(monkeypatch, tmp_path):
    """2026-12-23: a nine minute run ended at the write for want of a plan of a place in Gideon's walking mesh group."""
    from tools.places import build as B, navgroup, plugin_places as PP, refresh as R
    for p in ("gideon", "giovesse", "helstrom", "camp"):
        (tmp_path / p).mkdir()
        (tmp_path / p / "place.json").write_text("{}")
    monkeypatch.setattr(B, "PLACES", tmp_path)
    monkeypatch.setattr(B, "unnamed_from_elsewhere", lambda *a: None)
    monkeypatch.setattr(B, "ids_stand", lambda pdir, sh: pdir.name != "camp")
    monkeypatch.setattr(navgroup, "group", lambda p, root, ring: ["gideon", "giovesse"])
    monkeypatch.setattr(R, "plan_stands", lambda root, out, p: p != "giovesse")
    assert PP.owed_plans({"all_places": ["camp", "helstrom", "gone"]}, ["gideon"]) == ["camp", "giovesse"]
