You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for whoever picks up. DONE: I set out for the Kings' Gate with all three seal-stones in my pack (Blackrose, Orestheia, Vorannuhl). I am a Ka-Deelith, the fourth rank of the Toh-Reel-Ka, with the rank's pike and boots. Never-Writes-Twice's orders: open the gate, use the Eye of Argonia where it sits and never lift it, then bring the stones back to her in the Runners' Room of Helstrom's Xanmeer. I am at the bottom of Teku-Sul Spire, the drowned tower south-west of Bell Station, in front of the gate. Cuts-the-Old-Knot of the Unbound was waiting at the gate. She told me what the order is: it has people locked in the cellar of Fort Chalkmoth, feeds them Hist sap, and they dream whatever any tree has seen; she was one for nine years and Never-Writes-Twice had the key. If the Eye is used where it sits, every tree is healed, the dreamers see through them all again, and she dies of the sap in her. She wants it lifted: that parts the trees for good and ends the dreams, but perhaps three trees in ten die, nobody knows which. I believed her enough not to kill her, and we go in together. I haven't promised her the Eye. I have a Diver's Necklace (water breathing), healing potions, three cures for poison, and about 900 gold. MN13 told me that a beast lives behind the gate and was there before the kings.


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

How you play: you are a new player who wants to understand the story and decide for yourself. Read what people say, what you read and what your journal tells you. Pick a topic when you want to know something, as a player would. Never try to test or break the game. The game expects a character of your build to favour this way through where there is a choice: close.

Milestones: whenever your journal changes, the game pauses and asks you four questions: what is going on, what you are expected to do next and where, what options you have, and whether there is any word, name, person or thing you do not understand. Answer them honestly from what the game has shown you, in your own words, numbered, with   play 'answer' '1. ... 2. ... 3. ... 4. ...' --think '...'
Say plainly when you do not know something; never guess to fill a gap. The game accepts nothing else until you answer.

When the quest ends, the game asks for your notes: what you now know and have, as you would tell a friend picking up your save. Give them with answer, then stop. If you are truly stuck, or the game says you have used all your commands, give the same notes with
  play end '...'
and stop.

---
Your game has just begun. This is what you see:

A new game.
The screen fades to black.
[Message box]
  The gallery goes dark for a moment. Cuts-the-Old-Knot swears under her breath. When you can see again, the ghost of Sul-Xeeth is standing beside the gate.

You are at Teku-Sul Spire.
A quest marker points to Sockets of the Kings' Gate, at Teku-Sul Halls.
Nobody and nothing of note is here.

*** Quest started: The Guardian ***
Journal: I have all three seal-stones, and I'm in front of the Kings' Gate at the bottom of Teku-Sul Spire. The gate has three empty sockets, one for each stone. Something is alive in the hall behind it.
Objective: Set the three seal-stones in the sockets of the Kings' Gate. (marker: Sockets of the Kings' Gate)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
