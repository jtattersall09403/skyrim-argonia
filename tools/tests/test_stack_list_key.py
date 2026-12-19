"""The mod list's key (stack.py list-key), which gates the play machine's mods step and the build VM's SKSE stage:
a row's prose leaves it alone; a row's archive, files, a new row or the load order move it."""
import json
import subprocess
import sys
from pathlib import Path

GB = Path(__file__).resolve().parents[2] / "infra" / "gpu-box"
sys.path.insert(0, str(GB))
import stack  # noqa: E402

DOC = {"_about": "x", "plugins": ["A.esp"], "mods": [
    {"id": "bmv", "group": "world", "sha256": "aa", "files": ["a"], "why": "w", "licence": "l"},
    {"id": "fc", "group": "play", "sha256": "bb", "author": "z"}]}


def edit(**rows):
    d = json.loads(json.dumps(DOC))
    for i, ch in rows.items():
        d["mods"][int(i[1:])].update(ch)
    return d


def test_prose_leaves_the_key():
    k = stack.list_key(DOC)
    assert stack.list_key({**DOC, "_about": "y"}) == k
    for f in ("why", "licence", "author", "name", "camera_note", "pick_note", "ai_clause", "permissions_evidence"):
        assert stack.list_key(edit(r0={f: "changed"})) == k, f
    assert stack.list_key({**DOC, "mods": DOC["mods"][::-1]}) == k   # row order is not content


def test_what_reaches_the_machine_moves_it():
    k = stack.list_key(DOC)
    assert stack.list_key(edit(r0={"sha256": "cc"})) != k
    assert stack.list_key(edit(r1={"files": ["b"]})) != k
    assert stack.list_key({**DOC, "plugins": ["A.esp", "B.esp"]}) != k
    assert stack.list_key({**DOC, "mods": DOC["mods"] + [{"id": "new", "sha256": "dd"}]}) != k


def test_cli_and_both_callers(tmp_path):
    f = tmp_path / "d.json"
    f.write_text(json.dumps(DOC))
    out = subprocess.run([sys.executable, str(GB / "stack.py"), "list-key", "-"], input=f.read_text(),
                         capture_output=True, text=True, check=True).stdout.strip()
    assert out == stack.list_key(DOC)
    root = GB.parents[1]
    assert "stack.py\" list-key -" in (root / "tooling" / "update_play_machine.sh").read_text()
    assert "stack.py\" list-key)" in (GB / "places_deploy.sh").read_text()
