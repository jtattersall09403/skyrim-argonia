"""A script landing uncompiled while a walk is live is said loudly to the lead (red-be2414)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import land_gate as G  # noqa: E402


def test_the_banner_says_what_the_lead_must_do_before_the_shared_test():
    b = G.papyrus_owed_banner("owed: a walk is live")
    assert "PAPYRUS COMPILE OWED" in b and "walklist end" in b and "records_jobs.sh papyrus" in b
    assert b.startswith("!" * 100)
