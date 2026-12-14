"""A model whose material holds NaN floats (an unset emissive colour: Beyond Skyrim's cyrbrumawallroof.nif) still
converts: nifdump writes a non-finite float as 0, and a placeholder cached from the old unreadable header is
read again."""
import pytest

from tools.places import assets
from tools.places.assets import nifglb


def test_a_cached_header_failure_is_stale():
    assert assets.stale({"placeholder": True, "why": "JSONDecodeError: Expecting value: line 1 column 1198"})
    assert not assets.stale({"placeholder": True, "why": "MeshError: no drawable shape"})


def test_bruma_wall_roof_converts():
    if not nifglb.NIFDUMP.exists():
        pytest.skip("nifdump not built")
    try:
        from tools.places.assets.resolve import Resolver
        raw = Resolver().read("meshes\\bscyrodiil\\architecture\\bruma\\exterior\\walls\\cyrbrumawallroof.nif")
    except Exception:  # noqa: BLE001 - the candidate's files are not on this machine
        raw = None
    if not raw:
        pytest.skip("Beyond Skyrim Bruma's meshes are not on this machine")
    shapes = nifglb.dump(raw)["shapes"]
    assert sum(s["tris"] for s in shapes) == 712
