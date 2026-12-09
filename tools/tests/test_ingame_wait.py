"""The game's Wait by hand: nothing sent until the menu has closed and the clock moved; the hours really passed
reported from the days passed (2026-12-09: a second T pressed inside a running 24-hour wait, the wait silently lost)."""
from tools.ingame import wait as W


class Game:
    """A game whose Wait takes three polls to finish."""
    def __init__(self, days=10.0, slow=3):
        self.days, self.menu, self.slow, self.calls, self.asked = days, False, slow, [], 0

    def hand(self, label, *args):
        self.calls.append((label, args))
        if "-Keys" in args:
            k = args[args.index("-Keys") + 1]
            if k == "T":
                self.menu = True
            else:
                self.asked = k.count("RIGHT") + 1
        elif label.endswith("-after"):
            if self.menu:
                self.slow -= 1
                if self.slow == 0:
                    self.menu, self.days = False, self.days + self.asked / 24
            else:
                self.days += 0.001 / 24   # the game's own pace after the wait
        return {"menu": self.menu, "days": self.days, "hour": (self.days * 24) % 24}


def test_a_24_hour_wait_is_seen_through_and_reported():
    g = Game()
    passed, said = W.wait(24, hand=g.hand, now=iter(range(1000)).__next__)
    assert abs(passed - 24) < 0.01 and said.startswith("waited 24.0 h")
    keys = [a for _, a in g.calls if "-Keys" in a]
    assert [a[a.index("-Keys") + 1] for a in keys].count("T") == 1   # never a second T inside the wait
    assert sum(1 for lab, _ in g.calls if lab.endswith("-after")) == 4   # three while it runs, one to see it settled


def test_a_wait_that_does_not_open_or_finish_is_said_so():
    g = Game()
    g.hand = (lambda f: (lambda label, *a: {**f(label, *a), "menu": False}))(g.hand)   # T opens nothing
    passed, said = W.wait(3, hand=g.hand, now=iter(range(1000)).__next__)
    assert passed is None and "no Wait menu" in said


def test_the_caption_says_the_prompt_under_the_crosshair_or_none():
    from tools.ingame import state as S
    base = {"state": {"cell": "c", "pointer": None}}
    assert "prompt Open / The Feather Exchange" in S.reads({"state": {**base["state"], "crosshair": "Open\nThe Feather Exchange"}})
    assert "prompt none" in S.reads({"state": {**base["state"], "crosshair": None}})


def test_a_whole_day_read_from_the_hour_alone_is_24_hours_not_0():
    """The walker's reading on a hand plugin without the days field: two 24-hour waits reported "0.1 h passed"."""
    before, after = {"hour": 9.62, "menu": False}, {"hour": 9.71, "menu": False}
    passed, said = W.report(24, before, after)
    assert abs(passed - 24.09) < 1e-6 and said.startswith("waited 24.1 h (read from the hour alone)")
    passed, said = W.report(24, {"hour": 9.6, "days": 8.4}, {"hour": 9.7, "days": 9.404})
    assert abs(passed - 24.096) < 1e-6 and "the days passed" in said
    passed, said = W.report(3, {"hour": 22.0}, {"hour": 1.05})
    assert abs(passed - 3.05) < 1e-6
