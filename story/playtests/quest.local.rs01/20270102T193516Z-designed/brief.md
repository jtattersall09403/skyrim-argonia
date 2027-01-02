You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: The House of the Eye is complete. You are Tarin, now a Voh-Vastei (apprentice) of the Toh-Reel-Ka, working with Nesh-Deeka (Runners Room, Xanmeer, Helstrom). KNOWN: The Eye is a jewel cut from hardened red Hist sap. It can join all the trees or cut each off so the young never wake; the tablets do not say what decides which. It lies at the Root, a far greater house of the old kings, deep under water behind a gate under the sea (per the old songs); every tree sends a root down to it. A vast coiled beast older than the kings guards it. Nine warriors drank sap to face it and seven died. The Unbound letter (Walks-at-Low-Water to Cuts-the-Old-Knot) says they need far more sap, so more trees will be drained. Nesh-Deeka believes Cuts-the-Old-Knot means to kill the beast, take the Eye and cause the destruction; that is her belief. GOAL: find the Root first, use the Eye where it sits to heal the trees, and kill Cuts-the-Old-Knot. NEXT: an Eye of Argonia is for sale in Gideon to the west (most are glass; find where this one came from). The rootworm goes there from the Helstrom city tree; Nesh-Deeka finds the way when you are ready. HAVE: Xanmeer light armour, boots, gloves and helmet, 200 gold, a Runners Room key (your chest by the table), a key to Nesh-Deeka house (spare mat). I also picked up the letter and an empty sap jar in the house; check the inventory for them and for dungeon items. UNKNOWN: where the Root or its gate is, how to use the Eye, what the beast is, where Cuts-the-Old-Knot is, why drained trees are sealed. OPEN FROM BEFORE: Heem-Jasa can teach alchemy; I never saw whether Sesk left. ODD: much dialogue showed as writer notes (Tells, Does, sets stage) instead of speech; my purse read 0 gold at the start of this quest though I had about 150, yet ales could still be bought; travelling to Nedhiel by name took me to her empty net-loft while the marker was elsewhere.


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

You are at Jal-Veesa.
People: Vosh-Leera

Play.
