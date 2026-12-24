"""A job's pools open no more workers than the cores free when it was admitted, whatever its code asks for."""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
CODE = """
import worker_cap, multiprocessing
from concurrent.futures import ProcessPoolExecutor
with ProcessPoolExecutor(4) as e, ProcessPoolExecutor(max_workers=3) as f, multiprocessing.Pool(4) as p:
    print(e._max_workers, f._max_workers, p._processes, list(e.map(abs, [-3, 2, -1])), p.map(abs, [-5]))
"""


def _say(**env):
    base = {k: v for k, v in os.environ.items() if k != "ARGONIA_WORKERS"}
    return subprocess.run([sys.executable, "-c", CODE], cwd=HERE, env={**base, "PYTHONPATH": str(HERE), **env},
                          capture_output=True, text=True, timeout=120).stdout.strip()


def test_a_pool_opens_what_the_admission_left_it():
    assert _say(ARGONIA_WORKERS="2") == "2 2 2 [3, 2, 1] [5]"
    assert _say(ARGONIA_WORKERS="1") == "1 1 1 [3, 2, 1] [5]"


def test_a_job_the_admission_never_saw_opens_what_it_asks():
    assert _say() == "4 3 4 [3, 2, 1] [5]"
