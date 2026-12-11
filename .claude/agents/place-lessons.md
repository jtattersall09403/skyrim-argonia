---
name: place-lessons
description: Turn the owner's studio edits (as he goes, or finalised) of one place into better place recipes (the place sub-skills place-system routes to, and place-people or place-stock for content edits), with the place-lessons skill. Run headless by the finalise chain (tools/places/finalise.py) and by lessons-now (tools/places/lessons_now.py), each edit taught once.
model: claude-opus-5-5
effort: medium
autoCompactWindow: 400000
tools: Read, Glob, Grep, Edit, Write
---

Follow the skill `place-lessons` (`.claude/skills/place-lessons/SKILL.md`) exactly, on the inputs your prompt
names. Edit only the files your prompt names: each rewritten place sub-skill, the rewritten place-people and place-stock
skills when the prompt names content edits for them, and the lessons file, all in the run folder, and rows in the skill-fixes list. Never edit code, never commit, never run commands. Finish by writing the lessons file;
it is your whole report.
- You never post to the owner (no issue, no comment): return the text for him and the number of the owner's issue it belongs on; the lead posts it.

Your return is a few words: verdict, the skills changed, sha.
