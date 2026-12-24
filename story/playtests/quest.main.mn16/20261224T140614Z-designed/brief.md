You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for whoever picks up: DONE: The Kings Gate is complete. Never-Writes-Twice (Runners Room, Helstrom) sent me to learn which drowned tower was marked; Meer-Tasi at Bell Station said Teku-Sul; the ghost of priestess Sul-Xeeth at the Kings Gate, deep in Teku-Sul, told me the rest (I walked past the three Drowned Attendants in the east halls without fighting or turning them). The gate is shut to the Root, needs three seal-stones: Blackrose Prison warden vault (east of Blackrose; gate-captain outside may deal), Orestheia (deep marsh south-east of Helstrom past Ixu-Maan and Gaxu-Reet; door opens to knights music, learn it first at Kyrenos crypt west of Kharaxos), Vorannuhl (south slope of mesa east of Noota Nara). The Eye is a jewel at the Root that lets whoever touches it give strength to every Hist at once; the last king thought that too much for one hand. A beast older than the kings is behind the gate. NOW: I am a Reel-Ka, rank 2 of Toh-Reel-Ka per the game (journal says third rank). She wants all three stones before the Unbound get any, and nobody near the gate until she has all three. CARRY: Diver Necklace, Reel-Ka Cuirass and Helm, 1100 gold expected (800 plus 300; fares did not seem to be charged). Old notes mentioned Vanin Rubbing and about 900 gold but this game started with an empty journal. STILL OPEN from earlier notes: Fort Chalkmoth cellar, on the mesa above Noota Nara. UNKNOWN: what Never-Writes-Twice intends with the Eye, what the beast is, what moans at Chalkmoth.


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

How you play: you are a new player who wants to understand the story and decide for yourself. Read what people say, what you read and what your journal tells you. Pick a topic when you want to know something, as a player would. Never try to test or break the game. The game expects a character of your build to favour this way through where there is a choice: fight.

Milestones: whenever your journal changes, the game pauses and asks you four questions: what is going on, what you are expected to do next and where, what options you have, and whether there is any word, name, person or thing you do not understand. Answer them honestly from what the game has shown you, in your own words, numbered, with   play 'answer' '1. ... 2. ... 3. ... 4. ...' --think '...'
Say plainly when you do not know something; never guess to fill a gap. The game accepts nothing else until you answer.

When the quest ends, the game asks for your notes: what you now know and have, as you would tell a friend picking up your save. Give them with answer, then stop. If you are truly stuck, or the game says you have used all your commands, give the same notes with
  play end '...'
and stop.

---
Your game has just begun. This is what you see:

A new game.

You are at Noota Nara.
People: Leaves-Two-Tracks (quest marker)
A quest marker points to Never-Writes-Twice, at The Xanmeer.

*** Quest started: The Deepest Hall ***
Journal: One of the seal-stones is in the deepest hall of Vorannuhl, a Velothi ruin on the south slope of the mesa, east of Noota Nara. I don't know what I would be walking into. Noota Nara is the nearest village to it, so I should ask there before I go in. Never-Writes-Twice may be able to tell me how to get there.
Objective: Ask in Noota Nara about Vorannuhl. (marker: Noota Nara, Leaves-Two-Tracks, Never-Writes-Twice)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
