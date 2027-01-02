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
People: Sesk

Play.
