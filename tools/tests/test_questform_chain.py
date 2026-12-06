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
