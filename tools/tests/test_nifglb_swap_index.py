"""The studio draws a base's alternate textures as the game does: by the 3D index (the shape's place among the mesh's
geometry blocks in file order), never by the shape's name alone (2026-12-11, the mangrove trial of Helstrom F131: the
maker's snow bark named for BSX_1 to BSX_4 landed in the game on the branch cards at indices 6 to 10, while the
studio showed it on the trunks)."""
from tools.places.assets import nifglb as M

# the white mangrove's mesh as the load order gives it (gkb-green-trees), its geometry blocks in file order
NAMES = ["BSX", "BSX_1", "BSX_2", "TundraDriftWood01", "BSX_3", "BSX_4", "Branch:0", "Branch:1_1", "Branch:1_2",
         "Branch:1_3", "Branch:1"]
SWAP = [{"shape": "BSX_1", "index": 6, "null": False, "textures": {"diffuse": "snow.dds", "normal": "snow_n.dds"}},
        {"shape": "BSX_2", "index": 7, "null": False, "textures": {"diffuse": "snow.dds", "normal": "snow_n.dds"}}]


def _shapes(order):
    return [{"name": n, "tex": ["own.dds", "own_n.dds"]} for n in order]


def test_a_swap_lands_on_the_shape_at_its_3d_index_whatever_its_name():
    dumped = list(reversed(NAMES))                       # the dump's order is not the file's
    head = {"shapes": _shapes(dumped)}
    ix = M.index_of_names(NAMES)
    nth = {}
    for s in head["shapes"]:
        k = s["name"]
        s["index3d"] = ix[(k, nth.get(k, 0))]
        nth[k] = nth.get(k, 0) + 1
    got = {s["name"]: s["tex"][0] for s in M.swapped(head["shapes"], SWAP)}
    assert got["Branch:0"] == "snow.dds" and got["Branch:1_1"] == "snow.dds"     # as the game draws it
    assert got["BSX_1"] == "own.dds" and got["BSX_2"] == "own.dds"


def test_without_indices_a_swap_is_matched_by_name():
    got = {s["name"]: s["tex"][0] for s in M.swapped(_shapes(NAMES), [dict(SWAP[0], index=None)])}
    assert got["BSX_1"] == "snow.dds"


def test_two_shapes_of_one_name_take_their_own_indices():
    ix = M.index_of_names(["a", "b", "a"])
    assert ix[("a", 0)] == 0 and ix[("a", 1)] == 2 and ix[("b", 0)] == 1
