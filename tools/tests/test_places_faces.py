

def test_a_bake_made_during_an_update_goes_back_to_the_checks_folder(tmp_path):
    """Every update deleted 8 baked Helstrom faces and baked them again (865 s and 906 s): the bake went into the
    checked game files' copy and never back to the folder the next check builds from."""
    import json
    from tools.places import faces as F
    src, dst = tmp_path / "seal/argonia-faces", tmp_path / "shared/argonia-faces"
    fk = "ArgoniaNWPlaces.esp:0119B0"
    for p in F.pair(fk):
        (src / p).parent.mkdir(parents=True, exist_ok=True); (src / p).write_bytes(b"baked")
    (src / "stamps.json").write_text(json.dumps({"bake:" + fk: "SIG"}))
    dst.mkdir(parents=True); (dst / "stamps.json").write_text(json.dumps({"other": "x"}))
    assert F.share_baked(src, dst) == [fk]
    e = {"kind": "bake", "bake": fk, "sig": "SIG", "dst": F.pair(fk)}
    assert F._baked_ok(e, dst, F._stamps(dst)) and F.bake_list([e], dst.parent) == {}
    assert F.share_baked(src, dst) == []
