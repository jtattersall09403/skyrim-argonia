You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: I am Tarin, working for Vosh-Leera of the Toh-Reel-Ka. The Sap Camp quest is complete. Known: the Unbound Sap-Takers, a cult of the tribeless led by Cuts-the-Old-Knot (an Argonian woman who stays away from her crews), cut a scar, fill jars and press in grey paste they call the seal. Heem-Jasa's young tree at Teel-Fen Weir was drained this way and may die. Jars go to Karsh-Naal Camp and on to Cuts-the-Old-Knot, for a draught tied to something called the Eye. I picked the lock on Sesk's cage; she is the Naga who drew sap for them and told me this. She wanted out with the price of a boat, but I saw no payment or confirmation that she left. Vosh-Leera paid me 100 gold, so I had about 150; the rootworm fare is 25 to Weeltul, and I saw no message showing it was taken, so check the purse. Heem-Jasa will teach me alchemy and sells sap, fungus and eggshells. Next: ride the rootworm from Jal-Veesa's Hist pool to the pool under Helstrom's city tree, leaving at the air pocket; ask root-tender Cheeval-Xu the way to Nesh-Deeka's House near the raft landing. Unknown: what the Eye is, what is in the draught or seal, why they seal drained trees, where Cuts-the-Old-Knot is. Odd: some dialogue showed as writer-style notes (Tells, Checks, sets stage, the player) instead of speech; the cage could not be picked from the cage-side view, only from the camp.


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
In a dungeon you go through its rooms in order, and these take the place of go:
  play 'try <what you make of this place, and what you would do>'   say it before you go on; the game then tells you how it goes
  play 'on'                       go further in (from a side way: back to where you turned aside)
  play 'look'                     look about for anything you have not noticed, only when you would as a player
  play 'explore <n>'              go and see something that looking showed you
  play 'leave'                    go back out
Solving, fighting and sneaking always come out well once you have said what you would do. What matters is what you understood. Say so when something makes no sense to you.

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
People: Cheeval-Xu (quest marker); Okeem-Zuul; Hulun-Kesh; Neeza-Kai; Gahzeel; Vuh-Jeedus; Tuxeel-Ra; Nine-Teeth; Ruweel-Ta; Tzalun; Sleeps-Last; Wujeel; Haj-Teesh; Weighs-Every-Coin; Raxeela-Hut; Uxal-Dee; Sakka-Zuul; Seesa-Lur; Meshu-Ka; Taleeka-Ma; Poles-Upriver; Okaw-Neesa; Nuexa-Lei; Lumeexa; Jeenaxi; Lieshu; Jeelixus; Paxu-Lei; Neeshal; Ruusa-Wan; Xuhal-Teeus; Deetsa-Hul; Hixee-Ra; Oleeka-Tsun; Saxeena; Shuxeeta; Huzeel-Tan; Bexeeh-Tul; Xilsa-Jee; Ekaneesh; Taxeel-Wan; Juxee-Meen; Nolu-Jeel; Heeshu; Ohanga-Tsei; Meeja-Tsoi; Tsiraxi; Ajum-Teel; Eleexa-Bur; Ooxa-Leet; Heetaxi; Kassa-Weel; Zeexa-Num; Tsaxi-Rei; Gathe-Ru; Kuxeesh; Weeruk-Ta; Ruxa-Neel; Gaxeel-Oru; Tseeja-Num; Ooleesha; Mulaxi-Re; Xeeko-Dul
Things: Chest; Bed
Doors: Door to Runners' Room (unlocked)
A quest marker points to Nesh-Deeka, at The Xanmeer.

*** Quest started: The House of the Eye ***
Journal: Vosh-Leera sent me to the order's handler, Nesh-Deeka, in Helstrom, the oldest city. She sends out the city's runners from the Runners' Room of the Xanmeer. The Xanmeer is the great stone hall at the far end of Helstrom's main street. Weeltul sends riders there by the rootworm from Jal-Veesa's Hist pool for twenty-five gold. Vosh-Leera told me to go that way, because the overland way to Helstrom is too dangerous for me yet. The worm comes up at the root landing under Helstrom's city tree. Cheeval-Xu, the root-tender there, can point the way to the Xanmeer.
Objective: Speak to Nesh-Deeka in the Runners' Room of the Xanmeer, Helstrom. (marker: Nesh-Deeka, Cheeval-Xu)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
