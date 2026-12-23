"""tools/newworld/world/reachable.py `load`: each plugin's part is kept by its file, so a new places plugin (every update
writes one) reads that plugin again and no other."""
from tools.newworld.world import reachable as R


def _cobj(name, out, never=False, ours=False):
    return {"plugin": name, "edid": out, "out": out, "bench": "pot", "ings": [("ing", 1)], "never": never, "ours": ours}


def test_only_the_plugin_that_changed_is_read_again(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    monkeypatch.delenv("ARGONIA_DRAFT_NOCACHE", raising=False)
    monkeypatch.delenv("ARGONIA_ROWCACHE_VERIFY", raising=False)
    monkeypatch.setattr(R, "db_items", set)
    data = R.REPO / "tools" / "tests" / "fixtures"      # inside the repository: a file under /tmp is no input
    van, ours = data / "_kept_a.txt", data / "_kept_b.txt"
    monkeypatch.setattr(R, "_plugins", lambda w, p: [("a.esm", str(van), False), ("b.esp", str(ours), True)])
    read = []

    def part(name, path, mine):
        read.append(name)
        placed = set(open(path).read().split())
        return {"recs": {"ing": {"sig": "INGR"}}, "bases": placed, "kywd": {"pot": R.COOKPOT},
                "cobjs": {"stew": _cobj(name, "stew", never=mine, ours=mine)}}
    monkeypatch.setattr(R, "_part", part)
    data.mkdir(exist_ok=True)
    try:
        van.write_text(""), ours.write_text("")
        items, cobjs = R.load()
        assert "ing" not in items and read == ["a.esm", "b.esp"]
        # our copy of another plugin's recipe: that plugin's stays the winner, and it is held off
        assert cobjs["stew"]["plugin"] == "a.esm" and cobjs["stew"]["never"] and cobjs["stew"]["held"]
        assert R.load() == (items, cobjs) and read == ["a.esm", "b.esp"]
        ours.write_text("ing")
        assert {"ing", "stew"} <= R.load()[0] and read == ["a.esm", "b.esp", "b.esp"]
    finally:
        van.unlink(missing_ok=True), ours.unlink(missing_ok=True)
