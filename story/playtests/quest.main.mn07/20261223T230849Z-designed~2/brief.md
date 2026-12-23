You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: 1. I am Tarin, Voh-Vastei of the Toh-Reel-Ka, in Nesh-Deeka house in Helstrom. The Eye of Argonia (priest-king jewel of Hist amber, at the Root under the sea, behind a sealed gate) is wanted by the Unbound under Cuts-the-Old-Knot, who drain Hist trees and brew sap into a draught, maybe to kill the beast that keeps the Root. We want the Eye first to heal the trees. 2. Glass Eye quest done: stall Eye in Gideon was glass; I got its real silver setting from the smugglers chest at Gideon South Watch (picked the lock unseen). Inside the band is scratched Pale Harvest, a East Empire Company cargo ship sunk in Hatandros Bight, east coast south of Thorn. The Collector (E. Vanin) and the Unbound have also hunted the Eye. 3. I have the Voh-Vastei armour, about 400+ gold (paid 20 to Calo, 10 to Neetra-Lai, plus 100 from Nesh-Deeka), 2 lockpicks (one used?), the silver setting, Cure Poison potions, Hist blessing. Rootworm costs 25 gold from Cheeval-Xu. 4. Next: find the wreck of the Pale Harvest in Hatandros Bight; ask Nesh-Deeka for the next task. Unknown: the beast, the way to the Root, the seal paste, where Cuts-the-Old-Knot is, whether the Teel-Fen tree lives. Oddity: the rootworm ride and trips between places happened with no ride scene, and Cheeval-Xu repeated the same line when asked twice.

You like to walk and see the country, and you save your gold where you can.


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

How you play: you are a new player who wants to understand the story and decide for yourself. Read what people say, what you read and what your journal tells you. Pick a topic when you want to know something, as a player would. Never try to test or break the game. The game expects a character of your build to favour this way through where there is a choice: quiet.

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
Doors: Door to Runners' Room

Play.
