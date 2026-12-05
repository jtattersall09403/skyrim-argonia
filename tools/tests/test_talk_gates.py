"""A place talk row's third column, its gate (Talk.cs `Row`): the readers keep a gated answer as its own row of the
topic, its text without the gate."""
from tools.argonia_world import personality


def test_gated_rows_are_their_own_answer(tmp_path):
    f = tmp_path / "p.tsv"
    f.write_text("talk.self\tPlain.\n"
                 "talk.x\tBefore.\t!faction:faction.o\n"
                 "talk.x\tAfter.\tfaction:faction.o\n"
                 "talk.x\tAfter, again.\tfaction:faction.o\n", encoding="utf-8")
    assert personality.rows(f) == {"talk.self": ["Plain."], "talk.x [!faction:faction.o]": ["Before."],
                                   "talk.x [faction:faction.o]": ["After.", "After, again."]}
    assert personality.replies(f)["talk.x [faction:faction.o]"] == "After. After, again."
