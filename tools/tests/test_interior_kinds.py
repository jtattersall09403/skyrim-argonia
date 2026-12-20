from tools.places import interior_kinds as ik


def test_every_kind_has_a_family_with_a_reference():
    kinds = ik.tally()
    refs = ik.REPO / ".claude" / "skills" / "place-interiors" / "references"
    for name, k in kinds.items():
        assert k["family"] in ik.FAMILIES, name
        assert (refs / f"{k['family']}.md").exists(), k["family"]


def test_written_table_is_current():
    assert ik.OUT.read_text() == "\n".join(ik.table(ik.tally()))
