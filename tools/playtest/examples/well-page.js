/* A dungeon's page for the fixture quest well.yaml, in the shape of tools/newworld/design_pages/play/FORMAT.md. It's for the tests, so it has no map. */
(globalThis.DESIGNS = globalThis.DESIGNS || {}).well = {
  name: "The Well House", kind: "A made-up dungeon for the tests", facts: "Three rooms and a side room", short: "An old well house under a hill.",
  parts: [
    ["What the place is", "The people who lived on this hill drank from a spring that drove them out of their minds. The last of them who could still think shut it behind a great stone and stayed on the wrong side of it."],
    ["How you find out the story", "The beds are all in one room, with the doors tied shut from outside. The door further down has the last words of the people on it."],
    ["Who's here now", "Weeps-At-Wells, who came down to listen to the water, and the mudcrabs that came in with it."],
  ],
  stops: [
    { sort: "way", name: "The wet stair", text: "A stair goes down under the hill. Water runs down one side of it. It smells of copper. At the foot, four small beds stand in a row, and each has straps of rotten leather on its frame.",
      quest: { "quest.example.well": { enters: "example-well-house" } } },
    { sort: "story", name: "The listening room", text: "An old Argonian woman sits with her ear against a clay pipe. Roots as thick as your arm have come through the wall beside her and go on down through the floor.",
      quest: { "quest.example.well": { has: ["npc.example.weeps"], gives: [
        { need: "who-cracked-it", how: "said", by: "topic.example.ask-roots", miss: "You don't talk to her." }] } } },
    { sort: "find", name: "The potter's corner", side: "Wet clay footprints go off behind the roots.", text: "Somebody has been mending the pipes here. A pot of wet clay stands on the floor, with the print of a small hand in it.",
      quest: { "quest.example.well": { has: ["thing.example.clay"], gives: [
        { need: "clay", how: "done", by: "thing.example.clay", miss: "You don't look behind the roots." }] } } },
    { sort: "puzzle", name: "The carved door", text: "A stone door fills the passage. It has writing cut into it from top to bottom, and no handle or lock. A carved face in the middle of it has an open mouth and an open ear.",
      answer: "The door listens. Say the word that the writing tells you to say, and it opens.", then: "Two mudcrabs come at you out of the water behind it.",
      quest: { "quest.example.well": { has: ["thing.example.tablet"], gives: [
        { need: "water-maddens", how: "read", by: "thing.example.tablet", gate: "The word that opens the door is in the writing on it." }] } } },
    { sort: "story", name: "The seal", text: "A round stone as tall as you closes the end of the passage. A root has grown into it and split it from side to side, and water runs out of the crack. Behind it you can hear a great deal more.",
      quest: { "quest.example.well": { stage: [30, 40, 50], has: ["thing.example.seal"], gives: [
        { need: "who-cracked-it", how: "seen", words: "A root has grown into it and split it from side to side" }] } } },
  ],
};
