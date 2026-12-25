"""tools/places/started.py: what started since the place tools were first imported, on an interpreter whose bytecode does not say."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_a_function_that_ran_is_known_and_one_that_did_not_is_not():
    code = ("from tools.places import started\nfrom tools.places import kit_land as K\nK.water.__doc__\nK.is_paving({'base': 'x'})\n"
            "names = {q for f, q in started.EVER if f == K.__file__}\n"
            "assert started.on and K.__file__ not in started.BEFORE and 'is_paving' in names and 'water' not in names\n")
    r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0 and not r.stderr, r.stderr
