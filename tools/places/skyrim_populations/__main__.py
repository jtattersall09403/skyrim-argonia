"""python -m tools.places.skyrim_populations [--work DIR]: extract, then the chain, into the work folder."""
import argparse
import os
import sys

from . import extract
from .paths import DEFAULT


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work", default=str(DEFAULT))
    a = ap.parse_args(argv)
    os.environ["ARGONIA_POP_WORK"] = os.path.abspath(os.path.expanduser(a.work))
    extract.run(os.environ["ARGONIA_POP_WORK"])
    # the chain's modules read the pickle when imported, so they are imported only now
    from . import calc3, final, guards, q2, report_data
    final.main()
    report_data.main()
    q2.main()
    calc3.main()
    guards.main()
    print("skyrim populations written to", os.environ["ARGONIA_POP_WORK"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
