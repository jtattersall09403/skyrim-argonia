You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: You are Tarin, Voh-Vastei of Nesh-Deeka house (Xanmeer, Helstrom). The Drowned Street is complete. Nesh-Deeka sent me to Hums-the-Long-Note, elder of the Chime-Keepers, in the Kothringi greathouse at Toklea (apprentice Reeh-Tus, a chime-maker). She wanted her family grave-stake from the chest in the drowned street of Zul-Etha, among crocodiles; I took it without any fight and gave it to her. In return: the Kothringi keystone opens the tomb of a knight-captain at Eurydike, a ruined hall a short walk north-east of Gideon. His knights last guarded the old kings road to the Root, and in the song he is buried with the thing that marked the way. Nesh-Deeka paid 100 gold and marked Eurydike on the map. Next: open the tomb before the Unbound, who are already asking Gideon diggers about Eurydike. Nesh-Deeka would not say how she knows that. Carried: Kothringi Keystone, silver setting, lockpicks, Cure Poison potions, Voh-Vastei armour, Hist blessing; the grave-stake was given away. Gold: previous total plus this 100, less any travel fares if they were charged (I used go). Still unknown: what marked the way, the way to the Root, the beast, the seal paste, where Cuts-the-Old-Knot is, whether the Teel-Fen tree lives. Oddity: NPC speech still reads as writer notes (Tells, Checks, Does, stage numbers, topic ids) rather than dialogue.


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

How you play: you are a new player who wants to understand the story and decide for yourself. Read what people say, what you read and what your journal tells you. Pick a topic when you want to know something, as a player would. Never try to test or break the game. The game expects a character of your build to favour this way through where there is a choice: trapdoor.

Milestones: whenever your journal changes, the game pauses and asks you four questions: what is going on, what you are expected to do next and where, what options you have, and whether there is any word, name, person or thing you do not understand. Answer them honestly from what the game has shown you, in your own words, numbered, with   play 'answer' '1. ... 2. ... 3. ... 4. ...' --think '...'
Say plainly when you do not know something; never guess to fill a gap. The game accepts nothing else until you answer.

When the quest ends, the game asks for your notes: what you now know and have, as you would tell a friend picking up your save. Give them with answer, then stop. If you are truly stuck, or the game says you have used all your commands, give the same notes with
  play end '...'
and stop.

---
Your game has just begun. This is what you see:

A new game.
Map marker added: Fort

You are at Fort Chalkmoth.
People: Sakeeus-Wan (quest marker); Sarpa Raider; Sarpa Raider; Sarpa Raider
Doors: Door to Fort Chalkmoth Keep (locked); Door to Fort Chalkmoth Guardroom

*** Quest started: The Cellar Door ***
Journal: I want to know what is in the cellar of Fort Chalkmoth. The Unbound say that something moans down there, and Never-Writes-Twice says that it's the wind. The fort belongs to the Archwardens. It stands on the mesa above Noota Nara, two boats beyond Archon by way of Inoja. This is my own errand and not the order's, which wants me at Bell Station. Either can come first.
Objective: Get into Fort Chalkmoth and find a way down to its cellar. (marker: Sakeeus-Wan)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
