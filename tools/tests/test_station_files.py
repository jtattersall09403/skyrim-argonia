"""Every proving-ground station file parses as the recorder parses it (skse/ArgoniaRecorder/core/expect.h): a station
file the recorder refuses is found here, before the walk, never at the station in the game."""
from pathlib import Path

EXPECT = Path(__file__).resolve().parents[2] / "tools/questform/provingground/expect"
OPS = {"=", ">=", "<="}


def _num(w: str) -> bool:
    return w.isdigit()


def _check(w: list[str]) -> str | None:
    """The recorder's parse_check and parse_items: the fault in words, or None."""
    if not w:
        return "a check names nothing"
    k = w[0]
    if k == "items":
        return None if len(w) == 5 and w[3] in OPS and _num(w[4]) else "'items' takes <player|form> <item> <op> <n>"
    rules = {
        "stage": lambda: len(w) >= 4 and w[2] in OPS and _num(w[3]),
        "done": lambda: len(w) >= 3 and _num(w[2]),
        "objective": lambda: len(w) >= 4 and _num(w[2]) and w[3] in {"shown", "completed", "hidden"},
        "alias": lambda: len(w) >= 4,
        "package": lambda: len(w) >= 3,
        "spell": lambda: len(w) >= 3 and w[2] in {"known", "unknown"},
        "enabled": lambda: len(w) >= 3 and w[2] in {"yes", "no"},
        "quest": lambda: len(w) >= 3 and w[2] in {"running", "completed", "failed", "stopped"},
    }
    if k not in rules:
        return f"no check called '{k}'"
    return None if rules[k]() else f"'{k}' is malformed"


def faults(text: str) -> list[str]:
    out, steps, station = [], [], False
    for ln, line in enumerate(text.splitlines(), 1):
        w = line.split("#", 1)[0].split()
        if not w:
            continue
        if w[0] == "station":
            station = len(w) >= 3 or out.append(f"line {ln}: 'station' needs an id and a quest")
        elif w[0] == "step":
            if len(w) < 2 or not _num(w[1]):
                out.append(f"line {ln}: 'step' needs a number")
            else:
                steps.append([w[1], 0])
        elif w[0] == "eye":
            # a step the walker judges by eye (expect.h): a step number and its words, nothing the recorder reads
            if len(w) < 3 or not _num(w[1]):
                out.append(f"line {ln}: 'eye' needs a step number and its words")
        elif w[0] == "settle":
            if len(w) != 2 or not _num(w[1]) or int(w[1]) <= 0:
                out.append(f"line {ln}: 'settle' needs a number of seconds")
        elif w[0] in ("when", "expect"):
            if not steps:
                out.append(f"line {ln}: '{w[0]}' before any step")
                continue
            if err := _check(w[1:]):
                out.append(f"line {ln}: {err}")
            elif w[0] == "when":
                steps[-1][1] += 1
        else:
            out.append(f"line {ln}: no line called '{w[0]}'")
    if not station:
        out.append("no 'station' line")
    out += [f"step {n} has no 'when'" for n, whens in steps if not whens]
    return out


def test_the_parser_refuses_what_the_recorder_refuses():
    assert faults("station pg99 Q t\nstep 1 x\nexpect stage Q >= 10\n") == ["step 1 has no 'when'"]
    assert faults("station pg99 Q t\nstep 1 x\nwhen stage Q < 10\n") == ["line 3: 'stage' is malformed",
                                                                  "step 1 has no 'when'"]
    assert faults("station pg99 Q t\nstep 1 x\nwhen done Q 10\nexpect items player 1:A.esp >= 1\n") == []
    assert faults("station pg99 Q t\nstep 1 x\nwhen done Q 10\neye 2 she lies down\n") == []
    assert faults("station pg99 Q t\nstep 1 x\nwhen done Q 10\neye she lies down\n") == ["line 4: 'eye' needs a step number and its words"]


def test_every_station_file_parses():
    bad = {f.name: e for f in sorted(EXPECT.glob("*.txt")) if (e := faults(f.read_text()))}
    assert not bad, bad
