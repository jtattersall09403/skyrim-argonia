"""The Eye of Argonia's made models (tools/newart/eye.py): the stone is a cut stone inside its size and triangle bars
with every facet its own vertices; its colours are the glass copy's reds and the real Eye's amber with the dark slit;
the item file nifitem reads round-trips its counts. Building the models needs the player's own held garnet and is
the deploy's (places_deploy.sh), skipped here."""
import struct

import numpy as np

from tools.newart import eye


def test_the_stone_is_cut_to_its_bars():
    V, I = eye.stone()
    lo, hi, (cl, ch) = eye.BARS["stone"]
    assert lo <= len(I) <= hi
    size = np.ptp(V, 0) / eye.U * 100
    assert cl <= size.max() <= ch and size[2] < size[0] < size[1]     # long along Y, thin along Z
    assert len(V) == 3 * len(I)                                       # flat facets: no vertex shared
    n = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]])
    c = V[I].mean(1)
    assert (np.einsum("ij,ij->i", n, c) > 0).all()                     # every facet faces out


def test_the_glass_copy_is_red_and_the_eye_amber_with_its_slit():
    V, _ = eye.stone()
    g = eye.stone_colours(V, eye.MODELS["glasseye"], "body")
    assert (g[:, 0] > 3 * g[:, 1]).all()
    e = eye.stone_colours(V, eye.MODELS["eye"], "body")
    dark = (e[:, :3].sum(1) < 0.3)
    assert 0 < dark.sum() < len(V) / 2                                # the slit, and only the slit


def test_the_item_file_carries_its_counts():
    V, I = eye.stone()
    b = eye._shape(V, np.zeros((len(V), 2)), I, np.ones((len(V), 4)), ("argonia\\eye\\x.dds", ""))
    nv, nt, flags = struct.unpack_from("<III", b)
    assert (nv, nt, flags) == (len(V), len(I), 2)
    assert len(b) == 12 + 2 + len("argonia\\eye\\x.dds") + 2 + len(V) * (12 + 8 + 16) + len(I) * 6
