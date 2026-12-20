"""A room shell's wall or partition running through a bed is a cut even where the shell has no point inside the
bed's thin solid (2026-12-20: Gideon's kit rooms, beds with a timber, chimney or partition through them read 0: the
wall's depth was measured and then dropped when no shell point lay inside the bed's frame)."""
import numpy as np

from tools.places import interiors, shape, xform


def _reg(name, boxes):
    t = np.concatenate([np.asarray(shape.box_tris(lo, hi), float).reshape(-1, 3, 3) for lo, hi in boxes])
    shape.register(name, t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3))
    v = t.reshape(-1, 3)
    return {"id": name, "model": name, "m": xform.matrix([0, 0, 0], [0, 0, 0], 1.0), "lo": v.min(0).tolist(),
            "hi": v.max(0).tolist(), "kind": "static"}


BED = [([-300, -98, 40], [-120, -20, 44]),                                    # the frame, its rail at y -98
       ([-300, -121, 0], [-290, -111, 80]), ([-130, -121, 0], [-120, -111, 80])]  # posts past the rail (Home23)


def test_a_timber_through_a_thin_bed_cuts_it():
    # Home23's shape: the bed's posts stand in the timber, its frame stops at the timber's face, so no shell point lies
    # inside the bed's solid; the timber's standing face through the bed's plan is the cut
    shell = _reg("test/wallbed/room.nif", [([-400, -400, -10], [400, 400, 0]),     # the floor
                                         ([-400, -110, 0], [400, -95, 300])])    # a wall timber, y -110..-95
    bed = _reg("test/wallbed/bed.nif", BED)
    assert interiors.shell_cut_depth(shape.posed(shell), shape.posed(bed), 4.0) > 4.0


def test_a_bed_standing_free_on_the_floor_is_not_cut():
    shell = _reg("test/wallbed/room2.nif", [([-400, -400, -10], [400, 400, 0]), ([-400, -400, 0], [400, -385, 300])])
    bed = _reg("test/wallbed/bed2.nif", BED)
    assert interiors.shell_cut_depth(shape.posed(shell), shape.posed(bed), 4.0) == 0.0
