"""An accepted finding judged from a still names a still that holds in every tree: under the shared folder, present.
2026-12-08: an entry named a still by a path inside a lane's own out/; the lane check passed, the shared test failed."""
import json

from tools.places import accept


def test_accept_copies_the_still_and_the_lane_rule_holds_it(tmp_path, monkeypatch):
    monkeypatch.setattr(accept, "STILLS", tmp_path / "stills")
    from tools.places import build as B
    places = tmp_path / "places"
    (places / "p").mkdir(parents=True)
    (places / "p/place.json").write_text(json.dumps({"place_id": "p"}, indent=1) + "\n")
    monkeypatch.setattr(B, "PLACES", places)
    still = tmp_path / "lane-out/look.png"
    still.parent.mkdir()
    still.write_bytes(b"png")
    accept.main(["p", "--check", "footing", "--ids", "a", "--why", "the post stands on the rock it was set on, seen from both sides",
                 "--still", str(still)])
    row = json.loads((places / "p/place.json").read_text())["draft"]["accepted_checks"][0]
    assert row["still"].startswith(str(tmp_path / "stills" / "p")) and not accept.faults(places / "p")
    still.unlink()                                   # the lane's own copy gone: the kept one still holds
    assert not accept.faults(places / "p")


def test_a_still_inside_a_lanes_out_fails_the_lane_check(tmp_path, monkeypatch):
    monkeypatch.setattr(accept, "STILLS", tmp_path / "stills")
    lane_still = tmp_path / "wt/out/places/look/x.png"
    lane_still.parent.mkdir(parents=True)
    lane_still.write_bytes(b"png")
    (tmp_path / "p").mkdir()
    (tmp_path / "p/place.json").write_text(json.dumps({"draft": {"accepted_checks": [
        {"check": "footing", "ids": ["a"], "why": "seen", "still": str(lane_still)},
        {"check": "overlap", "ids": ["b", "c"], "why": "seen"}]}}))
    got = accept.faults(tmp_path / "p")
    assert len(got) == 1 and "not under" in got[0]
