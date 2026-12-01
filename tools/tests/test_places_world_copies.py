"""tools/places/draft_bundle.world_copies: the world file's copies of foreign bases are known to the catalogue under
their key in the world file, with the source's model, so a place row naming one resolves wherever it stands."""
import json

from tools.places import draft_bundle as D


def test_world_copy_takes_its_source_row(tmp_path):
    reg = tmp_path / "world_formids.json"
    reg.write_text(json.dumps({"ids": {
        "base": {"copy:3410F8:Cip.esp": "0x020B7B", "alttex:0377FB:BMN.esp:0": "0x002454",
                 "copy:999999:Gone.esp": "0x020B80"},
        "ground": {"copy:000D74:Flowers.esp": "0x010086"}}}))
    rows = {"Cip.esp:3410F8": {"key": "Cip.esp:3410F8", "model": "cip/totem.nif", "kind": "static"},
            "Flowers.esp:000D74": {"key": "Flowers.esp:000D74", "model": "f/f.nif", "kind": "plant"}}
    got = D.world_copies(rows, reg)
    assert set(got) == {"ArgoniaNewWorld.esm:020B7B", "ArgoniaNewWorld.esm:010086"}
    row = got["ArgoniaNewWorld.esm:020B7B"]
    assert row["model"] == "cip/totem.nif" and row["key"] == "ArgoniaNewWorld.esm:020B7B"
    assert row["copy_of"] == "Cip.esp:3410F8"
    assert rows["Cip.esp:3410F8"]["key"] == "Cip.esp:3410F8"          # the source row is left as it was


def test_a_row_the_catalogue_holds_is_kept(tmp_path):
    reg = tmp_path / "world_formids.json"
    reg.write_text(json.dumps({"ids": {"base": {"copy:3410F8:Cip.esp": "0x020B7B"}}}))
    rows = {"Cip.esp:3410F8": {"key": "Cip.esp:3410F8", "model": "a.nif"},
            "ArgoniaNewWorld.esm:020B7B": {"key": "ArgoniaNewWorld.esm:020B7B", "model": "b.nif"}}
    assert D.world_copies(rows, reg) == {}


def test_no_registry_no_rows(tmp_path):
    assert D.world_copies({}, tmp_path / "missing.json") == {}


def test_draft_check_bases_know_a_world_copy(tmp_path, monkeypatch):
    from tools.places.draft import io
    reg = tmp_path / "world_formids.json"
    reg.write_text(json.dumps({"ids": {"base": {"copy:3410F8:Cip.esp": "0x020B7B"}}}))
    cat = tmp_path / "bases.jsonl"
    cat.write_text(json.dumps({"key": "Cip.esp:3410F8", "model": "cip/totem.nif", "bounds": [[0, 0, 0], [1, 1, 1]]}) + "\n")
    monkeypatch.setattr(D, "WORLD_FORMIDS", reg)
    got = io.catalogue_bases({"ArgoniaNewWorld.esm:020B7B", "Cip.esp:3410F8"}, cat)
    assert got["ArgoniaNewWorld.esm:020B7B"]["model"] == "cip/totem.nif"
    assert got["Cip.esp:3410F8"]["key"] == "Cip.esp:3410F8"
