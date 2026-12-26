"""What a city's own session made for its rooms, taken in as things people use (tools/places/ware/made.py)."""
import json
from pathlib import Path
from types import SimpleNamespace

from tools.navmesh import nif_bounds
from tools.places import own_bases
from tools.places.placing import furnish
from tools.places.ware import build, made

BED = dict(kind="bed", form="made:tsonac:Bed-Pole", model="ARGTsoInBedPole", enter=[dict(side="+x"), dict(side="-x")],
           lie=dict(z=.52, head="-y", pillow=[0, -.88], size=[.74, 1.84]))


def test_a_form_says_whose_it_is():
    assert made.of("made:tsonac:Bed-Pole") == ("tsonac", "Bed-Pole") and made.of("thorn:FurnitureDresBed") == ("thorn", "FurnitureDresBed")
    assert made.of("ware:NarrowBed") is None and made.of("Skyrim.esm:030091") is None


def test_a_made_bed_is_marked_and_gets_a_base_that_copies_the_games_bed(tmp_path, monkeypatch):
    f = tmp_path / "argonia-tsonac/meshes/Argonia/Tsonac/ARGTsoInBedPole.nif"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"a model")
    statics = tmp_path / "kit_statics.json"
    statics.write_text("{}")
    monkeypatch.setattr(nif_bounds, "bounds", lambda data: dict(lo=[-35, -70, 0], hi=[35, 70, 60]))
    monkeypatch.setattr(build, "seated", lambda data, marks: data + b" BSFurnitureMarkerNode")
    monkeypatch.setattr(own_bases, "KIT_STATICS", {})
    monkeypatch.setattr(own_bases, "PACK_STATICS", {})
    pieces = {"pole bed": BED, "stone bed": dict(BED, form="made:tsonac:Bed-Stone", model="ARGTsoInBedStone")}
    key, lost = made.take_in(pieces, tmp_path, statics)
    row = json.loads(statics.read_text())[key["pole bed"]]
    assert row["sig"] == "FURN" and row["copy"] == "Skyrim.esm:030091" and "did not come" in lost["stone bed"]
    was = f.read_bytes()
    assert was.endswith(b"MarkerNode") and made.take_in(pieces, tmp_path, statics)[0] == key and f.read_bytes() == was      # marked once


def test_a_rack_is_made_solid_at_its_boards_once_for_each_model(tmp_path):
    """Jars fell ten centimetres through a rack whose solids were slabs at other heights than its drawn boards."""
    folder = tmp_path / "argonia-town/meshes/Argonia/Town"
    folder.mkdir(parents=True)
    rack, tray = folder / "Rack.nif", folder / "Tray.nif"
    rack.write_bytes(b"slabs")
    tray.write_bytes(b"tray")
    asked = []

    def run(cmd, **_k):
        out, names = Path(cmd[3]), cmd[4:]
        asked.append(names)
        out.mkdir()
        if "Rack" in names:
            (out / "Rack.nif").write_bytes(b"boards")
        return SimpleNamespace(returncode=int("Tray" in names), stdout="Tray: STILL: 2 of 9 spots\n" if "Tray" in names else "", stderr="")
    assert made.bear([rack, tray], tmp_path / "kit", run) == {"Tray": "2 of 9 spots"} and rack.read_bytes() == b"boards"
    assert made.bear([rack], tmp_path / "kit", run) == {} and asked == [["Rack", "Tray"]]         # read once
    rack.write_bytes(b"changed")
    made.bear([rack], tmp_path / "kit", run)
    assert asked[1:] == [["Rack"]] and [f.name for f in (tmp_path / "argonia-town").iterdir() if f.is_dir()] == ["meshes"]


def test_a_bed_in_a_berth_stands_as_near_its_box_as_the_real_walls_let_it():
    near = furnish._eased(dict(put=dict(fills="berth-1")), [1.0, 2.0, 0.0, 90.0])
    assert near[0][2:] == [0.0, 90.0] and max(abs(x - 1) for x, *_ in near) < .37 and abs(near[0][0] - 1) + abs(near[0][1] - 2) < .031
    assert furnish._eased(dict(put=dict(against="n")), [1, 2, 0, 0]) == []


def test_every_face_of_a_made_piece_faces_out():
    """Split logs were wound inside out: the game drew them as holes, twelve rooms over."""
    import numpy as np

    from tools.places.ware.build import faced_out
    from tools.tests.placing_kit import box
    t = np.asarray(box(-0.5, -0.5, 0.0, 0.5, 0.5, 1.0), float).reshape(-1, 3, 3)
    t[[2, 7]] = t[[2, 7]][:, [0, 2, 1]]                      # two of its twelve wound the other way
    n = np.repeat(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, None], 3, 1)
    got, said = faced_out({"oak": np.concatenate([t, n, np.zeros((12, 3, 2))], 2).reshape(-1, 8)}, 4000)
    v = got["oak"].reshape(12, 3, 8)
    face = np.cross(v[:, 1, :3] - v[:, 0, :3], v[:, 2, :3] - v[:, 0, :3])
    assert (np.einsum("ij,ij->i", face, v[:, :, :3].mean(1) - [0, 0, 0.5]) > 0).all() and said == {"oak": 1.0}
    assert (np.einsum("ij,ij->i", face, v[:, 0, 3:6]) > 0).all()


def test_the_things_on_the_cloak_rail_hang_beside_each_other(monkeypatch):
    """The satchel's strap and flap came through the shirt beside it, in every room that has the rail."""
    from types import SimpleNamespace as N

    from tools.places.ware import pieces
    spans = []
    monkeypatch.setattr(pieces, "cloth", lambda f, m, rows, depth: spans.append((min(p[0] for r in rows for p in r), max(p[0] for r in rows for p in r))))
    monkeypatch.setattr(pieces, "strap", lambda f, m, pts, *a: spans.append((min(p[0] for p in pts), max(p[0] for p in pts))))
    box = lambda m, x, y, z, w, *a: spans.append((x - w / 2, x + w / 2)) if m == "smoked" else None      # noqa: E731
    pieces.cloak_rail(N(box=box, beam=lambda *a, **k: None, turn=lambda *a: None))
    cloak, shirt, *bag = spans
    assert cloak[1] < shirt[0] and shirt[1] < min(a for a, _ in bag) and len(bag) == 3


def test_what_shuts_with_a_door_or_a_lid_opens():
    """His ruling: every chest opens. Thorn's coffers were statics, and nothing came up over them."""
    from tools.places import kit_intake, kit_table
    says = lambda kit: kit_intake.opens(dict(sig="STAT", kit=kit)).get("name")  # noqa: E731
    assert [says(k) for k in ("ARGThoFurnitureThornCoffer", "ARGThoFurnitureThornWardrobe", "ARGDreDunLowCupboard", "ARGGidFurnDrawerCabinet")] == \
        ["Chest", "Wardrobe", "Cupboard", "Cupboard"]
    assert not any(says(k) for k in ("ARGThoWinePress", "ARGTowChestLid", "ARGThoFurnitureReedCupboard", "ARGThoWardrobeDoor"))
    assert not [k for k, r in kit_table.read().items() if kit_intake.opens(r)]
