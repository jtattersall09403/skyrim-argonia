You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Save notes, Tarin. The Handler is complete. I am in Helstrom, last at Nesh-Deeka's House. I am now a Voh-Vastei (apprentice) of the Toh-Reel-Ka. Ranks upward: Toh-Wo, Reel-Ka, Ka-Deelith, Toh-Nassa. The order was made by the Xeech-Leel (the ruling People of the New Beginning) in 4E 98-100 to stop any tree or tree-allied group bringing another Umbriel, the flying city called through Lilmoth's mad tree; it answers to their council. Next lead: an Eye of Argonia is for sale in Gideon's market, west; most are glass, so find where it came from. Go by rootworm from the root pool under the city tree, paying Cheeval-Xu. The Eye: priest-king jewel of Hist amber, said to be the knot joining every root, able to pour strength down every root if used where it sits. It lies at the Root, under the sea off the coast, behind a gate the last priest-king sealed; nobody knows the way. The order wants it found before the Unbound, and me to use it there to heal the trees. Unbound: tribeless cult under Cuts-the-Old-Knot, who wants the Eye; they drain Hist trees and send jars through camps. My theory, which Nesh-Deeka agreed with but nobody has proven: the sap draught is to kill the beast that keeps the Root. Keel-Raa was an Unbound go-between at the Boatmen's Lodge; I took his jar from his pack without a fight and gave it to Nesh-Deeka. Carrying: 2 lockpicks, the Unbound note, Naga-Cuauololli, Voh-Vastei armour (cuirass, boots, gauntlets, helm), about 350 gold by my count (150 plus 200). Order traders will now deal with me. Still unknown: the seal paste, where Cuts-the-Old-Knot is, whether the Teel-Fen tree lives, what the beast is, how to open the gate. Oddity: many dialogue replies showed as third-person notes (Tells, Checks, Does) instead of spoken lines.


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

You are at Gideon.
People: Ovinius Calo (quest marker)
Things: Eye of Argonia (Glass)
A quest marker points to Rootworm Landing (Helstrom), at Helstrom.

*** Quest started: The Glass Eye ***
Journal: Nesh-Deeka made me a Voh-Vastei of the Toh-Reel-Ka and gave me my first lead: someone in Gideon's market is selling an "Eye of Argonia". She said most such eyes are glass. She wants to know where this one came from. I should ride the rootworm from the pool under Helstrom's city tree to Gideon and find the dealer who sells it.
Objective: Find the dealer selling the Eye of Argonia in Gideon's market. (marker: Ovinius Calo, Rootworm Landing (Helstrom))

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
