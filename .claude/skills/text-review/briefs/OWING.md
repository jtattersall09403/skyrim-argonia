# Rewrite every line that explains the Owing

Read first: /home/ubuntu/.argonia/wt/topics-context/story/lore/topics/labour-and-bondage.md sections 1-3 (what the
Owing is: an arbitrator or the elders turn a wrong into a count of days of work, always days; the debtor works them
for the one they wronged or whoever holds the Owing; then it is over), the dialogue-write skill section 4
(/home/ubuntu/.argonia/wt/topics-context/.claude/skills/dialogue-write/SKILL.md) and the owner's rules in
/home/ubuntu/.argonia/wt/topics-context/story/design/owner-bar.md "People and talk".

The owner, on a rewritten line: "'Her household already owes days of work, because one of them did a wrong' is clunky
and forced, and as a player I am thinking what does that mean? 'did a wrong' also sounds quite stupid."

/home/ubuntu/.argonia/scratch/topics-context/owing.txt lists every line that mentions the Owing, `[file:line or
path] topic | text`. Open each line's file to read the speaker's other lines and the facts of the case (who owes,
for what, to whom, how many days). For each line that explains or leans on the Owing:
- a player who has never heard the word understands it from that line, in natural speech: who owes, what exactly
  they must do (work how many days, at what, for whom) and why, in ordinary words ("he stole nets", "she broke a
  promise", "he hurt a man in a fight"), never "owes days of work" or "did a wrong";
- use only facts the files give; where a file does not say the wrong or the count, have the speaker say what they
  would know in plain words, or leave that part out, and never invent a new fact about a named person;
- the count is always in days, never months, weeks or years;
- each speaker says it their own way (trade, mood, tie to the person); no two lines share a wording;
- keep every other fact, direction and intent of the line; no ", and" joining clauses; nothing squeezed;
- a line that only uses the word where the player has already been told it, and reads clearly, may stay.
Write JSON {id: new text} to /home/ubuntu/.argonia/scratch/topics-context/owing.new.json, the id exactly as in the
list (without the brackets) and for a yaml line keep the file:line form. Then read your new lines as a stranger and
fix any that do not pass. Do not start sub-agents. Return "done" and five of your new lines.
