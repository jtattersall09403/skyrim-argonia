You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for a friend picking up Tarin's save. Quest The House of the Eye is done. I work for the Toh-Reel-Ka, now a Voh-Vastei (apprentice); handler is Nesh-Deeka, Runners' Room, Xanmeer, Helstrom. Got: Xanmeer light armour set (armor, boots, gloves, helmet), 200 gold, Runners' Room key (the chest by the table is mine), key to Nesh-Deeka's house (spare mat to sleep on), and I took the Letter to Cuts-the-Old-Knot in the house. Check the purse and inventory: my journal showed 0 gold and nothing carried at the start, and boats and drinks went through without any charge shown. I did not check for other loot I described taking in the dungeon. Known: the Eye is a jewel cut from hardened red Hist sap; it can join every tree or cut every one off, and what decides which is not said. It lies under a greater house the old songs call the Root, shut behind a gate under the sea, ringed by roots and an ancient faceless coiled beast. Nine warriors drank sap to face it and seven died. The Unbound want a far stronger sap draught, so they will keep draining trees; Cuts-the-Old-Knot sent people to Xal-Bok to confirm. Nesh-Deeka believes she means to take the Eye and cause destruction. Goals: find the Root, use the Eye where it sits to heal the trees, kill Cuts-the-Old-Knot. Next lead: an Eye of Argonia for sale in Gideon to the west (probably glass; find out where it came from). Rootworm from Helstrom's city tree; ask Nesh-Deeka the way when ready. Unknown: where the Root is, where Cuts-the-Old-Knot is, how to get past the beast. Older threads from before: Heem-Jasa teaches alchemy and sells ingredients; Sesk's fate after her cage was unconfirmed. Odd things: dialogue still shows as writer notes (Tells, sets stage, the player); Nedhiel's drinks needed the evening, which I got by waiting.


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
People: Cheeval-Xu
Doors: Door to South Watch Cellar; Door to Runners' Room

Play.
