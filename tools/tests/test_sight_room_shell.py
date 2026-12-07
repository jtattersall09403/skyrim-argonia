import pytest


def test_an_eye_inside_a_ships_hull_sees_across_its_room_but_not_through_its_wall():
    from tools.places import spacing
    try:
        from tools.places.look.scene import Scene
        sc = Scene("helstrom", places=spacing.PLACES, space="01Ship")
    except Exception as e:  # noqa: BLE001 - the draft bundle is not built here
        pytest.skip(f"helstrom's lodge is not built: {e}")
    S = spacing.Sight(sc.ground, sc.pieces + getattr(sc, "world", []))
    eye = [6002, 5494, 8208]                      # a standing eye in the Boatmen's Lodge's entry room
    assert S.blocker(eye, [6000, 5420, 8122]) is None            # Keel-Raa's pack on its crate, across the room
    assert S.blocker(eye, [5730, 4944, 8129]) == "Black Marsh.esm:23D509"   # beyond the hull's wall
