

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


def test_the_faces_key_moves_with_people_only(tmp_path, monkeypatch):
    """Any place file (refs, owed lists, form ids) remade every face (ask:narrow-staleness, 2026-12-18): the key reads
    each place's people as planned and its people rows, nothing else of a place."""
    import json
    from tools.places import faces as F
    out = tmp_path / "out"
    (out / "plugin").mkdir(parents=True)
    (out / "plugin" / "build.json").write_text(json.dumps({"all_places": ["a"]}))
    (out / "shards" / "a").mkdir(parents=True)
    plan = {"people": {"npcs": [{"id": "x"}]}, "refs": [1]}
    (out / "shards" / "a" / "plan.json").write_text(json.dumps(plan))
    monkeypatch.setattr(F, "ROOT", tmp_path)
    k0 = F.inputs(out)
    plan["refs"] = [1, 2]   # a place change that reaches no face
    (out / "shards" / "a" / "plan.json").write_text(json.dumps(plan))
    assert F.inputs(out) == k0
    plan["people"]["npcs"].append({"id": "y"})
    (out / "shards" / "a" / "plan.json").write_text(json.dumps(plan))
    assert F.inputs(out) != k0
    k1 = F.inputs(out)
    (tmp_path / "newworld/sources/people").mkdir(parents=True)
    (tmp_path / "newworld/sources/people/a.json").write_text('{"people": []}')
    assert F.inputs(out) != k1


def test_the_deploy_keys_faces_by_people_not_the_place_folders():
    from pathlib import Path
    sh = (Path(__file__).resolve().parents[2] / "infra/gpu-box/places_deploy.sh").read_text()
    fn = sh[sh.index("faces_in() {"):sh.index("faces_key=$(faces_in)")]
    assert "tools.places.faces inputs" in fn and "newworld/places" not in fn
