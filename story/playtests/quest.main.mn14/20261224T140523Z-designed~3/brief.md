You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for whoever picks up Tarin. DONE: The Kings Gate. Meer-Tasi at Bell Station named the cut-short tower as Teku-Sul Spire; I slipped past the three Drowned Attendants and found the locked Kings Gate and the ghost of the priestess Sul-Xeeth. Reported to Never-Writes-Twice; she made me a Reel-Ka (Warrior, third rank). CARRY: Diver Necklace (water breathing), Reel-Ka Cuirass, Reel-Ka Helm. GOLD: I had 800 at the start and she added 300; fares of about 130 each way were mentioned, but I did not check the total afterwards. My save showed no Rubbing or other items at the start. KNOW: Three seal-stones open the gate, and only all three together. Behind it is the way to the Root, where all Hist roots meet, and the Eye, a jewel cut from the last great amber, which lets whoever touches it there strengthen every tree at once. The last king thought that too much for one hand. A beast older than the kings lives in the hall behind the gate. NEXT, any order: (a) Blackrose Prison, east of Blackrose, stone in the warden vault; inmates attack strangers, but the gate-captain outside may deal. (b) Vorannuhl, south slope of the mesa east of Noota Nara, deepest hall. (c) Orestheia, south-east of Helstrom past Ixu-Maan and Gaxu-Reet, the worst one; first get the knights music from the crypt under the stage at Kyrenos, west of Kharaxos. She wants all three before the Unbound get one, and nobody near the gate until she has all three. ALSO OPEN: Fort Chalkmoth, above Noota Nara near Vorannuhl; the Unbound leader says ask what moans in the cellar. I did not go. I would check it before handing her any stone. UNKNOWN: what she means to do with the Eye, what the beast is, what moans. ODDITY: speech still reads as writer notes (Tells, Does, stage numbers, topic ids); two Speaks-first options appeared as menu items; the rank message says 2 while the journal says third.
 MY WAY: I don't make deals with robbers and I don't pay them. I shoot them off their walls and go in by force.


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

How you play: you are a new player who wants to understand the story and decide for yourself. Read what people say, what you read and what your journal tells you. Pick a topic when you want to know something, as a player would. Never try to test or break the game. The game expects a character of your build to favour this way through where there is a choice: force.

Milestones: whenever your journal changes, the game pauses and asks you four questions: what is going on, what you are expected to do next and where, what options you have, and whether there is any word, name, person or thing you do not understand. Answer them honestly from what the game has shown you, in your own words, numbered, with   play 'answer' '1. ... 2. ... 3. ... 4. ...' --think '...'
Say plainly when you do not know something; never guess to fill a gap. The game accepts nothing else until you answer.

When the quest ends, the game asks for your notes: what you now know and have, as you would tell a friend picking up your save. Give them with answer, then stop. If you are truly stuck, or the game says you have used all your commands, give the same notes with
  play end '...'
and stop.

---
Your game has just begun. This is what you see:

A new game.

You are at Blackrose Prison.
People: Corvus Ulvius (quest marker); Blackguard Heir; Blackguard Heir; Blackguard Heir; Blackguard Heir; Blackguard Heir; Blackguard Heir; Blackguard Heir; Blackguard Heir; Blackguard Heir
Doors: Door to Raj-Kaal's Hall (quest marker)
A quest marker points to Never-Writes-Twice, at The Xanmeer.
A quest marker points to Blackrose, at Blackrose.
Corvus Ulvius walks up to you and speaks.
Corvus Ulvius: Corvus Ulvius, at his post on the marsh path. He speaks first. Tells: that's far enough; he is captain of the gate here, and anyone who goes past him without his leave is shot from the walls. So what do they want with the Rose (its answer is topic.mn14-terms). Does: nothing.

*** Quest started: The Thief's Stone ***
Journal: The thief's seal-stone is in the warden's vault at Blackrose Prison. The prison is just east of Blackrose, over the marsh from the quay. The people who live in it attack strangers, but their gate-captain stands outside, on the way from Blackrose, and I may be able to deal with him. Never-Writes-Twice can tell me how to get to Blackrose.
Objective: Get into Blackrose Prison. (marker: Corvus Ulvius, Blackrose, Never-Writes-Twice, Door to Raj-Kaal's Hall)

The game pauses. Answer these four questions from what the game has shown you, in your own words, numbered, in one command: answer '1. ... 2. ... 3. ... 4. ...'
1. What is going on? (who you work for, what has happened, why it matters, as far as you know)
2. What are you expected to do next, and where?
3. What options do you have for doing it? (the ways through you can see, and any choice in front of you)
4. Is there any word, name, person or thing you do not understand? Do you know how you could find out?

Play.
