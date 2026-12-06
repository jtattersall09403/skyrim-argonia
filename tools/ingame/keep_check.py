"""walk_ready.sh --keep: whether the running game may be kept. Prints `X` (the build's short sha) when it may, else
`NO: <why>` and exits 1. Inputs: the running flag, the build the game holds (a still's sidecar stamp, read from the
machine's hand-stamp), the build this tree asks for (out/places/plugin/ArgoniaNWPlaces.esp) and whether --new-game
--proof was asked."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def decide(running, held, wanted, new_game=False, proof=False):
    """(kept, text): the build's short sha when the game is kept, else why not."""
    if new_game and proof:
        return False, "--keep refused with --new-game --proof (a proof needs a fresh game)"
    if not running:
        return False, "the game is not running"
    if not wanted:
        return False, "this tree has no built places plugin to compare"
    if not held:
        return False, "the running game's build is unknown (no stamp)"
    if held != wanted:
        return False, f"the game holds build {held[:12]}, the walker asks for {wanted[:12]}"
    return True, wanted[:12]


def main(argv):
    running, sidecar, esp, new, proof = argv[1:6]
    held = None
    try:
        held = (json.loads(Path(sidecar).read_text()).get("stamp") or {}).get("plugin")
    except (OSError, ValueError):
        pass
    from tools.ingame.faults import sha256
    ok, text = decide(running == "1", held, sha256(Path(esp)), new == "1", proof == "1")
    print(text if ok else "NO: " + text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
