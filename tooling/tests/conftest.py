"""The tooling tests run as if started by hand: a landing's own settings (LANE_KEEP keeps the worktree, LANE_GATE
swaps the gate, LANE_ALLOW_REVERT lets a revert through, LANE_LANDING marks a landing's turn) never reach a test of
land.sh or level_main from the lane check that runs them. Nor does the machine's own state: ARGONIA_STATE is an empty
folder of the run's, so no test reads what the machine is doing now (a play machine being updated, a walk in hand)."""
import os
import tempfile

import pytest

LANDING_ENV = ("LANE_KEEP", "LANE_GATE", "LANE_ALLOW_REVERT", "LANE_LANDING")
os.environ["ARGONIA_STATE"] = tempfile.mkdtemp(prefix="argonia-test-state-")   # before the test modules load
for _k in LANDING_ENV:   # before the test modules load: some copy the environment when imported
    os.environ.pop(_k, None)


@pytest.fixture(autouse=True)
def _no_landing_env(monkeypatch):
    for k in LANDING_ENV:
        monkeypatch.delenv(k, raising=False)
    monkeypatch.delenv("ARGONIA_BLACKOUT_SWITCH", raising=False)   # the switch lives in ARGONIA_STATE's folder
