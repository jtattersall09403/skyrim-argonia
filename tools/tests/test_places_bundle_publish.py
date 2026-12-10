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
