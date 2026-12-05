"""Every pytest run takes its turn for the processors with the gates (tooling/cpu_turn.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "tooling"))
import cpu_turn  # noqa: E402

_turn = None


def pytest_configure(config):
    global _turn
    config.addinivalue_line("markers", "deploy: too slow for the lane check (tooling/land_gate.py runs -m 'not deploy'); "
                                       "run by the deploy check")
    if hasattr(config, "workerinput"):
        return
    _turn = cpu_turn.turn("pytest " + " ".join(config.invocation_params.args)[:100])
    _turn.__enter__()


def pytest_unconfigure(config):
    global _turn
    if _turn is not None:
        _turn.__exit__(None, None, None)
        _turn = None
