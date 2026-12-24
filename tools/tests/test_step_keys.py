"""No step of the shared test is keyed by a tool's source or by a temporary path (owner, chat, 2026-12-14: a change to
the place builder's code remade all seven places, 53 min: "this should never have happened, or anything that shape").
A step's code is keyed by its declared output version (tools/output_versions.json) alone."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEPLOY = ROOT / "infra/gpu-box/places_deploy.sh"
# input_key calls that are no step's output key: the failure memo retries a failed plan when the place tools change
# (it never remakes a green place), and the machine steps' stamp is of what is copied onto the play machine
NOT_STEP_KEYS = ("fail_key=", "lay_key=")


def _calls() -> list[str]:
    text = DEPLOY.read_text().replace("\\\n", " ")
    return [ln for ln in text.splitlines() if "input_key " in ln and not ln.lstrip().startswith("#")
            and "input_key()" not in ln]


def test_every_step_key_declares_its_output_version():
    for ln in _calls():
        if any(n in ln for n in NOT_STEP_KEYS) or "made_key()" in ln:
            continue
        assert re.search(r"input_key \"?@", ln), f"a step key with no declared output version: {ln.strip()}"


def test_no_step_key_names_tool_code_or_traced_imports():
    for ln in _calls():
        if any(n in ln for n in NOT_STEP_KEYS):
            continue
        assert "traced" not in ln, ln.strip()
        assert not re.search(r"\btools/\S+\.(py|cs|sh)\b", ln), f"a tool's source in a step key: {ln.strip()}"
    assert "traced " not in DEPLOY.read_text().split("made_key()")[1].split("\n")[1]


def test_versioned_key_excludes_tool_source_and_lists_no_temp_path(tmp_path):
    staged = tmp_path / "x.esp"
    staged.write_bytes(b"abc")
    kd = tmp_path / "keys"
    sh = (f'cd {ROOT}; DEPLOY_KEY_DIR={kd}; . infra/gpu-box/deploy_keys.sh; '
          f'k=$(input_key @scenes {staged} -- tools/questform); cat "$KEY_DIR/inputs/$k.txt"')
    out = subprocess.run(["bash", "-c", sh], capture_output=True, text=True, check=True).stdout
    assert str(tmp_path) not in out and "staged/x.esp" in out
    assert "version scenes-v" in out
    assert not re.search(r"\.(py|cs|sh)$", out, re.M), "tool source in a versioned key"


def test_place_plan_and_checks_keyed_by_version():
    from tools.places import build as B, check as C
    assert B.code_key().startswith("places-plan-v")
    assert not hasattr(B, "_build_src") and not hasattr(B, "_make_code_key")
    assert C.check_code_key().startswith("places-check-v")
    assert all(v.startswith("places-check:") for v in C.check_codes().values())


def test_a_tool_change_with_no_bump_is_named_unless_it_says_output_none():
    from tools import output_versions as V
    assert V.unbumped(["tools/places/build.py"], "fix a typo") == ["places-plan: tools/places/build.py"]
    assert V.unbumped(["tools/places/build.py", "tools/output_versions.json"], "") == []
    assert V.unbumped(["tools/places/build.py"], "x\n\nOutput: none - a log line only\n") == []
    assert V.unbumped(["newworld/places/helstrom/place.json"], "") == []


def test_build_code_for_one_kind_of_place_stales_that_kind_alone(tmp_path, monkeypatch):
    """2026-12-24: a change of the walking mesh in a wreck's rooms bumped nothing (a bump of places-plan remakes every
    place), `build` said "unchanged" and only --force remade the wreck. Code that reaches one kind of place has a
    version of its own, in the keys of that kind's places alone."""
    import json
    from tools import output_versions as V
    from tools.places import build as B
    table = V.table()

    def place(name, kind="", rooms=True, people=False):
        d = tmp_path / name
        for s in ("exterior", *(["hold"] if rooms else [])):
            (d / "spaces" / s).mkdir(parents=True)
        (d / "place.json").write_text(json.dumps({"kind": kind}))
        (d / "people.jsonl").write_text('{"id": "a"}\n' if people else "")
        return d
    wreck, camp, town, kit = place("wreck"), place("camp", rooms=False), place("town", people=True), place("kit", "kit", people=True)
    before = {d.name: B.kind_versions(d) for d in (wreck, camp, town, kit)}
    assert before == {"wreck": [V.version("places-empty-rooms")], "camp": [], "town": [], "kit": [V.version("places-kit-mesh")]}
    table["places-empty-rooms"]["version"] += 1
    monkeypatch.setattr(V, "table", lambda: table)
    assert [d.name for d in (wreck, camp, town, kit) if B.kind_versions(d) != before[d.name]] == ["wreck"]
    src = (ROOT / "tools/places/build.py").read_text()
    assert "kind_versions(pdir)" in src[src.index("def place_key("):src.index("def rooms_of_nobody(")]


def test_an_unchanged_plan_says_when_the_build_code_was_edited_since(tmp_path, monkeypatch):
    import json
    from tools.places import build as B
    assert B.code_moved(tmp_path) == ""                      # a plan from before the list says nothing
    monkeypatch.setattr(B, "code_files", lambda: {"tools/places/build.py": "new", "tools/places/voices.py": "v"})
    (tmp_path / "code.json").write_text(json.dumps({"tools/places/build.py": "new", "tools/places/voices.py": "v"}))
    assert B.code_moved(tmp_path) == ""
    (tmp_path / "code.json").write_text(json.dumps({"tools/places/build.py": "old", "tools/places/voices.py": "v"}))
    said = B.code_moved(tmp_path)
    assert "tools/places/build.py" in said and "voices" not in said and "output_versions.json" in said


def test_a_green_check_stands_on_a_newer_plugin_and_a_red_one_does_not(tmp_path, monkeypatch):
    """2026-12-14: a Helstrom-only change rechecked six other places (about 50 s each): the one plugin's hash moved."""
    import json
    from tools.places import handover, refresh as F
    shard = tmp_path / "shards" / "a"
    shard.mkdir(parents=True)
    monkeypatch.setattr(handover, "current_check", lambda root, out, pid: (None, True, "current"))
    (shard / "check.json").write_text(json.dumps({"esp_sha256": "old", "results": {"x": {"ok": True}}}))
    assert F.current(tmp_path, tmp_path, "a", "new")[0]
    (shard / "check.json").write_text(json.dumps({"esp_sha256": "old", "results": {"x": {"ok": False}}}))
    assert not F.current(tmp_path, tmp_path, "a", "new")[0]
    assert F.current(tmp_path, tmp_path, "a", "old")[0]


def test_the_places_view_reads_paths_set_before_it():
    """2026-12-14: the view read $quests before it was set: under set -u it printed nothing, so the scenes' key held no
    part of the places plugin."""
    src = DEPLOY.read_text()
    assert src.index("quests=out/ArgoniaQuests.esp") < src.index("view() {")
    assert "sha256sum < \"$esp\"" in src[src.index("view() {"):src.index("view() {") + 900]


def test_the_early_quests_run_has_every_variable_it_reads(tmp_path):
    """2026-12-14: the early run stopped on `held: unbound variable` and the quests ran in turn after the checks."""
    src = DEPLOY.read_text()
    early = src.index('if [ "${early:-0}" = 1 ]')
    for var in ("held=", "quests=", "scenes=", "esp=", "esm="):
        assert src.index(var) < early, var
