You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: At the Kings Gate is complete. I brought the three seal-stones to Never-Writes-Twice in Helstrom, who did not take them, made me Ka-Deelith (War-Teacher) and gave me the Ka-Deelith Pike plus Toh-Reel-Ka gauntlets and boots (asking about the pike picked it). Her orders were to use the Eye where it sits, bring the stones back and kill Cuts-the-Old-Knot. At Teku-Sul, Cuts said the Toh-Reel-Ka serve the ruling Xeech-Leel and keep sap-fed dreamers in the Fort Chalkmoth cellar (the moaning) to watch the marsh through the trees; she was one for nine years. I believed her; I did not fight her. She will fight the guardian beside me. I have promised her nothing about the Eye. Next: set the three stones in the Kings Gate (still locked when last looked), face the guardian, then choose: use the Eye (heals trees, restores the order sight, and its power runs through Cuts if she lives) or lift it or let her lift it (parts all trees, ends dreams, about three in ten trees die with their villages). Inventory at start of this session, before the new gifts: three Seal-Stones of the Kings, Bronze-Key, Rapier, 2 Lockpicks, Keep-Key, Keystone, Eye-Setting, Grave-Stake, 3 Paralysis-Poisons, Bronze-Disc, Parchment-Map, Naga-Cuauololli, Unbound-Note, Voh-Vastei-Armour, Reelka cuirass and helm, 1350 gold (not rechecked since). Unknown: the guardian, proof of Cuts claims (cellar not checked), how she escaped, and whether Ennodius Vanin plays a part.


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

You are at Teku-Sul Spire.
Things: Sockets of the Kings' Gate (quest marker)
Doors: The Kings' Gate (locked)

*** Quest started: The Guardian ***
Journal: The three seal-stones go into the empty sockets of the Kings' Gate.
Objective: Set the three seal-stones in the Kings' Gate. (marker: Sockets of the Kings' Gate)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
