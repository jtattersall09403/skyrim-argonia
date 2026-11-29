You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes after The Vault's Stone (complete). I am a Reel-Ka under Never-Writes-Twice (Nesh-Deeka's House, Helstrom). Done: The Kings Gate, Fort Chalkmoth, The Thief's Stone, The Vault's Stone. At Gemin I took the Seal-Stone of the Kings straight away; the Warden of the Vaults, Restless Dead and Unbound Rearguard were listed there, but taking it started no fight. I did NOT read the Tablet of the Kings beside it, so its contents are unknown. The journal at the start of this quest listed: Lockpick x2, Naga-Cuauololli, Unbound-Note, Voh-Vastei-Armour, Eye-Setting, Keystone, Grave-Stake, Paralysis-Poison x3, Bronze-Disc, Parchment-Map, Rapier, Keep-Key, Reelka-Cuirass, Reelka-Helm, Seal-Stone-Thief, 1350 gold; the Kings stone was added after. The Warden's Vault Key from the earlier notes was not in that list, and those notes had the Kings stone as already held when it was not yet listed. Next: the remaining stone, Vorannuhl (deepest hall, worst), should still be marked; bring all three to Never-Writes-Twice before anyone goes near the gate at Teku-Sul Spire. Background from earlier notes: the Eye of Argonia used in place at the Root can heal every Hist; the Unbound under Cuts-the-Old-Knot drain sap for a draught to kill the Root guardian and want the Eye. At Blackrose Corvus Ulvius died in the gate duel, turning the Blackguards' heirs hostile, and I killed raj-kaal Okaz-Teel for the key. Ennodius Vanin (the Collector) was alive in the hall, says he left me a note in Gideon, will not bid against my order, offers a side riddle leading to something made for the Root guardian, and wears a Kothringi silver ring that helps with locks and pockets. Still unknown: Gideon note and riddle, the guardian, the masked thief, Umbriel, who moans in the Chalkmoth cellar (Tsleel-Vaku bars it, Never-Writes-Twice has the key), the Jal-Veesa knot on the fort sap jars.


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

You are at Vorannuhl.
People: Hesh-Var (quest marker); Sarpa Raider; Plague-Dead of Vorannuhl
Doors: Door to Vault of the Household (locked)

*** Quest started: The Deepest Hall ***
Journal: The third seal-stone lies in the vault of Vorannuhl's deep halls, behind a door of bronze that no pick will open. Sarpa raiders shelter in the outer yard, and one of them, Hesh-Var, carries the bronze key. The raiders will all attack if they see me.
Objective: Get the Bronze Key of Vorannuhl from Hesh-Var in the outer yard. (marker: Hesh-Var, Vorannuhl)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
