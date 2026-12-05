"""The dialogue linter's B26: a debt of work (the Owing) is counted in days, never months, weeks or years (owner, 2026-12-05)."""
import importlib.util
import pathlib
import sys

import pytest
import yaml

DIR = pathlib.Path(__file__).resolve().parents[2] / ".claude/skills/dialogue-write"
sys.path.insert(0, str(DIR))
spec = importlib.util.spec_from_file_location("dlint_owing", DIR / "lint.py")
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)
BAN = next(b for b in yaml.safe_load((DIR / "bans.yaml").read_text()) if b["id"] == "B26-owing-in-days")


@pytest.mark.parametrize("row", BAN["bad"] + [
    "She owed four months' work.", "A holder owed months can sell them.", "They serve their months of the Owing.",
    "He counts the weeks he still owes on his fingers.", "I am held here on the same terms, months owing."])
def test_b26_hits_a_debt_in_months_or_weeks(row):
    assert lint.matches(BAN, row), row


@pytest.mark.parametrize("row", BAN["good"] + [
    "That was eleven years ago, and she works it still.", "Feathers are fetching more this month than last.",
    "A traveller will be dead of swamp rot inside a month.", "The toll pays for four months of the year.",
    "She owes Hixee-Ra a favour.", "I owe you, friend, and I will pay it soon."])
def test_b26_spares_days_durations_and_calendar(row):
    assert not lint.matches(BAN, row), row
