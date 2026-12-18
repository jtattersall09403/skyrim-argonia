"""The navmesh check's per-cell memo: a part is computed once for the same inputs, again when they move, and the
memo keeps only the parts the last check used."""
from tools.navmesh.memo import Memo


def test_a_cells_part_is_read_back_while_its_inputs_stand(tmp_path):
    calls = []
    m = Memo(tmp_path, "t", b"code")
    assert m.get(m.key(b"rec", 1, 2), lambda: calls.append(1) or "a") == "a"
    m.save()
    m = Memo(tmp_path, "t", b"code")
    assert m.get(m.key(b"rec", 1, 2), lambda: calls.append(1) or "b") == "a"
    assert m.get(m.key(b"moved", 1, 2), lambda: calls.append(1) or "c") == "c"
    m.save()
    assert len(calls) == 2
    m = Memo(tmp_path, "t", b"other code")
    assert m.get(m.key(b"rec", 1, 2), lambda: "d") == "d"
    m.save()
    assert len(Memo(tmp_path, "t", b"other code").old) == 1
