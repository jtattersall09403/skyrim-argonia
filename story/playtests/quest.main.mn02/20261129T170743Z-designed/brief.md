You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for a friend. You are Tavi, trade: thief (Sneak, Lockpicking, Pickpocket, Speech and Light Armor each +5). Quest No Name on the Work Roll is done. You woke in the hold of an Owing barge at Ashgate Landing, a reed-cutters camp in Black Marsh west of Loriasel. The Owing is the marsh sentence: months of owed work instead of jail, sold by a broker to a gang-master. Dralin Uveran, a Dunmer gang-master, struck your name off his roll this morning on an order from Vosh-Leera, root-herald of Jal-Veesa (speaks for its elders and tree), so you owe no months. Why she did it is unknown. Others met: Okeeh, Argonian cook who sells dried fish and lamp oil in the hold; Hara-Jeel, a cutter owing a year for a Stormhold debt. A Hist is one of the great thinking trees of the marsh, joined at the root; each Argonian village is built round one. Carrying: a Lockpick, Bamboo Bow, twenty Naga Yaomitl (flint arrows, pick them up after shooting), Naga Tecpatl (flint knife). Next: go east up the road to Reed-Sill Weir (weir-wardens camp at the creek), gather Sithis beard, a grey moss on the woven weir, and take it to Vosh-Leera house in Jal-Veesa beyond. Watch for crocodiles under the weir: kill them, shoot from the log walk, or stay out of sight. Open questions: what work she has, what the moss is for, what Sithis means.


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

How you play: you are a new player who wants to understand the story and decide for yourself. Read what people say, what you read and what your journal tells you. Pick a topic when you want to know something, as a player would. Never try to test or break the game.

Milestones: whenever your journal changes, the game pauses and asks you four questions: what is going on, what you are expected to do next and where, what options you have, and whether there is any word, name, person or thing you do not understand. Answer them honestly from what the game has shown you, in your own words, numbered, with   play 'answer' '1. ... 2. ... 3. ... 4. ...' --think '...'
Say plainly when you do not know something; never guess to fill a gap. The game accepts nothing else until you answer.

When the quest ends, the game asks for your notes: what you now know and have, as you would tell a friend picking up your save. Give them with answer, then stop. If you are truly stuck, or the game says you have used all your commands, give the same notes with
  play end '...'
and stop.

---
Your game has just begun. This is what you see:

A new game.

You are at Reed-Sill Weir.
People: Young Crocodile; Young Crocodile; Mudcrab; Mudcrab
Things: Sithis' Beard (quest marker)

*** Quest started: The Dry Tree ***
Journal: Dralin Uveran told me that Vosh-Leera, the root-herald of Jal-Veesa, who had me freed, will have work for me if I bring her some Sithis' beard, a grey moss hanging on the woven weir at Reed-Sill Weir. Crocodiles lie under the weir; they will come for me if they see me. First I need to pick the moss.
Objective: Pick Sithis' beard at Reed-Sill Weir. (marker: Sithis' Beard)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
