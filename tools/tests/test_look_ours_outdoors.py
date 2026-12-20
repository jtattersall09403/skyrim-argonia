"""An outdoor space's empty view leaves out only what we added, never the built place's small pieces (a stair's
treads were hidden, so the land showed through Giovesse's gate stair in its study)."""
import json

from tools.places.look.verbs import ours_outdoors


def test_the_empty_outdoor_view_hides_ours_and_keeps_the_built_places_small_pieces(tmp_path):
    d = tmp_path / "p" / "spaces" / "exterior"
    d.mkdir(parents=True)
    rows = [{"id": "p.TREAD", "base": "Kit:tread", "kind": "static", "kit": {"id": "k"}},
            {"id": "p.GRASS", "base": "Mod:grass", "kind": "tree", "tier": "AGENT_INVENTED"},
            {"id": "p.SHARED", "base": "Kit:post", "kind": "static", "tier": "AGENT_INVENTED"},
            {"id": "p.POST", "base": "Kit:post", "kind": "static"}]
    (d / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    pieces = [{"id": r["id"], "base": r["base"], "kind": r["kind"]} for r in rows] + [
        {"id": "p.LOOK9", "base": "Mod:barrel", "kind": "static"},        # placed this session
        {"id": "w.TREE", "base": "World:tree", "kind": "tree"},           # the world's, not the place's
        {"id": "p.LAMP", "base": "Mod:lamp", "kind": "light"}]
    assert ours_outdoors("p", pieces, tmp_path) == ["Mod:barrel", "Mod:grass"]


def test_a_paved_court_is_the_ground_of_a_point_it_covers():
    """A still of a paved court (Giovesse's common) failed 'no ground is drawn': the paving is that point's ground."""
    from tools.places.look.verbs import floor_under

    def piece(i, kind, lo, hi, at):
        m = [[1, 0, 0, at[0]], [0, 1, 0, at[1]], [0, 0, 1, at[2]], [0, 0, 0, 1]]
        return {"id": i, "kind": kind, "model": f"test/{i}.nif", "m": m, "lo": lo, "hi": hi}
    court = piece("court", "static", [-500, -400, -18], [500, 400, 26], [0, 0, 912])     # top 26 over the land
    tower = piece("tower", "static", [-100, -100, 0], [100, 100, 900], [0, 0, 912])      # too tall: a wall, not ground
    far = piece("hut", "building", [-100, -100, 0], [100, 100, 20], [2000, 0, 912])       # not over the point
    plant = piece("tuft", "tree", [-50, -50, 0], [50, 50, 10], [0, 0, 912])
    assert floor_under([court, tower, far, plant], [0.0, 0.0, 912.0]) == {"court"}
