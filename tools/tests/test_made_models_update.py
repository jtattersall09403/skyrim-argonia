"""Made models are not changed under an update of the play machine: a writer is refused, a swap waits."""
import pytest

from tools.places.assets import resolve as R


def test_a_writer_is_refused_while_an_update_reads_and_a_folder_beside_is_free(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    monkeypatch.setattr(R, "HOME", tmp_path)
    live = tmp_path / ".argonia" / "derived"
    R.to_write(live)
    (tmp_path / "play-machine-updating").touch()
    with pytest.raises(SystemExit, match="kit_intake swap"):
        R.to_write(live)
    R.to_write(tmp_path / "beside")


def test_a_swap_waits_for_the_updates_end_and_sets_only_what_differs(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path))
    monkeypatch.setattr(R, "HOME", tmp_path)
    live, beside, mark = tmp_path / ".argonia" / "derived", tmp_path / "beside", tmp_path / "play-machine-updating"
    for root, words in ((live, ("old", "same")), (beside, ("new", "same"))):
        for name, w in zip("ab", words):
            f = root / "argonia-x" / "meshes" / f"{name}.nif"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(w)
    mark.touch()
    waits = []

    def sleep(s):
        assert (live / "argonia-x/meshes/a.nif").read_text() == "old"
        waits.append(s)
        mark.unlink()
    monkeypatch.setattr(R.time, "sleep", sleep)
    assert R.swap(beside, live) == 1 and waits and (live / "argonia-x/meshes/a.nif").read_text() == "new"
