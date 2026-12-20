"""B70 as code counts it: lint.py --phrases fails a distinctive four-word run that three speakers of one place share."""
import importlib.util
import pathlib
import sys

DIR = pathlib.Path(__file__).resolve().parents[2] / ".claude/skills/dialogue-write"
sys.path.insert(0, str(DIR))
spec = importlib.util.spec_from_file_location("dlint_phrases", DIR / "lint.py")
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)


def _place(tmp_path, rows: dict[str, list[tuple[str, str]]]):
    d = tmp_path / "newworld/story/talk/fen"
    d.mkdir(parents=True)
    for person, lines in rows.items():
        (d / f"fen.{person}.tsv").write_text("\n".join(f"{t}\t{x}" for t, x in lines) + "\n")
    return tmp_path


def test_three_speakers_sharing_a_turn_of_speech_fail(tmp_path):
    root = _place(tmp_path, {p: [("talk.work", "I mend nets until the visiting tribes have gone home.")]
                             for p in ("A", "B", "C")})
    fails = lint.phrase_report(root, "fen")
    assert any("visiting tribes have gone" in f for f in fails)
    assert lint.phrase_main(root, "fen") == 1


def test_two_speakers_common_words_names_and_directions_pass(tmp_path):
    root = _place(tmp_path, {
        "A": [("talk.work", "I mend nets until the visiting tribes have gone home."),
              ("talk.directions", "Take the lane to the jetty by the old pool.")],
        "B": [("talk.work", "I mend nets until the visiting tribes have gone home."),
              ("talk.directions", "Take the lane to the jetty by the old pool.")],
        "C": [("talk.self", "I think that it is one of the things we do."), ("talk.place", "Ask Tsaxi-Rei Kaleem Ranna."),
              ("talk.directions", "Take the lane to the jetty by the old pool.")],
        "D": [("talk.self", "I think that it is one of the things we do."), ("talk.place", "Ask Tsaxi-Rei Kaleem Ranna.")],
        "E": [("talk.self", "I think that it is one of the things we do."), ("talk.place", "Ask Tsaxi-Rei Kaleem Ranna.")]})
    assert lint.phrase_report(root, "fen") == []
    assert lint.phrase_main(root, "other") == 0
