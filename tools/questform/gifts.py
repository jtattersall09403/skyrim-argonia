"""A spoken gift must give its thing: `python3 -m tools.questform.gifts` (exit 1 on a fault).

Run over the compiled quest forms, where each line's results and its stages' results are explicit: a written line
whose spoken text says the speaker gives the player something ("take this", "here is your", "I give you") must carry a
give (give_item, give_gold, give_ownership, put_item, give_container, grant_ability) in its own results or in the
results of a stage it sets, followed through the stages those set in turn. One line per fault: quest, line, the words.
"""
from __future__ import annotations

import re
import sys

GIVES = {"give_item", "give_gold", "give_ownership", "put_item", "give_container", "grant_ability"}
GIFT = re.compile(
    r"\b(take this|take these|here is your|here's your|here,? take|i give you|i('ll| will) give you|gives? the player|"
    r"gives you|does: gives|this is yours|these are yours|have this|have these|hands? you|hands? the player)\b", re.I)


def _given(results, by_stage, seen) -> bool:
    for r in results or []:
        if r.get("do") in GIVES:
            return True
        n = r.get("stage") if r.get("do") == "set_stage" else None
        if n is not None and n not in seen:
            seen.add(n)
            if _given(by_stage.get(n, []), by_stage, seen):
                return True
    return False


def faults_of(form: dict) -> list[str]:
    by_stage = {s["number"]: s.get("results", []) for s in form.get("stages", [])}
    out = []
    for ln in form.get("lines", []):
        m = GIFT.search(ln.get("text") or "")
        if not m or not ln.get("written", True):
            continue
        if not _given(ln.get("results"), by_stage, set()):
            t = ln["text"]
            a = max(0, m.start() - 40)
            out.append(f"{form['quest']['id']}: {ln['id']}: gift spoken, nothing given: \"{t[a:m.end() + 40]}\"")
    return out


def faults() -> list[str]:
    from tools.argonia_world import db
    from tools.questform import compile as qc
    w = db.open()
    out = []
    for q in qc.staged_quests(w):
        if not q.startswith("quest.main."):   # the new world's main line (newworld/story/quests/main)
            continue
        form = qc.compile_quest(w, q)[0]
        if form is not None:
            out += faults_of(form)
    return out


def main() -> int:
    found = faults()
    print("\n".join(found) if found else "gifts: every spoken gift gives its thing")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
