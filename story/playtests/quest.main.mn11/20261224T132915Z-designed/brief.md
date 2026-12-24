You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for whoever picks up Tarin. DONE: Down into Vicrium. Nesh-Deeka sent me for the contents of the knights strongbox. Ah-Zish had locked the lower galleries after a roof fall and asked 100 gold for the key; I did not pay, went in by the flooded Old Lower Adit, and took the Old Parchment Map (seven towers in the sea, an island with a tooth-like crag). The smugglers there did not fight me. I showed the map to Nesh-Deeka, who made me Toh-Wo (Secret-Speaker, second rank of the Toh-Reel-Ka), paid 200 gold and gave me the Toh-Wo Rapier. I then showed the map to her officer, Never-Writes-Twice (back desk, Helstrom), whom I now report to; she gave it back to me. NEXT: the crag is the Grey Tooth, a seamark on Skeith Isle off the east coast, and I am to go there. No marker or route yet. HEARD, NOT PROVEN: she says Cuts-the-Old-Knot, leader of the Unbound, was once of the order, went mad on sap and killed her watchers, and that I should not listen to her. UNKNOWN: what the seven towers mean, what is on Skeith Isle, how Nesh-Deeka knows what the Unbound are doing. EARLIER THREAD from what I knew at the start, not shown in this journal: the Kothringi keystone and the knight-captain tomb at Eurydike north-east of Gideon; the game did not know a way to Eurydike when I tried. ODDITY: speech still reads as writer notes (Tells, Checks, Does, stage numbers, topic ids).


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

How you play: you are a new player who wants to understand the story and decide for yourself. Read what people say, what you read and what your journal tells you. Pick a topic when you want to know something, as a player would. Never try to test or break the game. The game expects a character of your build to favour this way through where there is a choice: sneak.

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

Play.
