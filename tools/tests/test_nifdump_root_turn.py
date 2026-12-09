"""The studio reads a model as the game draws it: the root node's own transform is dropped, since the game sets
the root to the reference's place and turn. ShipTrapdoor01's root turns a quarter about x; its record's OBND
([-57,0,-52]..[57,10,52]) and every Bethesda floor placement (x 1.57) read the leaf without that turn."""
import numpy as np
import pytest

from tools.places.assets import nifglb


def test_ship_trapdoor_stands_on_edge_as_its_obnd():
    if not nifglb.NIFDUMP.exists():
        pytest.skip("nifdump not built")
    try:
        from tools.places.assets.resolve import Resolver
        raw = Resolver().read("meshes\\dungeons\\ship\\shiptrapdoor01.nif")
    except Exception:  # noqa: BLE001 - no game files on this machine
        raw = None
    if not raw:
        pytest.skip("Skyrim's meshes are not on this machine")
    b = np.array(nifglb.bounds(nifglb.drawable(nifglb.dump(raw))))
    obnd = np.array([[-57, 0, -52], [57, 10, 52]], float)
    assert np.abs(b - obnd).max() < 1.5, b.round(1).tolist()
