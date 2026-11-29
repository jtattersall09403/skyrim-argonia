You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for picking up my save. The Deepest Hall is complete. I lifted the Bronze Key of Vorannuhl from Hesh-Var in the outer yard unseen (no fight), unlocked the Vault of the Household, and took the Seal-Stone of the Kings from the Household Hoard. I did not fight the Lord of Vorannuhl; he had nothing to say. The journal now says to bring all three stones to Never-Writes-Twice in Nesh-Deeka's House in Helstrom, as her orders said. It also says the other two stones, in Blackrose Prison and the flooded vaults of Gemin, stay marked on the map until taken. That conflicts with what I came in knowing: that I already held those two stones, with about 50 gold, rapier, lockpicks, 3 Grey Seals, 3 Unbound Seals and the Warden Vault Key. The journal check at the start of this session showed nothing carried and 0 gold, and I have not rechecked since, so open the journal and verify the inventory first. My earlier notes also name the Kings Gate at Teku-Sul Spire off Lilmoth as the destination for the three stones; I do not know how that fits with the Helstrom delivery. The Gemin tablet says the Eye, if lifted, parts every tree from every other, and if used where it sits strengthens them. Still unknown: what the Root and Eye truly are, whether Ennodius Vanin is the real master (his Kothringi silver ring aids locks and pockets), and what is moaning in the Fort Chalkmoth cellar, which I have not checked.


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

You are at Helstrom.
People: Never-Writes-Twice (quest marker)

*** Quest started: At the Kings' Gate ***
Journal: I carry all three seal-stones of the Kings' Gate. Never-Writes-Twice ordered them brought to her, at the back of Nesh-Deeka's House in Helstrom.
Objective: Bring the three seal-stones to Never-Writes-Twice in Nesh-Deeka's House, Helstrom. (marker: Never-Writes-Twice)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
