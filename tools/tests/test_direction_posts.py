"""A direction post at a fork of a place's ways (sign-palette.json kind `direction-post`): each arm placed names its own
way under the crosshair (the ref's `shown`), each name one named activator, and the arm's board is drawn in the post's
plain wood, never the town Journey to Baan Malur painted on it."""
from tools.places import own_bases

POST, ARM = "Black Marsh.esm:23298A", "Journey to Baan Malur.esp:15B32D"
PAINTED = [{"shape": "RoadSignCity01:0", "index": 0, "txst": "Journey to Baan Malur.esp:15B32C",
            "edid": "BaanMalurSignTexture", "textures": {"diffuse": "textures/morrowind/pancake/signs/baanmalursign01.dds"}}]


def test_the_arm_is_drawn_in_plain_wood():
    got = own_bases.alt_tex(ARM, PAINTED)
    assert got[0]["textures"]["diffuse"] == "textures/sheogorad/dagon fel/woodpost02.dds"
    assert got[0]["txst"] != PAINTED[0]["txst"] and got[0]["shape"] == "RoadSignCity01:0"


def test_each_arm_names_its_own_way(monkeypatch):
    monkeypatch.setattr(own_bases, "named_model", lambda k: ("m.nif", [[0, 0, 0], [1, 1, 1]],
                                                             own_bases.alt_tex(k, PAINTED) if k == ARM else []))
    refs = [{"base": ARM, "shown": "To the Hist Square"}, {"base": ARM, "shown": "To the Xanmeer"},
            {"base": ARM, "shown": "To the Hist Square"}, {"base": POST}]
    out = own_bases.plan_own(refs, lambda n: "P:" + n, "helstrom")
    acts = {o["name"]: o for o in out if o["kind"] == "modelactivator"}
    assert set(acts) == {"To the Hist Square", "To the Xanmeer", "Signpost"}
    assert refs[0]["base"] == refs[2]["base"] == acts["To the Hist Square"]["fk"] != refs[1]["base"]
    assert refs[3]["base"] == acts["Signpost"]["fk"]
    assert len({o["edid"] for o in acts.values()}) == 3
    txst = [o for o in out if o["kind"] == "txst"]
    assert len(txst) == 1 and txst[0]["diffuse"].endswith("woodpost02.dds")
    assert acts["To the Xanmeer"]["swaps"] == [["RoadSignCity01:0", 0, txst[0]["fk"]]]


def test_a_shown_name_on_another_piece_is_ignored():
    key = next(k for k in own_bases.NAMED if k not in own_bases.BY_REF)
    assert own_bases.own_name(key, {"shown": "To nowhere"}) == own_bases.NAMED[key]
