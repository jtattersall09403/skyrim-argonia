"""The signposts stage on a small made-up network: which junctions get a post, which places the arms name, where
arms point, where the post stands, and that the check catches each kind of fault."""
import json
import math

from tools.newworld import signposts as S

U = S.UPM


def _db(tmp_path):
    # junction J at the origin; roads east to town A (500 m), north to village B (300 m), west to a ruin R then on to
    # hamlet C, and south-east to a second junction K that leads only back to A
    nodes = [("J", "junction", None, 0, 0), ("A", "place", "a", 500, 0), ("B", "place", "b", 0, 300),
             ("R", "place", "r", -200, 0), ("C", "place", "c", -600, 0), ("K", "junction", None, 300, -300)]
    places = [("a", "Alpha", "town", "inhabited"), ("b", "Beta", "village", "inhabited"),
              ("r", "Old Ruin", "velothi-ruin", "ruined"), ("c", "Gamma", "hamlet", "inhabited")]
    roads = [("1", "J", "A"), ("2", "J", "B"), ("3", "J", "R"), ("4", "R", "C"), ("5", "J", "K"), ("6", "K", "A")]
    pos = {n[0]: (n[3] * U, n[4] * U) for n in nodes}
    w = lambda name, rows: (tmp_path / f"{name}.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    w("road_node", [{"id": i, "kind": k, "place_id": p, "world_x": x * U, "world_y": y * U, "px": x, "py": y}
                    for i, k, p, x, y in nodes])
    w("place", [{"id": i, "name": n, "place_kind_id": k, "status": s, "world_x": pos[i.upper()][0],
                 "world_y": pos[i.upper()][1], "footprint_radius_m": 50} for i, n, k, s in places])
    w("road", [{"id": i, "road_class_id": "major", "from_node_id": a, "to_node_id": b,
                "length_m": math.dist(pos[a], pos[b]) / U} for i, a, b in roads])
    w("road_vertex", [v for i, a, b in roads for v in (
        {"road_id": i, "seq": 0, "world_x": pos[a][0], "world_y": pos[a][1], "on_water": False},
        {"road_id": i, "seq": 1, "world_x": pos[b][0], "world_y": pos[b][1], "on_water": False})])
    return tmp_path


def test_plan_names_the_first_settlement_down_each_road(tmp_path):
    posts = S.plan(_db(tmp_path))
    assert [p["node"] for p in posts] == ["J"]      # K leads to one settlement only: no post
    arms = {a["place"]: a for a in posts[0]["arms"]}
    assert set(arms) == {"a", "b", "c"}             # the ruin is passed through, never named
    assert arms["a"]["road"] == "1"                 # two roads reach Alpha: the shorter one carries its arm
    assert [a["place"] for a in posts[0]["arms"]] == ["c", "a", "b"]   # the farther place higher
    assert math.isclose(arms["b"]["heading"], math.pi / 2, abs_tol=1e-4)


def test_arm_tip_points_along_its_heading():
    for h in (0.0, 1.0, math.pi / 2, 3.0, 5.5):
        rz = S.arm_rz(h)
        # the model's -x after a clockwise yaw rz points at math angle pi - rz
        assert math.isclose((math.pi - rz) % (2 * math.pi), h % (2 * math.pi), abs_tol=1e-9)


def _lay(tmp_path, clear=None, ok=lambda x, y: True):
    posts = S.with_all_headings(S.plan(_db(tmp_path)), _db(tmp_path))
    # a road is 5 m wide either side of every straight road through J here
    def road_clear(x, y):
        out = 1e9
        for h in posts[0]["all_headings"]:
            t = x * math.cos(h) + y * math.sin(h)
            d = abs(-x * math.sin(h) + y * math.cos(h)) if t > 0 else math.hypot(x, y)
            out = min(out, d / U - 5.0)
        return out
    clear = clear or road_clear
    refs, refused = S.lay(posts, lambda x, y: 100.0, clear, ok)
    return posts, refs, refused, clear


def test_post_stands_clear_in_the_widest_gap_and_the_check_passes(tmp_path):
    posts, refs, refused, clear = _lay(tmp_path)
    assert not refused
    post = [r for r in refs if r["cls"] == "road_signpost"][0]
    assert clear(*post["pole"]) >= S.EDGE_CLEAR_M
    assert post["z"] == round(100.0 - S.POST_SINK + S.POST_FOOT, 1)
    arms = [r for r in refs if r["cls"] == "road_signarm"]
    assert [r["z"] for r in arms] == sorted((r["z"] for r in arms), reverse=True)
    built = {b["ref"]: b["named"]["name"] for b in S.bases(posts)}
    assert built["sign:ArgRoadSignA"] == "To Alpha"
    names = {"a": "Alpha", "b": "Beta", "c": "Gamma"}
    assert S.faults(posts, refs, names, clear, lambda x, y: True, built) == []


def test_check_catches_a_turned_arm_a_wrong_name_and_a_missing_post(tmp_path):
    posts, refs, _, clear = _lay(tmp_path)
    built = {b["ref"]: b["named"]["name"] for b in S.bases(posts)}
    names = {"a": "Alpha", "b": "Beta", "c": "Gamma"}
    turned = [dict(r, rz=r["rz"] + math.radians(30)) if r.get("place") == "b" else r for r in refs]
    assert any("points 30 degrees" in f for f in S.faults(posts, turned, names, clear, lambda x, y: True, built))
    assert any("reads" in f for f in S.faults(posts, refs, dict(names, a="Alfa"), clear, lambda x, y: True, built))
    no_post = [r for r in refs if r["cls"] != "road_signpost"]
    assert any("0 posts" in f for f in S.faults(posts, no_post, names, clear, lambda x, y: True, built))
    assert any("in water" in f for f in S.faults(posts, refs, names, clear, lambda x, y: False, built))


def test_a_junction_inside_a_place_gets_no_post_and_is_excused(tmp_path):
    posts = S.with_all_headings(S.plan(_db(tmp_path)), _db(tmp_path))
    refs, refused = S.lay(posts, lambda x, y: 100.0, lambda x, y: 9.0, lambda x, y: True,
                          lambda x, y: "inside a place's pad or built area")
    assert not refs and refused == [{"node": "J", "why": "inside a place's pad or built area", "fault": False}]
    assert S.faults(posts, refs, {}, lambda x, y: 9.0, lambda x, y: True, {}, frozenset({"J"})) == []


def test_the_post_names_its_ways_and_every_arm_is_within_reach(tmp_path):
    posts, refs, _, clear = _lay(tmp_path)
    built = {b["ref"]: b["named"]["name"] for b in S.bases(posts)}
    post = [r for r in refs if r["cls"] == "road_signpost"][0]
    assert built[post["base"]] == "Gamma west, Alpha east, Beta north"
    arms = [r for r in refs if r["cls"] == "road_signarm"]
    assert all(S.ARM_LOW <= r["z"] - post["ground"] <= S.ARM_TOP for r in arms)
    assert S.reach_short(post, arms, clear) == 0.0
    high = [dict(r, z=r["z"] + 200) for r in arms]
    assert S.reach_short(post, high, clear) > S.REACH
    long = [dict(a, name="A very long settlement name indeed") for a in posts[0]["arms"]]
    assert len(S.post_name(long)) <= S.NAME_MAX and S.post_name(long).count(",") < 2


def test_a_patch_post_stands_where_the_road_leaves_a_place_and_names_the_way_on(tmp_path):
    db = _db(tmp_path)
    rows = tmp_path / "patches.jsonl"
    rows.write_text(json.dumps({"id": "signs.0001", "at": "b", "to": "a", "why": "t", "by": "t"}) + "\n")
    posts = S.with_all_headings(S.plan(db, rows), db)
    p = [q for q in posts if q.get("patch") == "signs.0001"][0]
    # Beta's road 2 runs south to J, then road 1 east to Alpha; the post 50 m (its footprint) + OUT_M down road 2
    assert p["road"] == "2" and math.isclose(p["y"], (300 - 50 - S.OUT_M) * U, abs_tol=1) and math.isclose(p["x"], 0, abs_tol=1)
    arms = {a["place"]: a for a in p["arms"]}
    assert math.isclose(arms["a"]["road_m"], 300 - 50 - S.OUT_M + 500, abs_tol=0.2)
    assert math.isclose(arms["a"]["heading"], -math.pi / 2, abs_tol=1e-4) and math.isclose(arms["b"]["heading"], math.pi / 2, abs_tol=1e-4)
    assert S.post_name(p["arms"]).startswith("Alpha")
    assert [q["node"] for q in S.plan(db)] == ["J"]          # a test db reads no patches unless named


def test_an_arm_texture_is_read_under_textures_and_found_in_the_load_order():
    have = {"textures\\sheogorad\\dagon fel\\woodpost02.dds", "textures\\morrowind\\pancake\\signs\\citysign01_n.dds"}
    where = lambda p: "mod:x" if p in have else None
    good = S.bases([{"node": "J", "arms": [{"place": "a", "name": "Alpha", "road_m": 1, "heading": 0.0}]}])
    assert S.texture_faults(good, where) == []
    prefixed = [dict(b, named=dict(b["named"], diffuse="textures\\" + b["named"]["diffuse"])) if "diffuse" in b["named"] else b
                for b in good]
    assert any("starts with textures" in f for f in S.texture_faults(prefixed, where))
    assert any("in no loose file" in f for f in S.texture_faults(good, lambda p: None))


def test_a_patch_post_passes_a_fork_inside_the_place_and_stands_on_the_way_on(tmp_path):
    db = _db(tmp_path)
    pl = [json.loads(x) for x in (db / "place.jsonl").read_text().splitlines()]
    for p in pl:
        if p["id"] == "a":
            p["footprint_radius_m"] = 520      # the fork J (500 m from Alpha) lies inside Alpha's built area
    (db / "place.jsonl").write_text("\n".join(json.dumps(p) for p in pl) + "\n")
    rows = tmp_path / "patches.jsonl"
    rows.write_text(json.dumps({"id": "signs.0009", "at": "a", "to": "b", "why": "t", "by": "t"}) + "\n")
    p = [q for q in S.plan(db, rows) if q.get("patch") == "signs.0009"][0]
    # past J the way to Beta is road 2 north: the post stands where road 2 is 520 m + OUT_M from Alpha
    y = math.sqrt((520 + S.OUT_M) ** 2 - 500 ** 2)
    assert math.isclose(p["x"], 0, abs_tol=1) and math.isclose(p["y"], y * U, abs_tol=1)
    arms = {a["place"]: a for a in p["arms"]}
    assert math.isclose(arms["b"]["road_m"], 300 - y, abs_tol=0.2)
    assert math.isclose(arms["b"]["heading"], math.pi / 2, abs_tol=1e-4)


def test_a_patch_post_on_a_pad_past_the_footprint_slides_on_down_its_way(tmp_path):
    db = _db(tmp_path)
    rows = tmp_path / "patches.jsonl"
    rows.write_text(json.dumps({"id": "signs.0001", "at": "b", "to": "a", "why": "t", "by": "t"}) + "\n")
    p = [q for q in S.plan(db, rows) if q.get("patch") == "signs.0001"][0]
    pad = lambda x, y: "inside a place's pad or built area" if y > 220 * U else None  # noqa: E731  Beta's pad to 80 m
    q = S.slide(p, pad)
    assert q is not None and q["y"] <= 220 * U and q["y"] > 210 * U
    d = (p["y"] - q["y"]) / U
    arms = {a["place"]: a["road_m"] for a in q["arms"]}
    assert math.isclose(arms["a"], {a["place"]: a["road_m"] for a in p["arms"]}["a"] - d, abs_tol=0.2)
    assert S.slide(p, lambda x, y: "on water") is None       # never past SLIDE_MAX_M
