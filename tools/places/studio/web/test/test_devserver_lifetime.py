"""A server a test starts dies with the test run, however it ends (test_browser.die_with_parent)."""
import subprocess
import sys
import time
from pathlib import Path


def test_devserver_dies_with_its_parent():
    parent = subprocess.Popen([sys.executable, "-c",
                               "import ctypes,subprocess,time;"
                               "c=subprocess.Popen(['sleep','300'],preexec_fn=lambda:ctypes.CDLL('libc.so.6').prctl(1,9));print(c.pid,flush=True);time.sleep(300)"],
                              cwd=Path(__file__).parent, stdout=subprocess.PIPE, text=True)
    child = int(parent.stdout.readline())
    parent.kill()
    parent.wait()
    for _ in range(100):
        if not Path(f"/proc/{child}").exists() or "Z" in Path(f"/proc/{child}/stat").read_text().split()[2]:
            break
        time.sleep(0.05)
    else:
        raise AssertionError("child outlived its parent")
