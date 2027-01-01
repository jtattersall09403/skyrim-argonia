var Paper = (typeof globalThis !== "undefined" ? globalThis : window).Paper;
(function () {
// Ninth Shaft: the squares, and the things and people that the page's map draws. The squares are written by tiles.py; the rest is by hand, from design.md beside this.
/* tiles:start, written by tiles.py */
const GRID = {
shaft: { legend: {"a": {"h": -5.14, "say": "timber landing on the stair"}, "b": {"h": -5.57, "say": "steps"}, "c": {"h": -6.0, "say": "steps"}, "d": {"h": -6.43, "say": "steps"}, "e": {"h": -6.86, "say": "steps"}, "f": {"h": -7.29, "say": "steps"}, "g": {"h": -7.71, "say": "steps"}, "h": {"h": -8.14, "say": "steps"}, "i": {"h": -8.57, "say": "steps"}, "j": {"h": -8.57, "say": "timber landing on the stair"}, "k": {"h": -5.14, "say": "steps"}, "l": {"h": -17, "say": "burnt timbers, 5 metres below the landing", "pool": "drop"}, "m": {"h": -9.0, "say": "steps"}, "n": {"h": -4.71, "say": "steps"}, "o": {"h": -9.43, "say": "steps"}, "p": {"h": -4.29, "say": "steps"}, "q": {"h": -9.86, "say": "steps"}, "r": {"h": -3.86, "say": "steps"}, "s": {"h": -10.29, "say": "steps"}, "t": {"h": -3.43, "say": "steps"}, "u": {"h": -10.71, "say": "steps"}, "v": {"h": -3.0, "say": "steps"}, "w": {"h": -11.14, "say": "steps"}, "x": {"h": -2.57, "say": "steps"}, "y": {"h": -11.57, "say": "steps"}, "z": {"h": -2.14, "say": "steps"}, "A": {"h": -12.0, "say": "steps"}, "B": {"h": -1.71, "say": "timber landing on the stair"}, "C": {"h": -1.71, "say": "steps"}, "D": {"h": -1.29, "say": "steps"}, "E": {"h": -0.86, "say": "steps"}, "F": {"h": -0.43, "say": "steps"}, "G": {"h": -12, "say": "the landing"}, "H": {"h": 0, "say": "the top of the stair"}, "I": {"h": 0, "say": "wet grass"}},
  tiles: `
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
                             ##############
                             #aabcdefghijj#
                             #aabcdefghijj#
                             #kkllllllllmm#
                             #nnlllllllloo#
                             #ppllllllllqq#
                             #rrllllllllss#
                             #ttlllllllluu#
                             #vvllllllllww#
                             #xxllllllllyy#
                             #zzllllllllAA#
                             #BBCDEF#GGGGG#
                             #BBCDEF#GGGGG#
                     #############HH#######
                     #IIIIIIIIIIIII##
                     #IIIIIIIIIIIII#
                     #IIIIIIIIIIIII#
                     #IIIIIIIIIIIII#
                     #IIIIIIIIIIIII#
                     #IIIIIIIIIIIII#
                     #IIIIIIIIIIIII#
                     #IIIIIIIIIIIII#
                     #IIIIIIIIIIIII#
                     #IIIIIIIIIIIII#
                     #IIIIIIIIIIIII#
                     ###############
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 ` },
mine: { legend: {"a": {"h": -12}, "b": {"h": -38, "pool": "well", "ceil": 32, "say": "steps cut in the rock, under the water"}, "c": {"h": -37.1, "pool": "well", "ceil": 31.1, "say": "steps cut in the rock, under the water"}, "d": {"h": -9, "noclimb": 1, "say": "a timber platform, 3 metres up, boarded in underneath, with the boards leaning out"}, "e": {"h": -39, "pool": "well", "ceil": 33, "say": "the hauling well, black water 22.6 metres down"}, "f": {"h": -38.2, "pool": "well", "ceil": 32.2, "say": "steps cut in the rock, under the water"}, "g": {"h": -36.2, "pool": "well", "ceil": 30.2, "say": "steps cut in the rock, under the water"}, "h": {"h": -35.2, "pool": "well", "ceil": 29.2, "say": "steps cut in the rock, under the water"}, "i": {"h": -33.2, "pool": "well", "ceil": 28, "say": "a stone sill at the foot of the well, a metre and a half above the water"}, "j": {"h": -33.7, "pool": "well", "ceil": 28, "say": "the sill, going down in steps"}, "k": {"h": -34.2, "pool": "well", "ceil": 28, "say": "the lowest dry step of the sill"}, "l": {"h": -9.0, "say": "steps"}, "m": {"h": -9.6, "say": "steps"}, "n": {"h": -10.2, "say": "steps"}, "o": {"h": -10.8, "say": "steps"}, "p": {"h": -11.4, "say": "steps"}, "q": {"h": -12, "ceil": 1.9, "say": "a crawl of a passage through fallen rock"}, "r": {"h": -12, "noclimb": 1, "say": "old staging, 8 metres above the floor of the cavern"}, "s": {"h": -20, "pool": "drop", "say": "burnt timbers, some of them on end: the lower staging, where it fell"}, "t": {"h": -10.2, "say": "a shelf of rock, 10 metres above the floor of the cavern"}, "u": {"h": -15.33, "say": "a refuge hole cut in the side wall"}, "v": {"h": -20, "pool": "drop"}, "w": {"h": -20}, "x": {"h": -20, "say": "old planks over a hole"}, "y": {"h": -20.0, "say": "the ore track, falling one metre in three"}, "z": {"h": -19.67, "say": "the ore track, falling one metre in three"}, "A": {"h": -19.33, "say": "the ore track, falling one metre in three"}, "B": {"h": -19.0, "say": "the ore track, falling one metre in three"}, "C": {"h": -18.67, "say": "the ore track, falling one metre in three"}, "D": {"h": -18.33, "say": "the ore track, falling one metre in three"}, "E": {"h": -18.0, "say": "the ore track, falling one metre in three"}, "F": {"h": -17.67, "say": "the ore track, falling one metre in three"}, "G": {"h": -17.33, "say": "the ore track, falling one metre in three"}, "H": {"h": -17.0, "say": "the ore track, falling one metre in three"}, "I": {"h": -16.67, "say": "the ore track, falling one metre in three"}, "J": {"h": -16.33, "say": "the ore track, falling one metre in three"}, "K": {"h": -16.0, "say": "the ore track, falling one metre in three"}, "L": {"h": -15.67, "say": "the ore track, falling one metre in three"}, "M": {"h": -15.33, "say": "the ore track, falling one metre in three"}, "N": {"h": -15.0, "say": "the ore track, falling one metre in three"}, "O": {"h": -14.67, "say": "the ore track, falling one metre in three"}, "P": {"h": -14.33, "say": "the ore track, falling one metre in three"}, "Q": {"h": -14.0, "say": "the ore track, falling one metre in three"}, "R": {"h": -13.67, "say": "the ore track, falling one metre in three"}, "S": {"h": -13.33, "say": "the ore track, falling one metre in three"}, "T": {"h": -13.0, "say": "the ore track, falling one metre in three"}, "U": {"h": -12.67, "say": "the ore track, falling one metre in three"}, "V": {"h": -12.33, "say": "the ore track, falling one metre in three"}, "W": {"h": -19.0, "say": "a refuge hole cut in the side wall"}},
  tiles: `
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
                                                ####################
                                             ####aaaaaaaaaaaaaaaaaa#
                                            #####aaaaaaaaaaabbcaaaa#
                                            #ddddaaaaaaaaaaaefgaaaa#
                                            #ddddaaaaaaaaaaaefhaaaa#
                                            #ddddaaaaaaaaaaaijkaaaa#
                                            #ddddaaaaaaaaaaaaaaaaaa#
                                            #ddddaaaaaaaaaaaaaaaaaa#
                                            #ddddaaaaaaaaaaaaaaaaaa#
                                            #ddddaaaaaaaaaaaaaaaaaa#
                                            #ddddaaaaaaaaaaaaaaaaaa#
                                            #ddddaaaaaaaaaaaaaaaaaa#
                                            #ddddaaaaaaaaaaaaaaaaaa#
                                         ####aallaaaaaaaaaaaaaaaaaa#
                                         #aaaaammaaaaaaaaaaaaaaaaaa#
                                         #aaaaannaaaaaaaaaaaaaaaaaa#
                                    #### ####aaooaaaaaaaaaaaaaaaaaa#
                                    #aa#### #aappaaa################
                                    #aaaaa# #aaaaaaa#
                                    #aaaaa# #aaaaaaa#                  ##########
                                    ####aa# #aaaaaaa#                  #aaaaaaaa#
                                       #aa# #########                  #aaaaaaaa####
                                     ###aa##############################aaaaaaaaqqq#
                                     #aaaaaaaaaaaa##rrrrrrrrrrrrrrrrrraaaaaaaaaa##q#
                                     #aaaaaaaaaaaa##rrrrrrrrrrrrrrrrrraaaaaaaaaa##q#
                                     #aaaaaaaaaaaa##rrsssssssssssssss###aaaaaaaa##q#
                                     #aaaaaaaaaaaaaarrsssssssssssssss###aaaaaaaa##q#######
                                     #aaaaaaaaaaaaaarrssssssssssssssss####p#######qqqqqqq#   ############
                                     #aaaaaaaaaaaa##ssssssssssssssssss####o#     #######q#   #aaaaaaaaaa#
                                     #aaaaaaaaaaaa##ssssssssssssssssssttttt#           #q#####aaaaaaaaaa#
                                     #aaaaaaaaaaaa##ssssssssssssssssssttttt#           #qqqqqqaaaaaaaaaa#
                                     #aaaaaaaaaaaa##ssssssssssssssssssttttt#           #######aaaaaaaaaa#
                                     #aaaaaaaaaaaa##ssssssssssssssssssttttt#      ####       #aaaaaaaaaa#
                                     ###############ssssssssssssssssss######      #uu#       #aaaaaaaaaa#
                          ##########################vvvvvvvvvvvvvvvvvv#############uu#########aaaaaaaaaa#
                          #wwwwwwwwwwwwwwwwxxxwwwwwwvvvvvvvvvvvvvvvvvvyzABCDEFGHIJKLMNOPQRSTUVaaaaaaaaaa#
                          #wwwwwwwwwwwwwwwwxxxwwwwwwvvvvvvvvvvvvvvvvvvyzABCDEFGHIJKLMNOPQRSTUVaaaaaaaaaa#
                          #wwwwwwwwwwwwwwwwwwwwwwwwwvvvvvvvvvvvvvvvvvvyzABCDEFGHIJKLMNOPQRSTUVaaaaaaaaaa#
                          ###########################vvvvvvvvvvvvvvvv###WW####################aaaaaaaaaa#
                                                    #vvvvvvvvvvvvvvvv# #WW#                  ############
                                                    ##vvvvvvvvvvvvvv## ####
                                                     ###vvvvvvvvvv###
                                                       ############
 
 ` },
vale: { legend: {"a": {"h": -34, "say": "open grass"}, "b": {"h": -35.2, "pool": "lake", "say": "shallows"}, "c": {"h": -40, "pool": "lake", "say": "the lake"}, "d": {"h": -39.5, "pool": "lake", "say": "fallen rock, sloping up to the mouth of the tunnel"}, "e": {"h": -38.8, "pool": "lake", "say": "fallen rock, sloping up to the mouth of the tunnel"}, "f": {"h": -38.1, "pool": "lake", "say": "fallen rock, sloping up to the mouth of the tunnel"}, "g": {"h": -37.4, "pool": "lake", "say": "fallen rock, sloping up to the mouth of the tunnel"}, "h": {"h": -32, "say": "a stone step of the xanmeer, 2 metres up"}, "i": {"h": -36.6, "pool": "lake", "say": "a bank under the lake, with the skeleton of a bird lying on it"}, "j": {"h": -30, "say": "the upper step of the xanmeer"}, "k": {"h": -39.4, "pool": "lake", "say": "the shore, sloping down to the bed of the lake"}, "l": {"h": -38.7, "pool": "lake", "say": "the shore, sloping down to the bed of the lake"}, "m": {"h": -34, "ceil": 3}, "n": {"h": -38.0, "pool": "lake", "say": "the shore, sloping down to the bed of the lake"}, "o": {"h": -37.3, "pool": "lake", "say": "the shore, sloping down to the bed of the lake"}, "p": {"h": -34, "ceil": 2.4}, "q": {"h": -36.6, "pool": "lake", "say": "the shore, sloping down to the bed of the lake"}, "r": {"h": -35.9, "pool": "lake", "say": "the shore, sloping down to the bed of the lake"}, "s": {"h": -35.2, "pool": "lake", "say": "shallows, with the stones showing"}, "t": {"h": -34, "say": "black sand"}, "u": {"h": -34, "ceil": 1.3, "say": "ferns higher than a person: nothing is seen through them but under the fronds"}, "v": {"h": -20, "say": "the ledge"}, "w": {"h": -34, "say": "the trunk of a tree fern"}, "x": {"h": -30, "say": "the top of the rock, 4 metres up"}, "y": {"h": -20.58, "say": "steps"}, "z": {"h": -21.17, "say": "steps"}, "A": {"h": -21.75, "say": "steps"}, "B": {"h": -22.33, "say": "steps"}, "C": {"h": -34.0, "say": "steps"}, "D": {"h": -22.92, "say": "steps"}, "E": {"h": -33.42, "say": "steps"}, "F": {"h": -23.5, "say": "steps"}, "G": {"h": -32.83, "say": "steps"}, "H": {"h": -24.08, "say": "steps"}, "I": {"h": -32.25, "say": "steps"}, "J": {"h": -24.67, "say": "steps"}, "K": {"h": -31.67, "say": "steps"}, "L": {"h": -25.25, "say": "steps"}, "M": {"h": -31.08, "say": "steps"}, "N": {"h": -25.83, "say": "steps"}, "O": {"h": -30.5, "say": "steps"}, "P": {"h": -26.42, "say": "steps"}, "Q": {"h": -29.92, "say": "steps"}, "R": {"h": -27.0, "say": "steps"}, "S": {"h": -29.33, "say": "steps"}, "T": {"h": -28.75, "say": "steps"}, "U": {"h": -27.58, "say": "steps"}, "V": {"h": -28.17, "say": "steps"}, "W": {"h": -34, "ceil": 1.9}},
  tiles: `
 
 
 
   ############################################################
   #aaaaaaaaaaaaaaaaaaaaaaaaaaaaaabbccccccccccccccccccccccdefg#
   #aaaaaaaaaaaaaaaaaaaaaaaaaaaaaabbccccccccccccccccccccccdefg#
   #aahhhhhhhhhhhhhhhhaaaaaaaaaaaabbccccccccciiiicccccccccdefg#
   #aahhhhhhhhhhhhhhhhaaaaaaaaaaaabbccccccccciiiiccccccccccccc#
   #aahhjjjjjjjjjjjjhhaaaaaaaaaaaabbcciiiiccciiiiccccccccccccc#
   #aahhj##########jhhaaaaaaaaaaaabbcciiiicckkkkkkkkkkkkcccccc#
   #aahhj##########jhhaaaaaaaaaaaabbcciiiiccllllllllllllcccccc#
   #aahhj##mmmmmm##jhhaaaaaaaaaaaabbccccccccnnnnnnnnnnnncccccc#
   #aahhj##mmmmmm#####aaaaaaaaaaaabbccccccccoooooooooiiiiccccc#
   #aahhj##mmmmmmpppppaaaaaaaaaaaabbccccccccqqqqqqqqqiiiiccccc#
   #aahhj##mmmmmmpppppaaaaaaaaaaaabbccccccccrrrrrrrrriiiiccccc#
   #aahhj##mmmmmm#####aaaaaaaaaaaabbkkkkiiiissssssssssssssssss#
   #aahhj##mmmmmm##jhhaaaaaaaaaaaabblllliiiissssssssssssssssss#
   #aahhj##########jhhaaaaaaaaaaaabbnnnniiiissssssssssssssssss#
   #aahhj##########jhhaaaaaaaaaaaabboooooooossssssssssssssssss#
   #aahhjjjjjjjjjjjjhhaaaaaaaaaaaabbqqqqqqqqssssssssssssssssss#
   #aahhhhhhhhhhhhhhhhaaaaaaaaaaaabbrrrrrrrrssssssssssssssssss#
   #aahhhhhhhhhhhhhhhhaaaaaaaaaaaabbbbbbbbbbssssssssssssssssss#
   #aaaaaaaaaaaaaaaaaaaaaaaaaaaaaabbbbbbbbbbssssssssssssssssss#
   #aaaaaaaaaaaaaaaaaaaaaaaaaaaaaabbbbbbbbbbssssssssssssssssss#
   #aaaaaaaaaaaaaaaaaaaaaaaaaaaaaattttttttttttttttttttttssssss#
   #aaaaaaaaaaaaaaaaaaaaaaaaaaaaaattttttttttttttttttttttssssss##
   #aaaaaaaaaaaaaaaaauuuaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaavvvvvvv#
   #aaaaaaawaaaaaaaaauuuaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaavvvvvvv#
   #aaaaaaaaaaaaaaaaaauawaaaaaaaaaaaaaaaaauuuuuuaaaaaaaavvvvvvv#
   #aaauuuuuuuuuuawaaaaaaaaaaaaaaaaaaaaaaauuuuuuauuuaaaavvvvvvv#
   #aawuuuuuuuuuuaaaaaaaaaaaaaaaaaaauuuaaauauauaauuuaaaavvvvvvv#
   #aaaaauuuuuuuauuuuuwaaaaaaaaaaaaauuuaaauaaauaauuaaaaavvvvvvv#
   #aaauuuwauuuuauuuuuuaaaaaaaaaaaaaauuaaaaaaaaaaaaaaaaavvvvvvv#
   #aawuuuaaaaauuuuuuuaaaaaaaxxxxaaaaauaaaaaaaaawaaaaaaavvvvvvv#
   #aaauuuuuaaauuuuuuaaaaaaaaxxxxaaauuaaaaaaaaaaaaaaaaaavvvvvvv#
   #awaauuuuaaaaauaaaaaaaaaaaxxxxaaauuaaaaaaaaaaaaaaaaaavvvvvvv#
   #aaaauuuuaaaaauuuaawaaaaaaxxxxaaauaaaaaaaaaaaaaaaaaaavvvvvvv#
   #aaaawawuuaaaauuuuuuuuaaaaaaaaaaaaaaauuuwaaaaaaaaaaaavvvvvvv#
   #aauuuuuuuaaawaauuuuuuaaaaaaaaaaaaaaauuuuaaaaaaaaaaaavvvvvvv#
   #aauuuuuauaaaauuuauuauaaaaaaaaaaaaaaauuauaaaaaaaaaaaa#####yy#
   #auuuuuuaaaaaauuuwuuauaaauuuuaaaaaaaauaauaaaaaaaaaaaa#   #zz#
   #awuuuuuaaaaaauauaaaaawaauuuuuuwuuaaaaaauuuuuuuaaaaaa#   #AA#
   #auuuuaaaaaaaaaauawaaaauuuuuuuuuuuaaaaaauuuuuuuaaaaaa#####BB#
   #auuuuaaaaaaauuuuuuaaaauuuuuuuauuuuuuaaaaauuuuuuuuwuuaaCC#DD#
   #aauuuaaaaaaauuuuuuaaawuauuuuuauuuuuuaauuuuuuaauuuuuuaaEE#FF#
   #aauauaaauuuuuuuauaaaaauaauuuaauuwuuuaauuwuuuuuuauuuu##GG#HH#
   #aaaaaaaauuuuuauauwaaawaaaaaauwuuuuuaaauuuuuuuuuauuau##II#JJ#
   #aaaauuuuuwauaaawaaaaaaauuuuauuuuauaaaauauuuuuauaaaaa##KK#LL#
   #aaaawuuuuuaaaaaaaaaaaaauwuuaauuuauaaaaaaaaaaaaaaaaaa##MM#NN#
   #aaauuuuuuuaaaawaaaaaaaauaaaaaauaaaaaaaaaaaaaaaaaaaaa##OO#PP#
   #aaauuuuuuaaaaaaaaaaaaaaaaaaaaaaaaaaaaaauuuuaaaaaaaaa##QQ#RR#
   #aaaauuuuuaaauuuuuuuuaaaaaaaaaaaaaauuuaauuuuaaaauuuuu##SSTUU#
   #aaaauauaaaaauuuuuuuuaaaaaaaaaaaaaawuuaaaaauaaaauuuuu##SSTVV#
   #aaaaaaaaaaaaaauuauuaaaaauuuaaaaaaaauuaaaaaaaaaaauauu########
   #aaaaauuuuuaaaaauaaaawaaauuuaaaaaaaaauaaaaaaaaaaaaaaa#
   #aaaaauuuuuaaaaaaaaaaaaawuauaaaaaaaaaaaaaaaaaaaaaaaaa#
   #aaaaaauauaaaaaaaaaaaaaaaaauaaaaaaaaaaaaaaaaaaaaaaaaa#
   #aaaaaauauaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa#
   ############################W#########################
                              #W#
                              #W#
                              ###` },
drown: { legend: {"a": {"h": -37.2, "ceil": 2.2, "pool": "gallery"}, "b": {"h": -37.2, "ceil": 2.4, "pool": "gallery"}, "c": {"h": -36.5, "ceil": 2.4, "say": "fallen rock, sloping up to the air", "pool": "gallery"}, "d": {"h": -35.8, "ceil": 3.6, "say": "air under the roof, and a white rag on the rope", "pool": "gallery"}, "e": {"h": -35.0, "ceil": 2.8, "say": "a step of rock under the water", "pool": "gallery"}, "f": {"h": -34.3, "ceil": 2.1, "say": "a dry ledge of rock", "pool": "gallery"}},
  tiles: `
 
 
 
 
 
 
 
 
 
 
 
 
 
                                         ####
                                         #aa#
                                         #aa#
                                         #aa#
                                         #aa#
                                         #aa#
                                       ###aa####
                                       #bbbbbbb#   ##########
                                       #bbbbbbb#   #cccaaaaa#
                         ########      #bbbbbbb#   #ddcaaaaa#
                         #bbbbbb########bbbbbbb#####dd#######
                         #bbbbbbacddcaaabbbbbbbaaaaccc#
                         #bbbbbbacddcaaabbbcccccaaaaaa#
                         ###############bbbcddd########
                                       #bbbcddd#
                                       #bbbceff#
                                       #########
 
 ` }};
/* tiles:end */
const WOOD = "#8a6238", RED = "#9a4a2e", BONE = "#e9e2cf", DARK = "#4b4e55", ROCK = "#9a9488";
const T = (map, kind, id, at, more) => ({ id, kind, map, at, name: id, ...more });
const F = (map, id, at, face, name, more) => ({ id, map, at, face, name, look: name, truth: name, life: 2, state: "still", ...more });
// clumps of fern, drawn over the fern squares
const FERN = "ferns higher than a person: nothing is seen through them but under the fronds", FERNS = []; GRID.vale.tiles.replace(/^\n+/, "").split("\n").forEach((r, y) => [...r].forEach((c, x) => { if ((GRID.vale.legend[c] || {}).say === FERN && !FERNS.some(a => Math.hypot(a[0] - x, (a[1] - y) * 1.2) < 2.4)) FERNS.push([x, y]); }));
const TRUNKS = []; GRID.vale.tiles.replace(/^\n+/, "").split("\n").forEach((r, y) => [...r].forEach((c, x) => { if ((GRID.vale.legend[c] || {}).say === "the trunk of a tree fern") TRUNKS.push([x, y]); }));
const beams = L => L.map(([x, y, w, d]) => [[x, y], { size: [w, d, .3], colour: "#4a3a2c" }]);
const walk = L => L.map(at => ({ at, wait: 3 }));

Paper.dungeon({
  id: "plain", name: "Ninth Shaft", kind: "Plain", band: "D3", intro: "An old iron mine on a hillside.", truth: "Smugglers live in it.",
  start: { map: "shaft", at: [27, 44], face: "NE" }, items: {}, vars: {},
  maps: {
    shaft: { name: "The shaft", light: .5, ...GRID.shaft, pools: [{ id: "drop", level: -99 }] },
    mine: { name: "The mine", light: .1, ...GRID.mine, pools: [{ id: "well", level: -34.6 }, { id: "drop", level: -99 }] },
    vale: { name: "The valley", light: .8, ...GRID.vale, pools: [{ id: "lake", level: -34.6 }] },
    drown: { name: "The flooded tunnel", light: .1, ...GRID.drown, pools: [{ id: "gallery", level: -34.6 }] }
  },
  things: [
    T("shaft", "body", "deadfall", [35, 28]), T("shaft", "box", "lamp", [33, 37], { size: [.5, .5, .8], colour: "#8fb3bd" }),
    ...beams([[33, 27, 3, .3], [37, 29, .3, 3], [33, 31, .3, 2.4], [36, 32, 2.6, .3], [38, 26, 1.6, .3]]).map(([a, m], i) => T("shaft", "box", "burnt" + i, a, m)),
    T("mine", "gate", "gate", [44, 33.5], { turn: 90, size: [2, .3, 2.4], solid: true, colour: DARK }), T("mine", "box", "gateplanks", [44.3, 33.5], { size: [.2, 2, 2.4], solid: true, colour: WOOD }),
    // the old net on the floor of the low tunnel, with the string through it
    T("mine", "box", "oldnet", [40.5, 39.2], { size: [1.8, 1.3, .1], colour: "#b9a779" }),
    // the bunk room
    ...[[41, 44], [45, 44], [48, 45], [41, 49], [45, 49], [48, 49]].map((a, i) => T("mine", "pillar", "prop" + i, a, { size: [.4, .4, 2.6], solid: true, colour: WOOD })),
    ...[[43, 44], [46, 49], [46, 45]].map((a, i) => T("mine", "box", "hammock" + i, a, { size: [2.6, .8, .5], colour: "#d8c9a4" })), T("mine", "box", "cups", [41.5, 51.3], { size: [2.4, .3, .3], colour: DARK }),
    // the walkway
    ...[[55, 42], [61, 42], [102, 57], [68, 50]].map((a, i) => T("mine", "ore", "vein" + i, a, { size: [1.8, .5, .5], colour: RED })), ...[[56.5, 43], [65, 43]].map((a, i) => T("mine", "cart", "tub" + i, a, { size: [1.8, .8, 1.5], solid: true, colour: WOOD })),
    T("mine", "box", "slab", [61.2, 42.6], { size: [2.6, 1.6, .4], colour: ROCK }), T("mine", "pillar", "post", [62.6, 43.1], { size: [.4, .4, 2.4], solid: true, colour: WOOD }),
    // the foreman's old room, and the archer's ledge
    T("mine", "bed", "bed", [73, 39]), T("mine", "table", "desk", [76, 41.5], { turn: 90, solid: true }), T("mine", "stone", "spur", [70, 48.75], { size: [.8, 2.5, 2.4], solid: true, colour: ROCK }), T("mine", "barrel", "sack", [73, 49.9], { size: [.7, .7, .6], colour: RED }),
    // the ore cart and its track
    T("mine", "cyl", "drum", [99, 49.5], { size: [3, 2.4, 2.2], solid: true, colour: DARK }), T("mine", "lever", "brake", [99, 52], { size: [.3, 1.6, 1.4], solid: true, colour: DARK }), T("mine", "cart", "orecart", [97, 55], { size: [2.4, 1.8, 1.5], solid: true, colour: RED }),
    T("mine", "stone", "oreheap", [83.5, 51.9], { size: [1.8, .7, .8], solid: true, colour: RED }),
    T("mine", "gate", "plankwall", [51, 55], { size: [.4, 3, 2.8], solid: true, colour: WOOD }),
    // the cavern floor
    T("mine", "cart", "row1", [57, 48.5], { size: [1, 9, 1.5], solid: true, colour: WOOD }), T("mine", "cart", "row2", [57, 58], { size: [1, 1.6, 1.5], solid: true, colour: WOOD }),
    ...[48, 49.4, 50.8, 52.2, 53].map((y, i) => T("mine", "bones", "guard" + i, [i % 2 ? 54.6 : 55.6, y - 1], { size: [1.6, .5, .3], colour: BONE })), T("mine", "box", "pictures", [51.7, 48.5], { size: [.3, 4, 1], colour: "#c9a13b" }),
    ...beams([[59, 45, 3, .3], [63, 46, .3, 2.6], [66, 45, 2.8, .3], [61, 48, .3, 2.4], [67, 49, .3, 2.6], [64, 50, 2.6, .3]]).map(([a, m], i) => T("mine", "box", "fallen" + i, [a[0], a[1]], m)),
    // the boards over the hole
    T("mine", "box", "boards", [44, 54.5], { size: [3, 2, .1], colour: WOOD, solid: true }),
    // the hall, and the well
    ...[[45, 25], [63, 33.5], [65, 33.5]].map((a, i) => T("mine", "bed", "hallbed" + i, a)),
    T("mine", "crate", "screen", [46, 33.5], { size: [.9, 3, 2], solid: true, colour: WOOD }),
    T("mine", "bones", "bigbird", [54, 26.5], { size: [8, 2, 4.6], solid: true, colour: BONE }), T("mine", "crate", "crates", [60.8, 26.5], { size: [5.2, .9, 1], solid: true, colour: WOOD }), T("mine", "table", "bench", [61, 31], { size: [2.8, .8, .9], solid: true, colour: WOOD }),
    T("mine", "wheel", "handle", [57.6, 21], { size: [1, .8, 1.2], solid: true, colour: DARK }), ...[22.2, 23.1, 24].map((y, i) => T("mine", "block", "stone" + i, [59, y - .2], { size: [.8, .8, .8], solid: true, colour: ROCK })),
    T("mine", "lever", "stonelever", [63.1, 23.3], { size: [.3, .3, 1.2], colour: DARK }),
    T("mine", "chest", "strongbox", [61, 22], { z: -38.2, size: [1.4, .9, .8], colour: DARK }),
    // the valley
    ...FERNS.map((a, i) => T("vale", "cyl", "fern" + i, a, { size: [3, 2.5, 2], colour: "#7d9a52" })),
    ...[[39.5, 9], [46.5, 7], [41.5, 16], [54.5, 13]].map((a, i) => T("vale", "bones", "bird" + i, a, { z: -36.6, size: [3.4, 1.2, 4.6], solid: true, colour: BONE })), ...TRUNKS.map((a, i) => T("vale", "cyl", "trunk" + i, a, { size: [.7, .7, 7], solid: true, colour: "#6b5237" })),
    T("vale", "plant", "nest", [26, 13], { size: [4, 4, .6], colour: "#a08a55" }), T("vale", "chest", "guardchest", [30, 35], { z: -30 }), T("vale", "body", "deadman", [31, 34], { z: -30 }), T("vale", "barrel", "goldsack", [31.6, 35], { z: -30, size: [.6, .6, .5], colour: RED }),
    T("vale", "gate", "lowdoor", [31, 57.6], { size: [1, .2, 1.9], solid: true, colour: WOOD }),
    T("vale", "altar", "shelf", [11, 14], { turn: 90, size: [3, .5, .9], solid: true, colour: ROCK }), T("vale", "box", "slabfloor", [13.5, 13.5], { size: [2, 6, .02], colour: "#d9d0b8" }),
    // the flooded tunnel
    T("drown", "chest", "smallchest", [41, 27], { size: [.8, .6, .4] }), T("drown", "body", "drowned", [42, 15]), T("drown", "box", "net", [40, 23.6], { size: [3, .15, 2], colour: "#b9a779" }), T("drown", "box", "net2", [44.4, 23.3], { size: [2.4, .15, 2], colour: "#b9a779" })
  ],
  foes: [
    F("shaft", "spearman", [38, 24], "W", "The smuggler with the long spear"),
    F("mine", "awake", [42, 49], "S", "The smuggler who's awake"), F("mine", "sleeper1", [43, 44], "S", "A sleeping smuggler", { state: "asleep" }), F("mine", "sleeper2", [46, 49], "N", "A sleeping smuggler", { state: "asleep" }),
    F("mine", "archer", [72, 48.4], "N", "The archer"), F("mine", "cartman", [100, 52], "W", "The man at the brake"), F("mine", "picker", [83.4, 52.7], "N", "The woman with the pickaxe"),
    F("mine", "alit1", [48, 54], "E", "An alit", { state: "asleep", size: [1.2, 2.1, 1.6] }), F("mine", "alit2", [36, 54], "E", "A second alit", { state: "asleep", size: [1.2, 2.1, 1.6] }),
    F("mine", "safiya", [47, 30], "E", "Safiya, the smugglers' leader", { life: 8 }), F("mine", "hammer", [58, 31], "E", "The big Argonian with the hammer", { life: 4 }), F("mine", "pole", [63, 31], "N", "The Khajiit with the torch", { state: "patrol", pace: 1.14, patrol: [[63, 31, 4], [64, 30, 0], [64, 24, 0], [62.7, 22, 5], [64, 24, 0], [64, 30, 0]].map(([x, y, wait]) => ({ at: [x, y], wait })) }),
    F("mine", "teeba", [62, 24], "W", "Teeba-Lan, the diver", { friend: true }),
    F("vale", "alit3", [30, 29], "S", "An alit", { state: "patrol", pace: 1.6, speed: 6.2, patrol: walk([[30, 29], [44, 34], [47, 40], [38, 48], [24, 50], [21, 40], [24, 30]]) }),
    F("vale", "alit4", [48, 27], "S", "An alit", { state: "patrol", pace: 1.6, speed: 6.2, patrol: walk([[48, 27], [38, 28], [27, 28], [27, 38], [36, 40], [47, 36]]) }),
    F("vale", "mother", [26, 13], "E", "The old mother alit", { state: "asleep", life: 4, size: [2.4, 4.2, 3.2] }),
    ...[[41, 21], [42, 27], [45, 22], [43, 24]].map((a, i) => F("drown", "fish" + i, a, "W", "A slaughterfish", { life: 1, water: true, swims: true, size: [.3, 1.1, .4] }))
  ]
});
})();
