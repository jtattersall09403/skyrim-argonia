"""A made bed or seat marked as the game marks its own (tools/places/ware/use.py)."""
import math

import pytest

from tools.places.ware.use import use_of

BED = dict(kind="bed", form="x:Bed", enter=[dict(side="+x"), dict(side="-x")], lie=dict(z=.52, head="-y", pillow=[0, -.88], size=[.74, 1.84]))


def test_a_bed_as_the_common_bed_is_marked():
    u = use_of(BED)
    (x, y, z, h, kind, bits), = u["markers"]
    assert u["sig"] == "FURN" and u["copy"] == "Skyrim.esm:030091"
    assert (round(x), round(z, 1), kind, bits) == (0, 37.1, 2, 12) and abs(y + 11.18) < 1 and math.isclose(h, 0, abs_tol=1e-6)      # commonbed01.nif: 0, -11.18, 37.09, 0


def test_the_head_at_the_other_end_turns_the_sleeper():
    (x, y, _z, h, *_), = use_of({**BED, "lie": {**BED["lie"], "head": "+y", "pillow": [0, .74]}})["markers"]
    assert math.isclose(abs(h), math.pi) and 0 < y < 2


def test_a_mat_is_a_bedroll():
    u = use_of({**BED, "lie": {**BED["lie"], "z": .12}})
    assert u["copy"].endswith("01899D") and u["markers"][0][2] == pytest.approx(8.4)


@pytest.mark.parametrize("at,sides,copy,bits", [
    ([[0, 0]], ["-y", "+x", "-x"], "02EC1C", 13), ([[0, 0]], ["-y"], "06B691", 1),
    ([[-.36, 0], [.36, 0]], ["-y"], "0C2A00", 1), ([[-.36, 0], [.36, 0]], ["-y", "+y"], "0A4AD6", 3),
                                                   ([[0, 0]], ["-y", "+y", "+x", "-x"], "02EC1C", 13)])
def test_a_seat_takes_the_record_marked_as_it_is(at, sides, copy, bits):
    u = use_of(dict(kind="seat", form="x", enter=[dict(side=s) for s in sides], sit=dict(z=.45, at=at, faces="-y")))
    assert u["copy"].endswith(copy) and len(u["markers"]) == len(at) and {m[5] for m in u["markers"]} == {bits}
    assert all(math.isclose(abs(m[3]), math.pi) and m[4] == 1 for m in u["markers"])      # looks to -y


def test_a_row_that_does_not_say_how_it_is_used_is_sent_back():
    with pytest.raises(ValueError, match="lie"):
        use_of({k: v for k, v in BED.items() if k != "lie"})
    assert use_of(dict(kind="table")) == {}


def test_our_own_beds_lie_head_to_pillow():
    pieces = pytest.importorskip("tools.places.ware.pieces", reason="the kit's geometry is not here")
    for n, pillow in (("ReedPallet", .735), ("ReedPalletBlue", .735), ("ReedPalletPlain", .735), ("NarrowBed", .737), ("FineNarrowBed", .737)):
        if n not in pieces.PIECES:
            continue
        (_x, y, _z, h, *_), = pieces.PIECES[n]["markers"]
        assert math.cos(h) == pytest.approx(-1) and pillow - y / 70 == pytest.approx(.73, abs=.02), n
