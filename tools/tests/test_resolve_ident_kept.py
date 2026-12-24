"""A path's ident is looked up once a process (Helstrom's streets check asked 10,935 times, 27 s of folder walks);
a path made on asking is looked up every time."""
from tools.places.assets import resolve as R


def test_ident_kept_per_path_but_made_on_ask(monkeypatch):
    r = R.Resolver.__new__(R.Resolver)
    r._idents, r.derived, r._remade = {}, None, 0
    calls = []
    monkeypatch.setattr(R.Resolver, "_ident", lambda self, k: calls.append(k) or ("bsa", "x", 1))
    r.ident("meshes\\a.nif")
    r.ident("meshes\\a.nif")
    r.ident(R.MADE_ON_ASK + "a.dds")
    r.ident(R.MADE_ON_ASK + "a.dds")
    r.ident(R.STILL_ON_ASK[0] + "b.nif")
    r.ident(R.STILL_ON_ASK[0] + "b.nif")
    assert calls.count("meshes\\a.nif") == 1 and calls.count(R.MADE_ON_ASK + "a.dds") == 2
    assert calls.count(R.STILL_ON_ASK[0] + "b.nif") == 2


def test_a_model_made_after_it_was_asked_for_is_found(tmp_path):
    r = R.Resolver(stack=tmp_path / "stack", data=tmp_path / "data", asset_mods=tmp_path / "mods", derived=tmp_path / "derived")
    f = tmp_path / "derived" / "argonia-x" / "meshes" / "New" / "a.nif"
    assert r.ident("meshes\\new\\a.nif") is None
    f.parent.mkdir(parents=True)
    f.write_bytes(b"1")
    R.remade(tmp_path / "derived")
    assert r.ident("meshes\\new\\a.nif")[1] == str(f)
    f.write_bytes(b"22")
    R.remade(tmp_path / "derived")
    assert r.ident("meshes\\new\\a.nif")[2] == 2        # made again in place: the new one, never the kept one
