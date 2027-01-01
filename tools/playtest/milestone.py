"""The milestone gate shared by both paper games (docs/design/paper-playtest.md; quest-playtest §1).

A milestone is every point where the journal changes: the quest starts, a stage is shown, an ending is reached. The
game shows the new entry and objective as a toast, asks the four questions, and refuses every command but `answer`
until they are answered. After an ending it asks for the player's notes. Each run keeps `milestones.json` (the
milestones with the record's information plan and the player's answers) and writes `milestones.md` from it.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

QUESTIONS = (
    "What is going on? (who you work for, what has happened, why it matters, as far as you know)",
    "What are you expected to do next, and where?",
    "What options do you have for doing it? (the ways through you can see, and any choice in front of you)",
    "Is there any word, name, person or thing you do not understand? Do you know how you could find out?",
)
NOTES_ASK = ("The quest is over. Write your notes: what you now know and have, as you would tell a friend picking up "
             "your save. Give them in one command: answer '...'")
SHORT = ("Going on", "Next", "Ways", "Not understood")
DUNGEON_QUESTIONS = (
    "What happened in this place long ago?",
    "Who or what is in it now, and what are they doing there?",
    "What have you learnt or got in here that matters to your quest?",
    "What about this place or your quest do you still not know?",
)


def table(entry: dict) -> list[tuple[str, str]]:
    """(the row's heading, its key in the plan) for a milestone's four answers."""
    if entry.get("kind") == "dungeon":
        return [("Long ago", "ago"), ("Who's here now", "who"), ("Learnt", "learnt"), ("Still not known", "unknown")]
    return list(zip(SHORT, ("going", "next", "ways", "terms")))


# How the grader reads the Ways row (quest-playtest §1): the ways the player names are judged from what the world and
# people showed them; a journal entry is never marked down for not listing ways, only for leaving the thing to get or
# do, the place or the obstacle vague.
GRADE_NOTE = ("Grading the Ways row: judge the ways from what the world and people showed the player (what stands "
              "there, the lines heard); never mark a journal entry down for not listing ways, only for being vague "
              "about the thing to get or do, the place or what stands in the way. A brief mention of another route "
              "is right when the player was told or shown it first; an entry that is the first place the player "
              "learns a fact or a route is a miss.")


def ask(entry: dict) -> str:
    """The toast for a milestone and the four questions."""
    head = {"start": "Quest started", "stage": "Journal updated", "ending": "Quest " + str(entry.get("ending") or "ended")}
    out = [f"*** {head.get(entry['kind'], 'Journal updated')}: {entry['title']} ***"] if entry["kind"] != "dungeon" else [f"*** You leave {entry['title']} ***"]
    if entry.get("journal"):
        out.append(f"Journal: {entry['journal']}")
    out += [f"Objective: {o}" for o in entry.get("objectives") or []]
    out += ["", "The game pauses. Answer these four questions from what the game has shown you, in your own words, "
            "numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'"]
    out += [f"{i}. {q}" for i, q in enumerate(DUNGEON_QUESTIONS if entry["kind"] == "dungeon" else QUESTIONS, 1)]
    return "\n".join(out)


def refusal() -> str:
    return "The game is paused at a milestone. Answer the four questions first: answer '1. ... 2. ... 3. ... 4. ...'"


def split_answers(text: str) -> list[str]:
    """The player's answer split by its numbers 1 to 4; unnumbered text is all answer 1."""
    parts = re.split(r"(?:^|\s)([1-4])[.):]\s+", " " + text.strip())
    got = {}
    if len(parts) > 1:
        for i in range(1, len(parts) - 1, 2):
            got.setdefault(int(parts[i]), parts[i + 1].strip())
    else:
        got[1] = text.strip()
    return [got.get(i, "") for i in range(1, 5)]


def _cell(x) -> str:
    if isinstance(x, list):
        x = "<br>".join(f"- {_cell(v)}" for v in x)
    return str(x or "").replace("|", "/").replace("\n", " ").strip() or "(none)"


def markdown(quest: str, rows: list[dict]) -> str:
    """milestones.md: each milestone's plan beside the player's four answers."""
    out = [f"# Milestones: {quest}", "", GRADE_NOTE, ""]
    if not rows:
        out.append("(no milestone was reached)")
    for i, m in enumerate(rows, 1):
        plan = m.get("plan") or {}
        out += [f"## {i}. Stage {m['stage']} ({m['kind']}): {m['title']}", ""]
        if m.get("journal"):
            out += [f"Journal: {m['journal']}", ""]
        if m.get("missed"):
            out += ["Needed from the dungeon before this stage, and this player went on without it: " + " ".join(m["missed"]), ""]
        out += ["| | Plan | Player |", "|---|---|---|"]
        ans = m.get("answers") or ["", "", "", ""]
        for k, (label, key) in enumerate(table(m)):
            p = plan.get(key) if key != "terms" else plan.get("terms")
            if p is None and key != "terms" and not plan:
                p = "(no information plan)"
            out.append(f"| {label} | {_cell(p)} | {_cell(ans[k]) if m.get('answers') else '(not answered)'} |")
        out.append("")
    return "\n".join(out) + "\n"


def write(folder: Path, quest: str, rows: list[dict]) -> None:
    folder = Path(folder)
    (folder / "milestones.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (folder / "milestones.md").write_text(markdown(quest, rows), encoding="utf-8")


def plan_of(stage: dict, terms: list[dict] | None = None) -> dict:
    """A stage's information plan for the milestone table, with the terms first met at that stage."""
    info = stage.get("information") or {}
    met = [f"{t.get('term')}: {t.get('told') or ''}".strip(": ") for t in (terms or [])
           if str(t.get("meets", "")).split(" ")[0].split(":")[0] in (str(stage.get("id")),)]
    out = {k: info.get(k) for k in ("going", "next", "ways") if info.get(k) is not None}
    if met:
        out["terms"] = met
    return out
