"""The studio's walking mesh says it is from the last build when the place files are newer; it never blocks the place."""

from tools.places import navexport


def test_a_walking_mesh_of_other_place_files_is_from_the_last_build(tmp_path, monkeypatch):
    """By content, never by time: it is of the place as it is built, and behind only while the files say something else."""
    from tools.places import built
    said = {}
    monkeypatch.setattr(built, "behind", lambda pdir, shard: said.get(str(shard), []))
    exp = tmp_path / "out/nav/p.json"
    assert not navexport.older_than_files(exp, tmp_path / "p")
    said[str(tmp_path / "out/shards/p")] = ["room:p-hall: p.CHAIR"]
    assert navexport.older_than_files(exp, tmp_path / "p")
