"""An exchange in order: a record's `replies` make a chain of linked answers, each offered only after the line before."""
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def test_heem_jasa_report_then_jar_then_choice(tmp_path):
    subprocess.run([sys.executable, "-m", "tools.questform", "compile", "quest.main.mn03", "--out", str(tmp_path)],
                   cwd=REPO, check=True, capture_output=True)
    lines = json.loads((tmp_path / "quest.main.mn03.json").read_text())["lines"]
    by = {ln["id"].split("@")[0]: ln for ln in lines}
    assert by["topic.mn03-heem-jar"]["kind"] == "answer"
    assert by["topic.mn03-truth"]["kind"] == "answer"
    jar = [a.split("@")[0] for a in by["topic.mn03-heem-jar"]["answers"]]
    assert "topic.mn03-truth" in jar and "topic.mn03-comfort" in jar
    ask = [a.split("@")[0] for a in by["topic.mn03-heem-ask"]["answers"]]
    assert ask[0] == "topic.mn03-heem-jar"


def test_the_choices_after_the_jar_are_said_two_ways(tmp_path):
    subprocess.run([sys.executable, "-m", "tools.questform", "compile", "quest.main.mn03", "--out", str(tmp_path)],
                   cwd=REPO, check=True, capture_output=True)
    lines = json.loads((tmp_path / "quest.main.mn03.json").read_text())["lines"]
    truth = [ln for ln in lines if ln["id"].startswith("topic.mn03-truth@")]
    assert len(truth) == 2
    conds = [c for ln in truth for c in ln["conditions"]]
    assert {"is": "number_compare", "number": "chain.mn03-heem-jar", "op": "=", "value": 1} in conds
    assert any(c.get("is") == "item_count_at_least" and c.get("not") for c in conds)
    jar = next(ln for ln in lines if ln["id"].startswith("topic.mn03-heem-jar@"))
    assert {"do": "set_number", "number": "chain.mn03-heem-jar", "value": 1} in jar["results"]
