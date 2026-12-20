"""A hand-chosen view is read with or without the words the skills write (`eye x,y,z:target x,y,z`): the exterior
study of Giovesse failed on 'eye -235150' (2026-12-20)."""
from tools.places.look.verbs import view_spec


def test_view_spec_with_and_without_words():
    want = ([-235150.0, 3380.0, 1024.0], [-234517.0, 3795.0, 930.0])
    assert view_spec("-235150,3380,1024:-234517,3795,930") == want
    assert view_spec("eye -235150,3380,1024:target -234517,3795,930") == want
