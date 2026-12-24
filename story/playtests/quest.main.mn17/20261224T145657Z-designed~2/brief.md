You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for whoever picks up. DONE: I have all three seal-stones of the Kings' Gate in my pack: Blackrose (from the warden's vault in Blackrose Prison), Orestheia (from the kings' vault in the Kothringi city, where a tablet said that whoever uses the Eye strengthens every root and whoever lifts it parts the trees), and Vorannuhl (from a dead Dunmer lord's vault; I lifted the key off a Sarpa raider). I am a Reel-Ka, the third rank of the Toh-Reel-Ka. Never-Writes-Twice, the order's officer in the Runners' Room of Helstrom's Xanmeer, wants to see all three before anyone goes near the gate. The gate is at the bottom of Teku-Sul Spire, the drowned tower with its top broken off, south-west of Bell Station; I have been there once, past three Drowned Attendants in the east halls, and spoke to the ghost of the priestess Sul-Xeeth. Behind it are a beast and the Eye of Argonia, which can heal every sick Hist. The Unbound under Cuts-the-Old-Knot want it too. Never-Writes-Twice says that Cuts was one of the order who went mad on sap and killed the people watching her. I also went to Fort Chalkmoth on my own errand: jars of sap from Jal-Veesa stand above a locked cellar, the gaoler said "They sleep, and they dream", and I heard moaning from more than one throat, though Never-Writes-Twice had told me it was the wind. CARRY: Diver's Necklace (water breathing), Reel-Ka armour, about 900 gold. OPEN QUESTIONS: why the Unbound seal a tree with poison after they drain it; how the order always knows where the Unbound have been ("We listen"); who is in that cellar.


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

How you play: you are a new player who wants to understand the story and decide for yourself. Read what people say, what you read and what your journal tells you. Pick a topic when you want to know something, as a player would. Never try to test or break the game. The game expects a character of your build to favour this way through where there is a choice: fight. Where the quest offers a choice of how it ends, you mean to take this one: e-believed.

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
A quest marker points to Never-Writes-Twice, at The Xanmeer.

*** Quest started: At the Kings' Gate ***
Journal: I have all three of the seal-stones that open the Kings' Gate. Never-Writes-Twice wants to see them before anyone goes near it, so I should go to her in the Runners' Room of the Xanmeer in Helstrom.
Objective: Show the three seal-stones to Never-Writes-Twice in the Runners' Room in Helstrom. (marker: Never-Writes-Twice)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
