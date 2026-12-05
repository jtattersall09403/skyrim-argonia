"""A bundle is replaced whole (tools/places/bundle.py publish), and a linked-in one only loses its link."""
from tools.places import bundle


def test_publish_over_a_linked_bundle_drops_the_link_and_keeps_its_target(tmp_path):
    shared = tmp_path / "shared" / "b"
    shared.mkdir(parents=True)
    (shared / "x").write_text("shared")
    final = tmp_path / "lane" / "b"
    final.parent.mkdir()
    final.symlink_to(shared)
    tmp = tmp_path / "lane" / "b.tmp"
    tmp.mkdir()
    (tmp / "x").write_text("new")
    bundle.publish(tmp, final)
    assert (final / "x").read_text() == "new" and not final.is_symlink()
    assert (shared / "x").read_text() == "shared"


def test_a_lanes_one_place_plugin_never_replaces_the_full_one(tmp_path):
    import json

    from tools.places import publish as P
    lane, main = tmp_path / "lane", tmp_path / "main"
    for d, held in ((lane, ["helstrom"]), (main, ["helstrom", "jal-veesa"])):
        d.mkdir()
        (d / "build.json").write_text(json.dumps({"held": held}))
    assert not P.holds_all(lane, main)
    (lane / "build.json").write_text(json.dumps({"held": ["helstrom", "jal-veesa", "new"]}))
    assert P.holds_all(lane, main)
    assert P.holds_all(lane, tmp_path / "none")
