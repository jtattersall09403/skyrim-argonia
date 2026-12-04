"""The tooling tests run as if started by hand: a landing's own settings (LANE_KEEP keeps the worktree, LANE_GATE
swaps the gate, LANE_ALLOW_REVERT lets a revert through, LANE_LANDING marks a landing's turn) never reach a test of
lane_land, place_land or level_main from the landing whose gate runs them."""
import os

import pytest

LANDING_ENV = ("LANE_KEEP", "LANE_GATE", "LANE_ALLOW_REVERT", "LANE_LANDING")
for _k in LANDING_ENV:   # before the test modules load: some copy the environment when imported
    os.environ.pop(_k, None)


@pytest.fixture(autouse=True)
def _no_landing_env(monkeypatch):
    for k in LANDING_ENV:
        monkeypatch.delenv(k, raising=False)
