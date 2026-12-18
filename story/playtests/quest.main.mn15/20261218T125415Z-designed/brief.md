You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for picking up this save. The Kings Gate is complete. Bell Station: Meer-Tasi (steward, sells waterbreathing potions; I bought none) identified Teku-Sul Spire; Sees-Below, head diver, wants to see the gate open. I travelled there with no potion and had no trouble. At the gate the ghost of Sul-Xeeth, priest of the last king, said the lowest halls lead to the Root, where all Hist roots meet; the Eye of Argonia (cut from Hist amber) sits there and a hand on it can send strength down every root; the kings sealed it so no one hand would hold it. Three seal-stones open the gate: Blackrose Prison warden vault (from a masked thief who died in the cells), flooded vaults of Gemin, deepest hall of Vorannuhl. In Helstrom, Never-Writes-Twice (she) said the Eye used in place can heal every tree, the Unbound under Cuts-the-Old-Knot drain sap to brew a draught to kill the Root guard and want the Eye. She made me Reel-Ka (Warrior), gave Reel-Ka cuirass and helm, 300 gold, free beds in Archwarden forts, and ordered: take all three stones before the Unbound and bring them to her before anyone goes near the gate. All three marked; Blackrose easiest, Vorannuhl worst. I did not tell her about or ask about the fort. Still open from Fort Chalkmoth: Sakeeus-Wan offered 100 gold to kill three Sarpa raiders (not done); Jal-Veesa Hist sap jars in the store; gaoler Tsleel-Vaku guards a locked cellar with moaning behind it, says Never-Writes-Twice has the key; uncertain Speech line: they sleep and dream; unknown whether the tree-minder is complicit. Be wary of handing over stones until that is explained. Carried before the reward: 2 lockpicks, Naga-Cuauololli, Unbound note, Voh-Vastei armour, Eye setting, keystone, grave stake, 3 paralysis poison, bronze disc, parchment map, rapier, keep key, 1050 gold, now plus 300 gold, cuirass and helm.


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

How you play: you are a new player who wants to understand the story and decide for yourself. Read what people say, what you read and what your journal tells you. Pick a topic when you want to know something, as a player would. Never try to test or break the game. The game expects a character of your build to favour this way through where there is a choice: rest.

Milestones: whenever your journal changes, the game pauses and asks you four questions: what is going on, what you are expected to do next and where, what options you have, and whether there is any word, name, person or thing you do not understand. Answer them honestly from what the game has shown you, in your own words, numbered, with   play 'answer' '1. ... 2. ... 3. ... 4. ...' --think '...'
Say plainly when you do not know something; never guess to fill a gap. The game accepts nothing else until you answer.

When the quest ends, the game asks for your notes: what you now know and have, as you would tell a friend picking up your save. Give them with answer, then stop. If you are truly stuck, or the game says you have used all your commands, give the same notes with
  play end '...'
and stop.

---
Your game has just begun. This is what you see:

A new game.

You are at Kyrenos.
People: Thalia Anthemis (quest marker); Dead Player; Dead Player; Dead Player; Dead Player
Things: Thalia's Chime-Hammer; Thalia's Chime-Frame
Thalia Anthemis walks up to you and speaks.
Thalia Anthemis: Thalia Anthemis, as the player comes down the stair. Tells: she was chime-master of this hall; the living do not come here; she asks what they want of the dead. Checks: nothing. Does: nothing.

*** Quest started: The Singing Door ***
Journal: The second seal-stone lies in Orestheia, the Kothringi capital, behind a door that opens only to the knights' music. Never-Writes-Twice said that the music is still remembered at Kyrenos, a music-hall in the Banujha Basin whose dead still play. I should go to Kyrenos first and find who remembers the tune.
Objective: Learn the knights' tune at Kyrenos. (marker: Kyrenos, Thalia Anthemis)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
