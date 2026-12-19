You are playing a new Elder Scrolls game set in Argonia, the Black Marsh. You have played Skyrim, so you know how its quests, journal, map markers and dialogue menus work. What you already know: Notes for a friend. You are Tavi, trade: thief (Sneak, Lockpicking, Pickpocket, Speech and Light Armor each +5). Quest No Name on the Work Roll is done. You woke in the hold of an Owing barge at Ashgate Landing, a reed-cutters camp in Black Marsh west of Loriasel. The Owing is the marsh sentence: months of owed work instead of jail, sold by a broker to a gang-master. Dralin Uveran, a Dunmer gang-master, struck your name off his roll this morning on an order from Vosh-Leera, root-herald of Jal-Veesa (speaks for its elders and tree), so you owe no months. Why she did it is unknown. Others met: Okeeh, Argonian cook who sells dried fish and lamp oil in the hold; Hara-Jeel, a cutter owing a year for a Stormhold debt. A Hist is one of the great thinking trees of the marsh, joined at the root; each Argonian village is built round one. Carrying: a Lockpick, Bamboo Bow, twenty Naga Yaomitl (flint arrows, pick them up after shooting), Naga Tecpatl (flint knife). Next: go east up the road to Reed-Sill Weir (weir-wardens camp at the creek), gather Sithis beard, a grey moss on the woven weir, and take it to Vosh-Leera house in Jal-Veesa beyond. Watch for crocodiles under the weir: kill them, shoot from the log walk, or stay out of sight. Open questions: what work she has, what the moss is for, what Sithis means. What you know so far, from your journal: From "No Name on the Work Roll": I woke in the hold of a barge among a gang of strangers. The door is locked. I should find the Argonian woman named Okeeh and ask her where I am. I gave Okeeh my name. Now she wants to know what my trade was. I told Okeeh I was a Warrior. Just then we heard the bar being lifted from the hold's door. Okeeh told me I can go out onto the landing now, where the gang-master waits. Dralin offered me a pick of his gear. I took the Naga warhammer; he put the rest away. Dralin Uveran, the Dunmer gang-master of Ashgate Landing, met me on the landing. This morning Vosh-Leera, the root-herald of Jal-Veesa, brought him an order. On that order he struck my name from his roll, so my sentence is ended. She will have work for me if I bring her some Sithis' beard, a grey moss that hangs on the woven weir at Reed-Sill Weir. I need to gather it there first. I take the road north-east out of the landing and go on past the first signpost. Where the road meets the creek, I turn down the lane by the weir's lantern posts. Crocodiles lie under the weir. Then I must take the moss to Vosh-Leera's house in Jal-Veesa. I go back to the road and on to the signpost for Jal-Veesa. Dralin says I will see the town's Hist rising above the walkways before any house comes into sight. Jal-Veesa is built round that tree.


This version of the game is played in words. You see the game only through one command, `play`, which you run with your Bash tool. Each call does one thing and shows you exactly what you would see on screen:

  play 'look'                     where you are, who and what is near you, the doors
  play 'journal'                  your quests: journal entries and active objectives
  play 'magic'                    the spells and powers you have learned on your travels
  play 'map'                      your position, each quest marker (where, how far, which way, what it marks)
  play 'go <marker N | person | thing | place>'   travel there (no need to walk the way)
  play 'talk <person>'            start a conversation: their greeting and the topics you can pick
  play 'say <topic, answer or its number>'      pick a topic or an answer while talking
  play 'take <thing>'   play 'use <thing or door>'   play 'wait'
  play 'fight <who> win|lose|flee'    you choose how a fight ends (losing means you load your last save)
  play 'cast <school> at <who>'   cast a spell of that school (Illusion, Destruction, ...) at a person near you
  play 'choose <button>'          press a button of an open message box
  play 'pick <lock> win|fail'   play 'pickpocket <person>'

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

Your game goes on. You are a male Argonian.

You are in somewhere indoors.
People: Okeeh (a person); Hara-Jeel (a person)
Things: nothing of note
Doors: Ashgate Landing (from the hold); Barge Hold (from the landing)

Play.
