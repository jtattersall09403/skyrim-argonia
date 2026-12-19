"""An overview frames the place's clustered pieces, or every piece of a place whose refs carry no cluster (a kit-built
place)."""
from tools.places.look import verbs


class Sc:
    def __init__(self, pieces):
        self.pieces = pieces

    def clusters(self):
        out = {}
        for p in self.pieces:
            if p.get("cluster"):
                out.setdefault(p["cluster"], []).append(p)
        return out


def test_clustered_pieces_leave_out_the_wild():
    sc = Sc([{"id": "a", "cluster": "c01"}, {"id": "b", "cluster": "w02"}, {"id": "c", "cluster": "outside"}])
    assert [p["id"] for p in verbs.overview_pieces(sc)] == ["a"]


def test_a_kit_place_with_no_clusters_frames_every_piece():
    sc = Sc([{"id": "a", "cluster": None}, {"id": "b"}])
    assert [p["id"] for p in verbs.overview_pieces(sc)] == ["a", "b"]
