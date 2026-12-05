#!/usr/bin/env python3
"""Split the private Skyrim dialogue extract into the same topic-group files the corpus-find agents read for Morrowind.

Usage: python3 skyrim_split.py [EXTRACT_DIR] [OUT_DIR]
Defaults: $ARGONIA_PRIVATE/dialogue/skyrim/ (infos.jsonl, npcs.jsonl) -> $ARGONIA_PRIVATE/dialogue/skyrim/groups/
The extract is made by `ArgoniaPlacesBuild dialogue <out dir> <Data>/Skyrim.esm <Data>/Update.esm ...`
(tools/ArgoniaPlaces/Build/Dialogue.cs). Both stay under $ARGONIA_PRIVATE, never in the repo (decision 0003).

One row per INFO, in the Morrowind group files' columns; an INFO's responses are kept apart as [1] [2] ...
(Skyrim shows one response at a time as a subtitle). The race/sex column is the speaker's: the NPC a GetIsID names,
else the voice type a GetIsVoiceType names, else any. The band column is the GetRelationshipRank condition, if any.
"""
import json
import os
import pathlib
import re
import sys

RACES = ["argonian", "breton", "dunmer", "altmer", "imperial", "khajiit", "nord", "orc", "redguard", "bosmer"]
RACE_OF = {"ArgonianRace": "argonian", "BretonRace": "breton", "DarkElfRace": "dunmer", "HighElfRace": "altmer",
           "ImperialRace": "imperial", "KhajiitRace": "khajiit", "NordRace": "nord", "OrcRace": "orc",
           "RedguardRace": "redguard", "WoodElfRace": "bosmer"}
VOICE_RACE = [("Argonian", "argonian"), ("Khajiit", "khajiit"), ("Orc", "orc"), ("DarkElf", "dunmer"),
              ("ElfHaughty", "altmer"), ("Nord", "nord")]
SERVICE = re.compile(r"vendor|service|train|barter|inn|room|favor|smith|merchant|carriage|follower|marriage", re.I)
WHERE = re.compile(r"\bwhere\b|\bway to\b|\bdirections?\b|\bhow do i get\b|\bfind\b", re.I)


def kind(r):
    t = r["topic"]
    if t["category"] == "Scene":
        return "scene"
    if t["subtype"] == "Rumors":
        return "rumour"
    if t["subtype"] == "Hello":
        return "greeting"
    if t["category"] != "Topic":
        return "bark"
    q = t["quest"] or ""
    if SERVICE.search(q) or t["category"] in ("Favors", "Service"):
        return "service"
    if WHERE.search(t["prompt"] or ""):
        return "directions"
    if q.startswith(("Dialogue", "WI", "DLC1Dialogue", "DLC2Dialogue", "BYOH")):
        return "topic"
    return "quest"


def speaker(r, npcs, by_voice):
    for c in r["conditions"]:
        if c["fn"] == "GetIsID" and c["op"] == "EqualTo" and c["args"] and c["args"][0] in npcs:
            n = npcs[c["args"][0]]
            return RACE_OF.get(n["race"] or "", "any"), "female" if n["female"] else "male", n["name"] or n["edid"]
    for c in r["conditions"]:
        if c["fn"] == "GetIsVoiceType" and c["args"]:
            v = c["args"][0]
            race = next((x for k, x in VOICE_RACE if k in v), "any")
            return race, "female" if "Female" in v else "male" if "Male" in v else "any", v
    fac = next((c["args"][0] for c in r["conditions"] if c["fn"] == "GetInFaction" and c["args"]), "any")
    return "any", "any", fac


def band(r):
    c = next((c for c in r["conditions"] if c["fn"] == "GetRelationshipRank"), None)
    return f"rank {c['op']} {c['value']}" if c else "any"


def main() -> int:
    if "ARGONIA_PRIVATE" not in os.environ and len(sys.argv) < 3:
        sys.exit("set ARGONIA_PRIVATE or pass EXTRACT_DIR and OUT_DIR")
    base = pathlib.Path(os.environ.get("ARGONIA_PRIVATE", ".")) / "dialogue" / "skyrim"
    src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else base
    out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else base / "groups"
    out.mkdir(parents=True, exist_ok=True)
    npcs = {}
    for line in (src / "npcs.jsonl").open():
        n = json.loads(line)
        npcs[n["edid"]] = n
    groups = {f"greetings-{r}": [] for r in RACES + ["any"]}
    for g in ("trade-and-service", "place-and-directions", "rumours-and-advice", "creatures-and-danger",
              "quest-arcs", "topics-general", "scenes"):
        groups[g] = []
    for line in (src / "infos.jsonl").open():
        r = json.loads(line)
        texts = [x["text"] for x in sorted(r["responses"], key=lambda x: x["n"]) if x["text"]]
        if not texts:
            continue
        k = kind(r)
        race, sex, who = speaker(r, npcs, None)
        topic = r["topic"]["prompt"] or r["prompt"] or r["topic"]["subtype"]
        text = " ".join(f"[{i + 1}] {t}" for i, t in enumerate(texts))
        row = (f"sk{r['info'].replace(':', '-')} | {k} | {race}/{sex} | {who} | {r['topic']['quest'] or '-'} | "
               f"disp:{band(r)} | topic:{topic} | {text}")
        if k in ("greeting", "bark"):
            g = f"greetings-{race}"
        elif k == "service":
            g = "trade-and-service"
        elif k == "directions":
            g = "place-and-directions"
        elif k == "rumour":
            g = "rumours-and-advice"
        elif k == "scene":
            g = "scenes"
        elif re.search(r"\b(creature|beast|monster|dragon|bandit|wolves|wolf|troll|giant|draugr|skeever|undead|ghost|daedra|vampire)\b", topic + " " + text, re.I):
            g = "creatures-and-danger"
        elif k == "quest":
            g = "quest-arcs"
        else:
            g = "topics-general"
        groups[g].append(row)
    header = "# id | kind | race/sex | speaker-or-faction | quest | relationship band | topic | responses [n] in order\n"
    for name, rows in groups.items():
        (out / f"{name}.txt").write_text(header + "\n".join(rows) + "\n")
        print(f"{name}: {len(rows)} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
