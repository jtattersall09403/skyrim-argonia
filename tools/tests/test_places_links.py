"""A row that follows a row the place does not hold is said before the build meets it."""
import json

from tools.places import links


def test_a_parent_the_place_does_not_hold_is_found(tmp_path):
    d = tmp_path / "p" / "spaces" / "exterior"
    d.mkdir(parents=True)
    rows = [{"id": "p.a", "enable_parent": {"ref": "p.gone", "flags": "0"}}, {"id": "p.b", "linked": [{"ref": "p.a"}]},
            {"id": "p.c", "enable_parent": {"ref": "Skyrim.esm:0C3E41"}}, {"id": "p.d", "removed": True},
            {"id": "p.e", "linked": [{"ref": "p.d"}]}]
    (d / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    got = links.problems("p", tmp_path)
    assert [g.split(":")[0] for g in got] == ["p.a", "p.e"]
