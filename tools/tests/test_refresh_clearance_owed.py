"""Clear rows the shared test's pass changed are owed to the place's agent, never dropped when its tree is reset."""
import subprocess

from tools.places import refresh as R


def test_changed_clear_rows_become_a_patch_a_red_row_and_a_wake(tmp_path, monkeypatch, capsys):
    repo, state = tmp_path / "r", tmp_path / "state"
    (repo / "newworld/places/p").mkdir(parents=True)
    (repo / "newworld/places/p/clear.jsonl").write_text('{"id": "a"}\n')
    g = ["git", "-C", str(repo), "-c", "user.email=a@b", "-c", "user.name=a"]
    subprocess.run(g + ["init", "-q"], check=True)
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-qm", "b"], check=True)
    monkeypatch.setenv("READY_IN_TREE", "1")
    assert R.owe_clearance("p", repo, state) is None                       # nothing changed: nothing owed
    (repo / "newworld/places/p/clear.jsonl").write_text('{"id": "a"}\n{"id": "b"}\n')
    out = R.owe_clearance("p", repo, state)
    assert out and '+{"id": "b"}' in out.read_text()
    assert "p: the world moved under it: clearance rows changed, owed to its place agent" in capsys.readouterr().out
    assert "clearance rows changed" in (state / "agent-wake-pending").read_text()
    monkeypatch.delenv("READY_IN_TREE")
    assert R.owe_clearance("p", repo, state) is None                       # in a lane its agent commits its own
