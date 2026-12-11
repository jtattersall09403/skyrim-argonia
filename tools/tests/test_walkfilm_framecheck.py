"""The showcase's eye-check and verdict (showcase-20261211b: a lens on walls and bodies in 22 of 70 frames, a training
menu captioned as buying, a film called fit with neither checked): the cut drops what the eye-check marked, folds
an emptied caption into the next, and calls a film fit only with the eye-check read and every shown menu seen."""
from tools.ingame import walkfilm as W


def test_samples_every_two_seconds_of_kept_footage():
    got = W.frame_samples([{"a": 0.0, "b": 5.0}, {"a": 10.0, "b": 11.0}])
    assert [(x["id"], x["shot"], x["t"]) for x in got] == [(0, 0, 0.0), (1, 0, 2.0), (2, 0, 4.0), (3, 1, 10.0)]


def test_a_marked_frame_drops_its_span_and_an_emptied_caption_is_folded_on():
    sh = [{"a": 0.0, "b": 8.0, "caption": "I go to her."}, {"a": 20.0, "b": 22.0, "caption": "Okeeh."},
          {"a": 30.0, "b": 34.0, "caption": "On deck."}]
    samples = W.frame_samples(sh)   # ids 0-3 shot 0, 4 shot 1, 5-6 shot 2
    got, folded = W.drop_marked(sh, samples, {1, 4})
    assert [(s["a"], s["b"]) for s in got if s["caption"] == "I go to her."] == [(3.0, 8.0)]
    assert folded == ["Okeeh."] and got[-1]["caption"] == "Okeeh. On deck."


def test_a_film_is_fit_only_with_the_eye_check_and_the_menu_it_says():
    sh = [{"a": 0.0, "b": 10.0, "caption": "I ask what he has for sale.", "shows": "barter"}]
    ev = [{"kind": "move", "label": "m1", "t": 105.0}]
    training = lambda e: {"menus": ["Dialogue Menu", "Training Menu"]}  # noqa: E731
    v = W.film_verdict(sh, [{"shot": 1, "fail": ""}], None, ev, 100.0, training)
    assert not v["fit"] and any("eye-check" in w for w in v["unfit"]) and any("shows barter" in w for w in v["unfit"])
    barter = lambda e: {"menus": ["BarterMenu"]}  # noqa: E731
    assert W.film_verdict(sh, [{"shot": 1, "fail": ""}], ([], set()), ev, 100.0, barter) == {"fit": True, "unfit": []}


def test_stills_that_report_no_menus_leave_the_menu_to_the_walkers_eye():
    sh = [{"a": 0.0, "b": 10.0, "caption": "Wares.", "shows": "barter"}]
    ev = [{"kind": "move", "label": "m1", "t": 105.0}]
    old_plugin = lambda e: {"menu": True}  # noqa: E731
    assert W.film_verdict(sh, [{"shot": 1, "fail": ""}], ([], set()), ev, 100.0, old_plugin)["fit"]
