You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for picking up this save. The Cellar Door is complete. At Fort Chalkmoth (Archwarden fort, Chixathe Mesa) I met wall captain Sakeeus-Wan, who offered to open the keep and pay 100 gold if the three Sarpa raiders on the western approach died; I did not kill them or collect. I went in through the guardroom without his leave. In the quartermaster's store upstairs, jars of Hist sap are stacked, tied with the knot of the tree-minder of Jal-Veesa, the town whose sick Hist I first saw; the fort has no Hist. Gaoler Tsleel-Vaku of my own order, the Toh-Reel-Ka, guards the locked cellar door, says he has no key and that Never-Writes-Twice keeps it. I tried Persuade; the game showed a Speech 50 check whose line, if it holds, is: They sleep, and they dream. That is all they do down there. I did not mark it pass or fail, so treat it as uncertain. Something moans behind the door; I did not get in or pick the lock. Open: who is down there, why the order feeds them sap, Never-Writes-Twice's part (they dismissed the question), whether the tree-minder is complicit, why the Unbound drain trees, where the Eye of Argonia lies. Next: the order's hunt at Bell Station, islet east of Lilmoth by boat from Lilmoth; the divers there should know which drowned tower. Be careful about telling Never-Writes-Twice what you saw. Carried going in: Toh-Wo Rapier, lockpicks, 3 Grey Seal paralysis poison, bronze disc, Old Silver Setting, Unbound note, keystone, Vanins Rubbing, Unbound Recipe for the Seal, about 950 gold; I did not take a sap jar or spend anything.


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
Map marker added: Bell-Station

You are at Bell Station.
People: Meer-Tasi (quest marker); Sees-Below (quest marker)

*** Quest started: The Kings' Gate ***
Journal: Never-Writes-Twice says the marked tower is one of the drowned spires off Lilmoth, and the divers of Bell Station will know which. My own errand to Fort Chalkmoth may wait or come first. Meer-Tasi, the steward of Bell Station, on an islet east of Lilmoth, is the one to ask which tower the stone marks.
Objective: Ask Meer-Tasi, the steward of Bell Station, which tower the marker stone shows. (marker: Meer-Tasi, Sees-Below)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
