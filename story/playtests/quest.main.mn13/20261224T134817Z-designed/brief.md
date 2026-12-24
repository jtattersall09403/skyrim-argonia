You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for whoever picks up Tarin. DONE: The Grey Tooth is complete. Went from Helstrom to Skeith Isle; slipped past the Collector (Ennodius Vanin) hirelings into the Grey Tooth cave. The niche was empty; took Vanin\x27s Rubbing: the captain of the Stormwidow ordered the stone taken (181, twenty years ago), and Vanin sold that news to the Unbound, it seems, meaning to buy the stone from whoever survives. Took the Kings\x27 Marker Stone from the ballast crate in the Stormwidow\x27s hold without fighting the three Unbound scouts. Wounded scout Tah-Leesh, outside the wreck, was told the stone shows where the Root is. Gave the stone to Never-Writes-Twice; she paid 100 gold and kept it. CARRY: Vanin\x27s Rubbing; 800 gold before her 100, so about 900. (I still had 800 when last checked; my notes list the Toh-Wo Rapier and the Old Parchment Map from before, but the journal did not show them as carried.) HEARD, NOT PROVEN: the seven towers are the drowned spires off Lilmoth; Bell Station divers will know which one is marked. Cuts-the-Old-Knot (Unbound leader) says anyone serving the Toh-Reel-Ka should ask what moans in the cellar of Fort Chalkmoth; Never-Writes-Twice says it is only the wind, and she brought the subject up herself. OPEN: Bell Station, east of Lilmoth (the order\x27s errand), or Fort Chalkmoth, on the mesa above Noota Nara, two boats beyond Archon. Either order. I would check the cellar. UNKNOWN: what the Root is, what the Eye that Vanin wants is, which spire is marked, what moans in the cellar. ODDITY: speech still reads as writer notes (Tells, Checks, Does, stage numbers, topic ids).


This version of the game is played in words. You see the game only through one command, `play`, which you run with your Bash tool. Each call does one thing and shows you exactly what you would see on screen:

  play 'look'                     where you are, who and what is here, the doors, the quest markers
  play 'journal'                  your journal entries, objectives, what each marker points at, what you carry
  play 'go <place | person | thing | marker N>'   travel there (no need to walk the way)
  play 'talk <person>'            start a conversation: the topics you can pick
  play 'say <topic or its number>'   pick a topic while talking; add pass or fail when the game asks for a check
  play 'take <thing>'   play 'use <thing or door>'   play 'read <thing>'
  play 'fight <who> win|lose'     you choose how a fight ends (losing means you load your last save)
  play 'pick <lock> win|fail'   play 'pickpocket <person> win|fail'
  play 'choose <button label or number>'   pick a button when a message box offers choices
  play 'name <your name>'         answer when the game asks your name

Every command carries --think: a sentence or two in your own voice as a player at the screen, saying what you make of what is happening and why you do this next. For example:
  play 'look' --think 'I have just arrived. Before I do anything I want to see who is around.'
Use single quotes around each argument. Run one command at a time and read what comes back before the next.

How you play: you are a new player who wants to understand the story and decide for yourself. Read what people say, what you read and what your journal tells you. Pick a topic when you want to know something, as a player would. Never try to test or break the game. The game expects a character of your build to favour this way through where there is a choice: sneak.

Milestones: whenever your journal changes, the game pauses and asks you four questions: what is going on, what you are expected to do next and where, what options you have, and whether there is any word, name, person or thing you do not understand. Answer them honestly from what the game has shown you, in your own words, numbered, with   play 'answer' '1. ... 2. ... 3. ... 4. ...' --think '...'
Say plainly when you do not know something; never guess to fill a gap. The game accepts nothing else until you answer.

When the quest ends, the game asks for your notes: what you now know and have, as you would tell a friend picking up your save. Give them with answer, then stop. If you are truly stuck, or the game says you have used all your commands, give the same notes with
  play end '...'
and stop.

---
Your game has just begun. This is what you see:

A new game.

You are at Helstrom.
Doors: Door to Runners' Room

Play.
