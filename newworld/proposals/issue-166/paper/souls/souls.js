var Paper = (typeof globalThis !== "undefined" ? globalThis : window).Paper;
(function () {
// The squares, things and creatures of the Vaults of Gemin, for the map on the page. The squares are written by tiles.py from grid.json;
// everything below them is written by hand.
/* tiles:start, written by tiles.py */
const OFF = {"one": [64, 19], "two": [40, 22], "three": [27, 9], "four": [39, 1], "five": [3, 48], "vault": [28, 79], "six": [63, 79]};
const GRID = {one: { legend: {".": {"h": -5.994}, "a": {"h": -6.993}, "b": {"h": -17.7822, "say": "steps"}, "c": {"h": -17.1828, "say": "steps"}, "d": {"h": -16.5834, "say": "steps"}, "e": {"h": -15.984, "say": "steps"}, "f": {"h": -15.3846, "say": "steps"}, "g": {"h": -14.7852, "say": "steps"}, "h": {"h": -14.1858, "say": "steps"}, "i": {"h": -13.5864, "say": "steps"}, "j": {"h": -12.987, "say": "steps"}, "k": {"h": -12.3876, "say": "steps"}, "l": {"h": -11.7882, "say": "steps"}, "m": {"h": -11.1888, "say": "steps"}, "n": {"h": -10.5894, "say": "steps"}, "o": {"h": -9.99, "say": "steps"}, "p": {"h": -9.3906, "say": "steps"}, "q": {"h": -8.7912, "say": "steps"}, "r": {"h": -8.1918, "say": "steps"}, "s": {"h": -7.5924, "say": "steps"}, "t": {"h": -7.1928}, "u": {"h": -6.4935}, "v": {"h": -5.994, "say": "a floor stone from wall to wall"}, "~": {"h": -25.974, "pool": "sump", "ceil": 25, "noclimb": 1, "say": "an open hole: 15 metres down to water"}, "w": {"h": -5.994, "say": "the hoist's cage"}, "x": {"h": -5.994, "say": "steps"}, "y": {"h": -5.4945, "say": "steps"}, "z": {"h": -4.995, "say": "steps"}, "A": {"h": -4.4955, "say": "steps"}, "B": {"h": -3.996, "say": "steps"}, "C": {"h": -3.4965, "say": "steps"}, "D": {"h": -2.997, "say": "steps"}, "E": {"h": -2.4975, "say": "steps"}, "F": {"h": -1.998, "say": "steps"}, "G": {"h": -1.4985, "say": "steps"}, "H": {"h": -0.999, "say": "steps"}, "I": {"h": -0.4995, "say": "steps"}, "J": {"h": -3.4965, "pool": "pond", "say": "black water"}, "K": {"h": 0.0, "say": "grass and stones"}, "M": {"h": -2.997, "say": "steps", "pool": "pond"}, "N": {"h": -2.3976, "say": "steps", "pool": "pond"}, "O": {"h": -1.7982, "say": "steps", "pool": "pond"}, "P": {"h": -1.1988, "say": "steps", "pool": "pond"}, "Q": {"h": -0.5994, "say": "steps", "pool": "pond"}, "R": {"h": -0.5994, "say": "a dry stream bed"}, "S": {"h": -2.4975, "pool": "pond", "say": "the river, coming in"}},
  tiles: `
                                ############
                                #aaaaaaaaaa#
                                #aaaaaaaaaa#
              ###################aaaaaaaaaa#
              #bcdefghijklmnopqrstaaaaaaaaa#
              #bcdefghijklmnopqrstaaaaaaaaa#
              #bcdefghijklmnopqrstaaaaaaaaa#
              ###################aaaaaaaaaa#
                                #aaaaaaaaaa#
                                #aaaaaaaaaa#
                                #aaaaaaaaaa#
                                ######uu####
                                     #..#
                                     #..#
                                     #..#
                                     #..#
                                     #..#
                                     #..#
                                     #..#
                       ######        #..#
                      ##....##       #vv#
                     ##......##      #..#
            ##########..~~~~..#      #..#
            #........#..~~~~..#      #..#
            #........#..~~~~..#      #..#
            #........#..~~~~..#      #..#
            #........##......##      #..#
            #........###....##       #..#
            #........###..###        #..#
            #........#......##########..#
            #...........................#
            #...........................#
            #........#......#############
            #........###..###
            #........# #..#
            #........# #..#
            ############..###
                  ####......####
                 ##............##
                ##..............##
               ##................##
############   #..................#
#..........#  ##..................##
#..........####....................#
#..................................#
#..................................#
#..........####....................#
#..........#  ##..................##
#..........#   #..................#
#......www.#   ##................##
#......www.#    ##..............##
#......www.#     ##............##
#..........#      ####......####
#..........#         ###xxx##
############           #yyy#
                       #zzz#
                       #AAA#
                       #BBB#
                       #CCC#
                       #DDD#
                       #EEE#
                       #FFF#
                       #GGG#
                       #HHH#
           #############III########
           #JJJJJJKKKKKKKKKKKKKKKK#
           #JJJJJJKKKKKKKKKKKKKKKK#
           #JJJJJJKKKKKKKKKKKKKKKK#
           #JJJJJJKKKKKKKKKKKKKKKK#
           #JJJJJJKKKKKKKKKKKKKKKK#
           #JJJJJJKKKKKKKKKKKKKKKK#
           #JJJJJJKKKKKKKKKKKKKKKK#
           #JJJJJJKKKKKKKKKKKKKKKK#
           #JJJJJJKKKKKKKKKKKKKKKK#
           #JJJJJJKKKKKKKKKKKKKKKK#
           #JMNOPQRRRRRRRRRRRRRRRR#
           #JMNOPQRRRRRRRRRRRRRRRR#
           #JMNOPQRRRRRRRRRRRRRRRR#
           #JMNOPQRRRRRRRRRRRRRRRR#
           #JMNOPQRRRRRRRRRRRRRRRR#
           #JMNOPQRRRRRRRRRRRRRRRR#
           #JJJJJJKKKKKKKKKKKKKKKK#
           #JJJJJJKKKKKKKKKKKKKKKK#
           #KKSSSKKKKKKKKKKKKKKKKK#
           #KKSSSKKKKKKKKKKKKKKKKK#
           #KKSSSKKKKKKKKKKKKKKKKK#
           #KKSSSKKKKKKKKKKKKKKKKK#
           #KKSSSKKKKKKKKKKKKKKKKK#
           #KKSSSKKKKKKKKKKKKKKKKK#
           #KKSSSKKKKKKKKKKKKKKKKK#
           #KKSSSKKKKKKKKKKKKKKKKK#
           #KKSSSKKKKKKKKKKKKKKKKK#
           #KKSSSKKKKKKKKKKKKKKKKK#
           ########################` },
two: { legend: {".": {"h": -17.982}, "a": {"h": -29.97, "say": "steps"}, "b": {"h": -29.3706, "say": "steps"}, "c": {"h": -28.7712, "say": "steps"}, "d": {"h": -28.1718, "say": "steps"}, "e": {"h": -27.5724, "say": "steps"}, "f": {"h": -26.973, "say": "steps"}, "g": {"h": -26.3736, "say": "steps"}, "h": {"h": -25.7742, "say": "steps"}, "i": {"h": -25.1748, "say": "steps"}, "j": {"h": -24.5754, "say": "steps"}, "k": {"h": -23.976, "say": "steps"}, "l": {"h": -17.982, "say": "a patch of pale clay in the wall"}, "m": {"h": -23.3766, "say": "steps"}, "n": {"h": -22.7772, "say": "steps"}, "~": {"h": -21.978, "pool": "sump", "say": "ankle-deep water"}, "o": {"h": -22.1778, "say": "steps"}, "p": {"h": -21.5784, "say": "steps"}, "q": {"h": -20.979, "say": "steps"}, "r": {"h": -22.4775, "say": "steps", "pool": "sump"}, "s": {"h": -25.974, "pool": "sump", "say": "deep water, under the boards"}, "t": {"h": -20.3796, "say": "steps"}, "u": {"h": -23.0269, "say": "steps", "pool": "sump"}, "v": {"h": -19.7802, "say": "steps"}, "w": {"h": -23.5764, "say": "steps", "pool": "sump"}, "x": {"h": -19.1808, "say": "steps"}, "y": {"h": -51.948, "pool": "deep", "ceil": 48, "noclimb": 1, "say": "the open shaft: 27 metres down to water"}, "z": {"h": -24.1258, "say": "steps", "pool": "sump"}, "A": {"h": -18.5814, "say": "steps"}, "B": {"h": -24.6753, "say": "steps", "pool": "sump"}, "C": {"h": -25.2248, "say": "steps", "pool": "sump"}, "D": {"h": -25.7742, "say": "steps", "pool": "sump"}, "E": {"h": -17.3826, "say": "steps"}, "F": {"h": -17.982, "wall": 1, "say": "stone bars, a hand apart, from the rock to the roof"}, "G": {"h": -16.7832, "say": "steps"}, "H": {"h": -51.948, "pool": "deep", "ceil": 48, "noclimb": 1, "say": "the shaft of the climb"}, "I": {"h": -16.1838, "say": "steps"}, "J": {"h": -15.5844, "say": "steps"}, "K": {"h": -13.986}, "M": {"h": -14.985, "say": "steps"}, "N": {"h": -14.3856, "say": "steps"}},
  tiles: `
                                   #####
#####                              #...#
#aaa#                              #...#
#bbb#                              #...#
#ccc#                              #...#
#ddd#                              #...#
#eee#                             ##...#
#fff#                             #....#
#ggg#                             #....#
#hhh#                             ##...#
#iii#                              #...#
#jjj#              ########        #...#
#kkk#          #####llllll##########...#
#mmm#          #.......................#  ##############
#nnn#          #.......................#  #~~~~~~~~~~~~#
#ooo#          #.......................####~~~~~~~~~~~~#
#ppp############...........................~~~~~~~~~~~~#
#qqq#....#....##...........................~~~rrsssss~~#
#ttt#....#....##....................#######~~~uusssss~~#
#vvv#....#....##....................#     #~~~wwsssss~~#
#xxx#....#....##......yyyyyyyy......#     #~~~zzsssss~~#
#AAA###.####.###......yyyyyyyy......#     #~~~BBsssss~~#
#.....................yyyyyyyy......#     #~~~CCsssss~~#
#.....................yyyyyyyy......#     #~~~DDsssss~~#
#.....................yyyyyyyy......#     #~~~~~~~~~~~~#
#######.####.###......yyyyyyyy......#     #~~~~~~~~~~~~#
    #....#....##......yyyyyyyy......#     ##############
    #....#....##......yyyyyyyy......#
    #....#....##......yyyyyyyy......#
    #....#....##......yyyyyyyy......#
    ############......yyyyyyyy......#
               #......yyyyyyyy......#
               #..EEE.FFFFFFFF......#
               ###GGG#HHHHHHHH#######
                 #III#HHHHHHHH#
                 #JJJKKKKKKKKK#
                 #MMMKKKKKKKKK#
                 #NNNKKKKKKKKK#
                 ####KKKKKKKKK#
                    #KKKKKKKKK#
                    #KKKKKKKKK#
                    #KKKKKKKKK#
                    ###########` },
three: { legend: {".": {"h": -31.968}, "a": {"h": -41.5584, "say": "steps"}, "b": {"h": -40.959, "say": "steps"}, "c": {"h": -40.3596, "say": "steps"}, "d": {"h": -39.7602, "say": "steps"}, "e": {"h": -39.1608, "say": "steps"}, "f": {"h": -38.5614, "say": "steps"}, "g": {"h": -37.962, "say": "steps"}, "h": {"h": -37.3626, "say": "steps"}, "i": {"h": -36.7632, "say": "steps"}, "j": {"h": -36.1638, "say": "steps"}, "k": {"h": -35.5644, "say": "steps"}, "l": {"h": -34.965, "say": "steps"}, "m": {"h": -34.3656, "say": "steps"}, "n": {"h": -33.7662, "say": "steps"}, "o": {"h": -33.1668, "say": "steps"}, "p": {"h": -32.5674, "say": "steps"}, "q": {"h": -24.975, "say": "a ledge"}, "r": {"h": -31.968, "say": "where the dust lies still"}, "s": {"h": -31.968, "loud": 1, "say": "shed skins"}, "t": {"h": -31.968, "say": "swept floor before the niche"}, "u": {"h": -31.968, "loud": 1, "say": "knee-deep shed skins"}, "~": {"h": -51.948, "pool": "deep", "ceil": 60, "noclimb": 1, "say": "the open shaft: 13 metres down to water"}, "v": {"h": -31.968, "say": "the hoist's cage"}},
  tiles: `
                                             #####
                                             #aaa#
                                             #bbb#
                                             #ccc#
                                             #ddd#
                                             #eee#
                                             #fff#
                           #########         #ggg#
                           #.......#         #hhh#
                           #.......#         #iii#
                           #...#####         #jjj#
             ###############...#             #kkk#
             #.................#             #lll#
             #.................#             #mmm#
             #.................#             #nnn#
             ###############...#             #ooo#
                      ######...###############ppp#####
                      #..............................#######
                      #..............................qqqqqq#
                      #..rrrr........................qqqqqq#
                      #..rrrr...............rrrr.....qqqqqq#
                      #..rrrr...............rrrr.....qqqqqq#
                      #..rrrr...............rrrr.....qqqqqq#
########              #.....................rrrr.....#######
#ssssss#              #..............................#
#ssssss#              #........rrrr..................#
#stttss################........rrrr..................#
#stttssuuuuuuuuuuuuuuuu........rrrr..................####
#stttssuuuuuuuuuuuuuuuu........rrrr.....................#
#ssssssuuuuuuuuuuuuuuuu.................................#
#ssssss################.................................#
########              #.................................#
                      #.................................#
                      #############~~~~~~~~##########...#
                                  #~~~~~~~~#        #...#
                                  #~~~~~~~~#        #...#
                                  #~~~~~~~~#        #...#
                                  #~~~~~~~~#        #...#
                                  #~~~~~~~~#        #...#
                                  #~~~~~~~~#        #...#
                                  #~~~~~~~~#        #...#
                                  #~~~~~~~~#        #...#
                                  #~~~~~~~~#        #...#
                                  #~~~~~~~~#        #...#
                                  #~~~~~~~~#        #...#
                                  ##########        #...#
                                                    #...#
                                                    #...#
                                                    #...#
                                                    #...#
                                                    #...#
                                                    #...#
                                                    #...#
                                                    #...#
                                         ############...#
                                         #..........#...#
                                         #..........#...#
                                         #..............#
                                         #..............#
                                         #...v..........#
                                         #..........#####
                                         #..........#
                                         #..........#
                                         #..........#
                                         #..........#
                                         ############` },
four: { legend: {".": {"h": -43.956, "noclimb": 1}, "~": {"h": -44.5554, "say": "steps", "ceil": 7, "noclimb": 1, "pool": "deep"}, "a": {"h": -45.1548, "say": "steps", "ceil": 7, "noclimb": 1, "pool": "deep"}, "b": {"h": -45.7542, "say": "steps", "ceil": 7, "noclimb": 1, "pool": "deep"}, "c": {"h": -46.3536, "say": "steps", "ceil": 7, "noclimb": 1, "pool": "deep"}, "d": {"h": -46.953, "say": "steps", "ceil": 7, "noclimb": 1, "pool": "deep"}, "e": {"h": -47.5524, "pool": "deep", "ceil": 4.5, "say": "the lowest step"}, "f": {"h": -47.952, "pool": "deep", "ceil": 8, "say": "deep water"}, "g": {"h": -47.952, "pool": "deep", "ceil": 4.5, "say": "a flooded tunnel, its roof a metre and a half above the water"}, "h": {"h": -46.1538, "pool": "deep", "ceil": 2.7, "say": "a ledge under the water, below the weed"}, "i": {"h": -46.1538, "say": "steps", "ceil": 7, "noclimb": 1, "pool": "deep"}, "j": {"h": -47.952, "pool": "deep", "ceil": 8, "say": "a channel, from the pool to the tunnel"}, "k": {"h": -34.3656, "say": "steps"}, "l": {"h": -34.965, "say": "steps"}, "m": {"h": -35.5644, "say": "steps"}, "n": {"h": -36.1638, "say": "steps"}, "o": {"h": -36.7632, "say": "steps"}, "p": {"h": -37.3626, "say": "steps"}, "q": {"h": -37.962, "say": "steps"}, "r": {"h": -38.5614, "say": "steps"}, "s": {"h": -39.1608, "say": "steps"}, "t": {"h": -39.7602, "say": "steps"}, "u": {"h": -40.3596, "say": "steps"}, "v": {"h": -40.959, "say": "steps"}, "w": {"h": -45.4545, "pool": "deep", "ceil": 2.5, "say": "steps"}, "x": {"h": -44.5554, "ceil": 2.1, "say": "a dry shelf of rock"}, "y": {"h": -41.5584, "say": "steps"}, "z": {"h": -42.1578, "say": "steps"}, "A": {"h": -42.7572, "say": "steps"}, "B": {"h": -43.3566, "say": "steps"}, "C": {"h": -43.956, "say": "steps"}, "D": {"h": -51.948, "pool": "deep", "ceil": 48, "say": "the pool"}, "E": {"h": -44.5554, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "F": {"h": -45.1548, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "G": {"h": -45.7542, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "H": {"h": -46.3536, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "I": {"h": -46.953, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "J": {"h": -47.5524, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "K": {"h": -47.952, "pool": "deep", "ceil": 9, "say": "deep water, beside the quay"}, "M": {"h": -46.1538, "pool": "deep", "ceil": 7, "say": "a ledge under the water, below the weed"}, "N": {"h": -48.1518, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "O": {"h": -48.5514, "pool": "deep", "ceil": 9, "say": "a hole in the bed, at the foot of the steps"}, "P": {"h": -48.7512, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "Q": {"h": -49.1508, "pool": "deep", "ceil": 9, "say": "a hole in the bed, at the foot of the steps"}, "R": {"h": -49.3506, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "S": {"h": -49.7502, "pool": "deep", "ceil": 9, "say": "a hole in the bed, at the foot of the steps"}, "T": {"h": -49.95, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "U": {"h": -49.95, "pool": "deep", "noclimb": 1, "say": "the ball's well"}, "V": {"h": -49.95, "pool": "deep", "ceil": 9, "say": "a hole in the bed, at the foot of the steps"}, "W": {"h": -50.5494, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "X": {"h": -51.1488, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "Y": {"h": -47.5524, "say": "steps", "ceil": 7, "noclimb": 1, "pool": "deep"}, "Z": {"h": -49.3506, "say": "steps", "ceil": 9, "pool": "deep"}, "0": {"h": -51.7482, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "1": {"h": -44.2557, "say": "under the gate"}, "2": {"h": -48.7512, "say": "steps", "ceil": 9, "pool": "deep"}, "3": {"h": -48.1518, "say": "steps", "ceil": 9, "pool": "deep"}, "4": {"h": -47.952, "pool": "deep", "ceil": 9, "say": "deep moving water"}, "5": {"h": -46.1538, "say": "steps", "ceil": 40, "noclimb": 1, "pool": "deep"}, "6": {"h": -44.1558, "ceil": 40, "say": "a wet ledge at the foot of the wall"}},
  tiles: `
                           ############
                           #..........#
 ##################        #..........#
 #................##########..........#
 #.~abcdefffffffffgggggggggedcba~.....#
 #.~abcdefffffffffgggggggggedcba~.....#
 #.~abcdeffffffffhhhhhhhhhhhicba~.....#
 #.~abcdeffffffffh##########..........#
 #......jj~~.....i#        #..........#
 #......jjaa.....i#        ############
 #......jjbb.....b#
 #......jjci.....a#
 #......jjdi.....~#
 #######ggeh#######
       #gggh#
       #gggh#
  ######gggh#
  #ggggggggh#      #####
  #ggggggggh#      #kkk#
  ######gggh#      #lll#
       #gggh#      #mmm#
       #gggh#      #nnn#
       #gggh#      #ooo#
       #gggh#      #ppp#
       #gggh#      #qqq#
       #gggh#      #rrr#
       #gggh#      #sss#
       #gggh#      #ttt#
       #gggh#      #uuu#
       #gggh####   #vvv#
       #ggghwxx#   #yyy#
       #ggghwxx#   #zzz#
       #ggghwxx#   #AAA#
       #ggghwxx#   #BBB#
       #ggghwxx# ###CCC###########
       #gggh#### #DDEEEDDDDDDDDDD#
       #gggh#    #DDFFFDDDDDDDDDD#
       #gggh#    #DDGGGDDDDDDDDDD#
       #gggh#    #DDHHHDDDDDDDDDD#
       #gggh#    #DDIIIDDDDDDDDDD#
  ######gggh######DDJJJDDDDDDDDDD#
  #......KKMKKKKK#DDNNNDDDDDDDDDD#
  #......OOMOOOOO#DDPPPDDDDDDDDDD#
  #......QQMQQQQQ#DDRRRDDDDDDDDDD#
  #......SSMSSSSS#DDTTTDDDDDDDDDD#
  #..UU..VVMVVVVV#DDWWWDDDDDDDDDD#
  #..UU..VVMVVVVV#DDXXXDDDDDDDDDD#
###......~abcdYZK#DD000DDDDDDDDDD#
#11......~abcdY2K#DDDDDDDDDDDDDDD#
#11......~abcdY3K#DDDDDDDDDDDDDDD#
#11......KKMKKKKK#DDDDDDDDDDDDDDD#
###......KKMKKKKK#DDDDDDDDDDDDDDD#
  #......KKMKKKKK#DDDDDDDDDDDDDDD#
  #......44M4#####################
  #......44MMhhhhhhhhhh5HGFE666#
  #......4444ggggggggge66666666#
  #......4444gggggggggg#########
  ######################` },
five: { legend: {".": {"h": -49.95}, "a": {"h": -49.95, "loud": 1, "say": "snail shells"}, "b": {"h": -49.95, "say": "steps"}, "c": {"h": -49.6503, "say": "steps"}, "d": {"h": -49.3506, "say": "steps"}, "e": {"h": -49.0509, "say": "steps"}, "f": {"h": -48.7512, "say": "steps"}, "g": {"h": -48.4515, "say": "steps"}, "h": {"h": -48.1518, "say": "steps"}, "i": {"h": -47.8521, "say": "steps"}, "j": {"h": -47.5524, "say": "steps"}, "k": {"h": -47.2527, "say": "steps"}, "l": {"h": -46.953, "say": "steps"}, "m": {"h": -46.6533, "say": "steps"}, "n": {"h": -46.3536, "say": "steps"}, "o": {"h": -46.0539, "say": "steps"}, "p": {"h": -49.95, "say": "a stone kerb, a foot wide"}, "q": {"h": -49.95, "say": "the break in the kerb: flat stones over the shells"}, "r": {"h": -46.953, "say": "a hollow stone shelf, up to the roof"}, "s": {"h": -49.95, "loud": 1, "say": "broken tablets"}},
  tiles: `
                    ####################
                    #aaa.bcdefghijklmno#
                    #aaa.bcdefghijklmno#
                    #aaa.bcdefghijklmno#
                    #aaap###############
                    #aaap#
                    #aaap#
                    #aaap#
                    #aaap#
                    #aaap#
                    #aaap#
                    #aaaq#
                    #aaaq#
                    #aaaq#
                    #aaap#
                    #aaap#
                    #aaap#
                    #aaap#
                    #aaap#
                    #aaap#
                    #aaap#
                    #aaap#
                    #aaap#
#####################aaap#
#......................###
#......................#
#......................#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#
#....rrssssrrssssrr..rr#####
#....rrssssrrssssrr........#
#..........................#
#..........................#
#......................#####
########################` },
vault: { legend: {".": {"h": -61.938, "pool": "below"}, "~": {"h": -61.938, "pool": "below", "light": 0.3, "say": "pale glowing crust, under a rain-mouth"}, "a": {"h": -49.95}, "b": {"h": -49.95, "say": "the gallery"}, "c": {"h": -61.938, "wall": 1, "say": "a bank of pale clay"}, "d": {"h": -61.938}, "e": {"h": -50.5494, "say": "steps", "pool": "below"}, "f": {"h": -51.1488, "say": "steps", "pool": "below"}, "g": {"h": -51.7482, "say": "steps", "pool": "below"}, "h": {"h": -52.3476, "say": "steps", "pool": "below"}, "i": {"h": -52.947, "say": "steps", "pool": "below"}, "j": {"h": -53.5464, "say": "steps", "pool": "below"}, "k": {"h": -54.1458, "say": "steps", "pool": "below"}, "l": {"h": -54.7452, "say": "steps", "pool": "below"}, "m": {"h": -55.3446, "say": "steps", "pool": "below"}, "n": {"h": -55.944, "say": "steps", "pool": "below"}, "o": {"h": -56.5434, "say": "steps", "pool": "below"}, "p": {"h": -57.1428, "say": "steps", "pool": "below"}, "q": {"h": -57.7422, "say": "steps", "pool": "below"}, "r": {"h": -58.3416, "say": "steps", "pool": "below"}, "s": {"h": -58.941, "say": "steps", "pool": "below"}, "t": {"h": -59.5404, "say": "steps", "pool": "below"}, "u": {"h": -60.1398, "say": "steps", "pool": "below"}, "v": {"h": -60.7392, "say": "steps", "pool": "below"}, "w": {"h": -61.3386, "say": "steps", "pool": "below"}, "x": {"h": -61.938, "say": "steps", "pool": "below"}, "y": {"h": -49.95, "say": "the bench, behind a corner of rock"}},
  tiles: `
                 ##############
             #####............#####
           ###....................###
         ###........................###
       ###............................###
      ##................................##
     ##..................................##
    ##....................................##
   ##......................................##
  ##........................................##
 ##.............~~~................~~~.......##
##.............~~~~~..............~~~~~.......#
#abbbb........~~~~~~~............~~~~~~~......##
##bbbb........~~~~~~~............~~~~~~~.......#
 #bbbb........~~~~~~~............~~~~~~~.......##
 #bbbb.........~~~~~..............~~~~~.........#
 #bbbb..........~~~................~~~..........######
 #bbbb..........................................cdddd#
 #bbbb..........................................cdddd#
 #bbbb..........................................cdddd#
 #bbbb..........................................cdddd#
 #bbbb..........................................######
 #bbbb..........~~~................~~~..........#
 #bbbb.........~~~~~..............~~~~~........##
 #bbbbbbbb....~~~~~~~............~~~~~~~.......#
 #####bbbb....~~~~~~~............~~~~~~~......##
     #bbbb....~~~~~~~............~~~~~~~......#
     #bbbb.....~~~~~..............~~~~~......##
     #bbbb......~~~................~~~......##
     #bbbb.................................##
     #bbbbefghijklmnopqrstuvwx............##
     #yyy#efghijklmnopqrstuvwx...........##
     #yyy#efghijklmnopqrstuvwx..........##
     #yyy#####################........###
     #####                   #......###
                             #....###
                             ######` },
six: { legend: {".": {"h": -38.7512, "say": "shed skins"}, "a": {"h": -15.5544, "say": "shed skins"}, "b": {"h": -16.4835, "say": "shed skins"}, "c": {"h": -17.4126, "say": "shed skins"}, "d": {"h": -18.3416, "say": "shed skins"}, "e": {"h": -19.2707, "say": "shed skins"}, "f": {"h": -20.1898, "say": "shed skins"}, "g": {"h": -21.1189, "say": "shed skins"}, "h": {"h": -22.0479, "say": "shed skins"}, "i": {"h": -22.977, "say": "shed skins"}, "j": {"h": -23.9061, "say": "shed skins"}, "k": {"h": -24.8351, "say": "shed skins"}, "l": {"h": -25.7642, "say": "shed skins"}, "m": {"h": -26.6833, "say": "shed skins"}, "n": {"h": -27.6124, "say": "shed skins"}, "o": {"h": -28.5414, "say": "shed skins"}, "p": {"h": -29.4705, "say": "shed skins"}, "q": {"h": -30.3996, "say": "shed skins"}, "r": {"h": -31.3286, "say": "shed skins"}, "s": {"h": -32.2577, "say": "shed skins"}, "t": {"h": -33.1768, "say": "shed skins"}, "u": {"h": -34.1059, "say": "shed skins"}, "v": {"h": -35.0349, "say": "shed skins"}, "w": {"h": -35.964, "say": "shed skins"}, "x": {"h": -36.8931, "say": "shed skins"}, "y": {"h": -37.8221, "say": "shed skins"}, "z": {"h": -39.6703, "say": "shed skins"}, "A": {"h": -40.5994, "say": "shed skins"}, "B": {"h": -41.5284, "say": "shed skins"}, "C": {"h": 2.0679, "say": "shed skins"}, "D": {"h": 2.997, "say": "shed skins"}, "E": {"h": -42.4575, "say": "shed skins"}, "F": {"h": -14.6254, "say": "shed skins"}, "G": {"h": 1.1389, "say": "shed skins"}, "H": {"h": -13.6963, "say": "shed skins"}, "I": {"h": -43.3866, "say": "shed skins"}, "J": {"h": -12.7772, "say": "shed skins"}, "K": {"h": 0.2098, "say": "shed skins"}, "M": {"h": -44.3156, "say": "shed skins"}, "N": {"h": -0.7093, "say": "shed skins"}, "O": {"h": -45.2447, "say": "shed skins"}, "P": {"h": -11.8481, "say": "shed skins"}, "Q": {"h": -1.6384, "say": "shed skins"}, "R": {"h": -10.9191, "say": "shed skins"}, "S": {"h": -46.1638, "say": "shed skins"}, "T": {"h": -9.99, "say": "shed skins"}, "U": {"h": -2.5674, "say": "shed skins"}, "V": {"h": -47.0929, "say": "shed skins"}, "W": {"h": -3.4965, "say": "shed skins"}, "X": {"h": -9.0609, "say": "shed skins"}, "Y": {"h": -4.4256, "say": "shed skins"}, "Z": {"h": -48.0219, "say": "shed skins"}, "0": {"h": -8.1319, "say": "shed skins"}, "1": {"h": -7.2028, "say": "shed skins"}, "2": {"h": -6.2837, "say": "shed skins"}, "3": {"h": -5.3546, "say": "shed skins"}, "4": {"h": -48.951, "say": "shed skins"}, "5": {"h": -61.938, "say": "shed skins"}, "6": {"h": -61.0089, "say": "shed skins"}, "7": {"h": -60.0799, "say": "shed skins"}, "8": {"h": -59.1508, "say": "shed skins"}, "9": {"h": -58.2317, "say": "shed skins"}, "!": {"h": -57.3026, "say": "shed skins"}, "$": {"h": -56.3736, "say": "shed skins"}, "%": {"h": -55.4445, "say": "shed skins"}, "&": {"h": -54.5154, "say": "shed skins"}, "*": {"h": -53.5864, "say": "shed skins"}, "+": {"h": -52.6573, "say": "shed skins"}, ",": {"h": -51.7382, "say": "shed skins"}, "-": {"h": -50.8091, "say": "shed skins"}, "/": {"h": -49.8801, "say": "shed skins"}},
  tiles: `
#########################################
#abccdeffghiijkllmnoopqrrstuuvwwxyy...yy#
#bbcdeefgghijjklmmnoppqrsstuvvwxyy..z...#
#bccdeffghiijkklmnnopqqrsttuvwwxy..zzzz.#
#bbc##################rrstuuvwxxy.zzAAzz#
#abb#   ######       ###############BBAA#
#aaa#   #CCDD#                     #EBBB#
#FFF#   #GCCD#                     #EEEB#
#HHF#   #GGG##                     #IIEE#
#JHH#   #KKK#                      #MIII#
#JJJ#   #NNK#                      #OMMM#
#PPP#   #QNN#                      #OOOM#
#RRP#   #QQQ#                      #SSOO#
#TRR#   #UUQ#                      #VSSS#
#TTT#   #WWU#                      #VVVV#
#XXX#####YWW#                      #ZZZV#
#00X01123YYW#    ###################44ZV#
#10001233YWW#    #5667899!$%%&*++,-//4ZV#
#1111123YYWU#    #5667899!$%%&*++,-//4ZV#
#############    #5667899!$%%&*++,-//4ZV#
                 #5667899!$%%&*++,-//4ZV#
                 ########################` }};
/* tiles:end */

/* ---------- everything below is written by hand, in the design's own coordinates; P() turns them into the squares' ---------- */
const P = (m, x, y) => [+(x - OFF[m][0]).toFixed(2), +(y - OFF[m][1]).toFixed(2)];
const T = (map, kind, id, x, y, name, more) => ({ id, kind, map, at: P(map, x, y), name, ...more });
const F = (map, id, x, y, face, name, more) => ({ id, map, at: P(map, x, y), face, name, look: name, truth: name, blind: true, life: 2, ...more });
const many = (spots, make) => spots.map((s, i) => make(s, i));
const CLAY = "#e6d3ad", STONE = "#77736a", CRUST = "#f4f1e8", WET = "#39505a", BONE = "#d8d2bd", GLOW = "#b9d99a";

const THINGS = [
  // the river bank
  T("one", "block", "slab1", 87, 84, "A leaning slab, with a hand and an eyeless face carved on it", { size: [1, 1.6, 5], colour: STONE }), T("one", "block", "slab2", 91, 84, "A leaning slab", { size: [1, 1.6, 5], colour: STONE }),
  T("one", "item", "torches", 93, 86, "A bundle of torches", { size: [.9, .4, .3] }), T("one", "bed", "roll0", 94.5, 88, "A bedroll"),
  T("one", "gate", "grating", 75.6, 100, "The grating where the river goes in", { turn: 90, size: [4, .5, 2] }), T("one", "box", "patch", 76.1, 86.5, "A patch of pale, dry clay, high in the bank", { size: [1, 2.4, 1.6], up: 3, colour: CLAY }),
  // the dripping floor
  T("one", "door", "bronze", 75, 63.5, "The bronze door", { turn: 90, size: [2, .4, 2.4] }), T("one", "chest", "chest1", 77, 43, "A chest"),
  ...many([[87.6, 40.5], [88.7, 39.9], [89.7, 40.4], [90.8, 39.8], [91.7, 40.6], [89.2, 41.1], [91.1, 41.2]], ([x, y], i) => T("one", "box", "spike" + i, x, y, "A thin spike of stone, hanging from the roof", { size: [.22, .22, 1.9], up: 3.1, colour: "#cfc9b6" })), ...many([[87.3, 41.3], [88.4, 40.5], [91.3, 40.3], [92.4, 41]], ([x, y], i) => T("one", "box", "point" + i, x, y, "A broken point of stone", { size: [.6, .18, .15], colour: "#cfc9b6" })), ...many([[86.9, 41.5], [93.1, 41.5]], ([x, y], i) => T("one", "box", "weedone" + i, x, y, "Glowing weed", { size: [.5, 1.6, 1], colour: GLOW })), T("one", "crate", "bag", 90, 39, "A bag", { size: [.8, .6, .5] }),
  T("one", "box", "button", 102.5, 39, "The dull stone", { size: [2, 1, .06], colour: "#8f897c" }), ...many([38, 40], (y, i) => T("one", "box", "shiny" + i, 102.5, y, "A stone worn shiny", { size: [2, 1, .06], colour: "#e9e6dc" })), T("one", "block", "ram", 102.5, 31, "A block of stone, up in the roof", { size: [1.9, 1.4, 1.6], colour: STONE }), ...many([[102.1, 32.6], [102.9, 33.2], [102.4, 34]], ([x, y], i) => T("one", "box", "oil" + i, x, y, "A spot of fresh oil", { size: [.25, .25, .04], colour: "#4a3c1c" })),
  T("one", "bed", "bed1", 99, 22, "A bed"), T("one", "pot", "niche1", 105, 24, "Clay rattles"),
  ...many([85, 82], (x, i) => T("one", "box", "wire" + i, x, 24, "A cord across the stair, low down", { size: [.25, 3, .1], up: .25, colour: "#c0392b" })), ...many([86.2, 83.2], (x, i) => T("one", "ball", "stoneball" + i, x, 23.4, "A stone ball on a chain, up in the dark", { size: [.7, .7, .7], up: 2.2, colour: STONE })), T("one", "body", "wiredead", 83.5, 24, "A dead man"),
  T("one", "table", "table1", 69, 65, "A stone table", { size: [3, 1, .9], colour: STONE }), T("one", "table", "table2", 68, 70, "A stone table", { size: [3, 1, .9], colour: STONE }), T("one", "box", "cage1", 72, 69, "The lift", { size: [3, 3, .2], colour: "#8a7a5a" }),
  // the waterfall floor
  ...many([[92, 44], [85, 37], [90, 37.5]], ([x, y], i) => T("two", "body", "laid" + i, x, y, "A dead scholar in the water")), T("two", "box", "shelf9", 89.5, 42.5, "The sloping shelf under the hole", { size: [3, 3, .3], colour: "#9b9483" }), T("two", "door", "low", 82.6, 39, "A low door", { turn: 90, size: [2, .5, 1.6] }),
  T("two", "box", "weedeight", 78.7, 37, "Glowing weed", { size: [.5, 2, 1], colour: GLOW }), T("two", "body", "strip", 78, 39, "A dead scholar with a strip of lead"), T("two", "box", "fall", 65.5, 52.9, "The waterfall", { size: [8, 1, 6], colour: "#dff0f4" }), T("two", "box", "clay", 63, 34.5, "A patch of pale clay", { size: [6, 1, 4], colour: CLAY }),
  ...many([[56.3, 50], [56.3, 40], [67, 35.3]], ([x, y], i) => T("two", "box", "weedtwo" + i, x, y, "Glowing weed", { size: i < 2 ? [.5, 2.4, 1] : [2.4, .5, 1], colour: GLOW })), T("two", "door", "digdoor", 55.6, 45, "The diggers' doorway", { turn: 90, size: [2.4, .5, 2.4], open: 1 }), T("two", "lamp", "lamp1", 54, 46, "A lamp with a lid", { size: [.6, .6, .6] }), T("two", "lamp", "lamp2", 52, 42, "A lamp with a lid", { size: [.6, .6, .6] }), T("two", "gate", "bars2", 65.5, 54, "Stone bars behind the waterfall", { size: [8, .5, 3], colour: STONE }), T("two", "pot", "niche2", 45.5, 39.5, "Clay rattles"), T("two", "chest", "strong", 46, 50, "A strongbox"), T("two", "item", "coil", 45, 48.4, "A coil of black cord and a spare stone ball", { size: [.7, .7, .3], colour: "#2b211a" }), ...many([50.5, 52.5], (x, i) => T("two", "bed", "dig" + i, x, 50, "A bedroll")),
  T("two", "door", "barred", 60.6, 58.5, "The Keeper's door", { turn: 90, size: [2, .5, 2.4] }), T("two", "bed", "keepbed", 68.5, 61, "The Keeper's bed"), T("two", "cyl", "wheel", 65, 62.3, "The bronze wheel", { size: [1.5, 1.5, 1], colour: "#b08d45" }), T("two", "box", "drawing", 68, 63.7, "A drawing on the wall", { size: [2.5, .4, 2], colour: "#b4553a" }),
  // the humming floor
  ...many(Array.from({ length: 12 }, (_, i) => 52 + 2.3 * i), (x, i) => T("three", "pillar", "pipe" + i, x, 41.4, "A stone pipe", { size: [1, 1, 8] })), ...many([[58, 30.5], [64.5, 31], [69, 29], [75.6, 33.5]], ([x, y], i) => T("three", "pillar", "stem" + i, x, y, "A pillar", { size: [1.5, 1.5, 9] })),
  ...many([56, 61, 66, 71, 76], (x, i) => T("three", "box", "weed" + i, x, 26.3, "Glowing weed", { size: [2.4, .5, 1], colour: GLOW })), T("three", "box", "rope", 79.7, 30.5, "The scholar's rope", { size: [.4, .8, 5], colour: "#a58b5a" }),
  T("three", "body", "lit0", 57, 33, "A dead man with a lantern"), T("three", "body", "lit1", 66, 36, "A dead man with a lantern"), T("three", "bed", "bed3", 84, 28, "A bed"),
  T("three", "box", "crowd", 33.6, 34.3, "A carving of a crowd standing still, while one of them walks in the shoes with an empty basket", { size: [.4, 2, 1.8], colour: "#b4553a" }), T("three", "stone", "foot", 28, 36, "A stone shaped like a foot", { size: [1, .7, .4] }), T("three", "item", "shoes", 28, 36, "A pair of soft grey shoes", { size: [.5, .4, .3], up: .4, colour: "#b9b6c8" }), T("three", "item", "sandals", 29.5, 37.2, "Old sandals", { size: [.7, .4, .2], colour: "#80643e" }), T("three", "pillar", "pipe13", 28, 38, "A stone pipe", { size: [1, 1, 2.4] }), T("three", "box", "cage3", 72, 69, "The lift", { size: [3, 3, .2], colour: "#8a7a5a" }),
  // the flooded floor
  T("four", "gate", "bars", 42, 18.5, "Bars", { turn: 90, size: [2, .4, 3] }), T("four", "body", "drowned4", 43.3, 18.5, "A dead man"), ...many([...[65.5, 63.6, 61.7, 59.8, 57.9].map(x => [x, 7.75, 1]), [56.75, 9.6], ...[15.5, 17.6, 19.7, 21.8, 23.9, 26, 28.1, 30.2, 36.6, 38.7, 40.8].map(y => [50.75, y]), ...[43, 45.2, 47.2, 52, 54].map(y => [50.5, y]), ...[53, 55.5, 58, 60.5].map(x => [x, 55.25, 1])], ([x, y, w], i) => T("four", "box", "peg" + i, x, y, "Glowing weed", { size: w ? [1.3, .35, .6] : [.35, 1.3, .6], colour: GLOW })), T("four", "lamp", "candle", 53.4, 31.6, "A candle", { size: [.4, .4, .4] }),
  T("four", "pot", "niche4", 44.5, 55.5, "Clay rattles"), T("four", "gate", "gate", 41, 50, "The stone gate", { turn: 90, size: [3, .6, 3] }), T("four", "ball", "ball", 44.5, 46.5, "A hollow stone ball", { size: [1.8, 1.8, 1.8], colour: "#c9b98f" }), T("four", "box", "chain4", 42.8, 48.4, "The chain, over a wheel in the roof", { size: [.3, 3.2, .2], turn: -42, up: 4, colour: "#4a4d52" }), T("four", "cyl", "wheel4", 42.3, 49.2, "A wheel in the roof", { size: [.9, .9, .3], up: 4, colour: "#8a7a5a" }),
  ...many([63, 64.3, 65.6], (x, i) => T("four", "box", "black" + i, x, 57, "Wet black rock", { size: [1.3, .9, 14], colour: WET })), ...many([66.9, 68.2, 69.4], (x, i) => T("four", "box", "white" + i, x, 57, "White rock", { size: [1.3, .9, 14], colour: CRUST })), ...many([[66.8, 55.9], [68.3, 55.6]], ([x, y], i) => T("four", "box", "flake" + i, x, y, "A few white flakes", { size: [.35, .25, .05], colour: CRUST })),
  // the shell road and the hall of shelves
  ...many(Array.from({ length: 30 }, (_, i) => [24 + (i * 37 % 26) / 10, 51 + i * .7]), ([x, y], i) => T("five", "item", "shell" + i, x, y, "Shells", { size: [.45, .45, .15], colour: "#f0e3c8" })),
  T("five", "box", "kerb1", 27, 55, "A stone kerb", { size: [.7, 7, .3], colour: STONE }), T("five", "box", "kerb2", 27, 66.5, "A stone kerb", { size: [.7, 10, .3], colour: STONE }), T("five", "box", "kerbflat", 27, 60, "Fallen kerb stones, lying flat over the shells", { size: [.8, 2.8, .1], colour: "#8f897c" }), T("five", "cyl", "hole5", 23.7, 60, "A hole in the wall", { size: [1, 1, 1], colour: "#2b211a" }),
  ...many([...[77, 80, 83, 86].map(y => [23.6, y - 1.5]), ...[20.5, 14.5, 8.5].flatMap(x => [77, 80, 83, 86].flatMap(y => [[x - .9, y], [x + .9, y]]))], ([x, y], i) => T("five", "box", "gap" + i, x, y, "A hole in the shelf", { size: [.5, .8, .8], up: 1, colour: "#2b211a" })), T("five", "pot", "niche5", 5.5, 91.5, "Clay rattles"), T("five", "door", "out5", 29.6, 90, "The door to the ledge", { turn: 90, size: [2, .5, 2.4], open: 1 }),
  // the ledge and the vault
  T("vault", "table", "seat", 35, 111.6, "A stone seat", { size: [2.6, .8, .5], colour: STONE }),
  ...many([[63, 109, 1, 61.4, 109], [0, 0, 0, 42.3, 108.3], [44, 85, 1, 44, 86.4], [63, 85, 1, 63, 86.4]], ([x, y, p, a, b], i) => [...(p ? [T("vault", "pillar", "pillar" + i, x, y, "A stone pillar", { size: [2, 2, 12] })] : []), T("vault", "box", "chain" + i, a, b, "A pale chain", { size: [.5, .5, 4], colour: "#efe9d2" })]).flat(),
  T("vault", "box", "bank", 76, 97.5, "A bank of clay", { size: [1.2, 4, 3], colour: CLAY }), T("vault", "chest", "iron", 79, 99, "The Conclave's iron chest"), T("vault", "item", "tablets", 79.6, 97.2, "Old tablets", { size: [.9, .7, .2], colour: BONE }), T("vault", "stone", "spoil", 65.6, 84.4, "A heap of fallen stones", { size: [3.6, 2, 2] }), ...many([109.2, 111.8], (y, i) => T("vault", "block", "head" + i, 38.5, y, "A stone head without eyes", { size: [1, .7, 2.6], colour: STONE })),
  // the tunnel out
  ...many([[84, 98, 3], [93, 98, 2.7], [101, 92, 2.4], [101, 84, 2.1], [93, 82, 1.9], [83, 81.5, 1.6], [73, 81.5, 1.3], [65, 84, 1.1], [65, 92, .9], [70, 96, .7], [73, 90, .5]], ([x, y, n], i) => T("six", "box", "skin" + i, x, y, "A shed skin", { size: [n, n * .7, .3], colour: BONE })), T("six", "box", "crust", 75.6, 86, "The clay, from inside", { size: [.9, 2, 1.8], colour: CLAY })
];

const spider = (id, x, y, face, more) => F("one", id, x, y, face, "A blind spider", { size: [1.6, 1.6, 1.2], state: "still", ...more }), dead = (id, x, y, face, more) => F("two", id, x, y, face, "A drowned scholar", { size: [.5, .5, 1.8], pace: 1.14, ...more }), centipede = (id, map, x, y, face, more) => F(map, id, x, y, face, "A centipede", { size: [1.4, 2.8, 5.2], life: 4, pace: 1, ...more });
const walk = (map, pts, wait) => pts.map(([x, y, w]) => ({ at: P(map, x, y), wait: w === undefined ? wait : w }));
// out along the walls, and back on a second path two metres nearer the hole, so that nobody has to turn round in the line
const LINE = [[74, 36], [57, 36], [57, 53], [59, 53], [59, 38], [72, 38], [72, 53], [74, 53]];
// she steps into a side room with her lamp turned down while the six go by and come back
const WATCH = [[52, 44.5, 25], [51, 48.5, 26.5], [52, 44.5, 26.4]].map(([x, y, w]) => ({ at: P("two", x, y), wait: w, face: x === 52 ? "E" : "S" }));
const FOES = [
  spider("w0", 95, 60, "S"), spider("w1", 93, 69, "N"), spider("w2", 81, 65, "E"), spider("k0", 79, 45, "E"), spider("s1", 69, 62.5, "E"), spider("s2", 66, 68, "N"),
  dead("walker", 78, 25, "S", { patrol: walk("two", [[78, 24], [78, 37]], 1.5) }), dead("niche", 75, 29.5, "E", { name: "The one in the niche" }), ...many([0, 1, 2, 3, 4, 5], i => dead("rope" + i, 74, 44 + 1.4 * i, "N", { name: "One of the six", patrol: walk("two", LINE, 0) })), dead("loose", 70, 53, "N", { name: "The one who walks alone", patrol: walk("two", [[70, 53], [70, 41], [61, 41], [61, 53], [61, 41], [70, 41]], .5) }),
  F("two", "tem", 52, 44.5, "E", "The digger on watch", { blind: false, pace: 1.14, patrol: WATCH }), F("two", "dagh", 46, 48.5, "S", "A digger", { blind: false }), F("two", "orle", 51, 41, "S", "The diggers' leader", { blind: false, life: 4 }), F("two", "keeper", 64, 60, "N", "The Keeper", { blind: false, life: 6 }),
  centipede("run0", "three", 72, 30.5, "W"), centipede("run1", "three", 60, 36, "E"), centipede("run2", "three", 54, 30, "S"), centipede("run3", "three", 40, 37, "E", { name: "A centipede under the shed skins" }), F("three", "vant", 81, 29, "W", "The scholar", { blind: false, friend: true }),
  ...many([[61, 5.5], [47.8, 27], [47.8, 38], [54, 44.5]], ([x, y], i) => F("four", "fish" + i, x, y, "W", "A slaughterfish", { size: [.4, 1, .4], swims: true, water: true, life: 1 })), F("four", "croc", 49, 6, "E", "The crocodile", { size: [1, 4.7, .7], swims: true, water: true, life: 4 }), F("four", "ress", 53, 33.5, "W", "The fourth digger", { blind: false, friend: true }),
  F("five", "root5", 24, 60, "E", "A root in the wall", { size: [.5, 1.2, .5] }), F("five", "rack", 15.6, 80, "E", "A root in the shelves", { size: [.5, 1.2, .5] }), F("five", "rack2", 21.6, 83, "E", "A root in the shelves", { size: [.5, 1.2, .5] }), F("five", "rack3", 23.3, 78.5, "W", "A root in the shelves", { size: [.5, 1.2, .5] }),
  F("vault", "giant", 57, 90, "W", "The giant centipede", { size: [3.2, 6.3, 11.9], life: 12, pace: 1.6, speed: 6, patrol: walk("vault", [[62, 97], [57, 88], [45, 88], [36, 93], [36, 103], [46, 101], [57, 103]], 0) })
];

const names = { one: "The river bank and the dripping floor", two: "The waterfall floor", three: "The humming floor", four: "The flooded floor", five: "The shell road and the shelves", vault: "The ledge and the vault", six: "The tunnel out" };
const pools = [{ id: "deep", level: -45 }, { id: "pond", level: -1.5 }, { id: "sump", level: -21.7 }, { id: "below", level: -62 }], maps = {};
for (const m in names) maps[m] = { name: names[m], light: 0, ceil: 3, ...GRID[m], pools };
Paper.dungeon({ id: "souls", name: "The Vaults of Gemin", kind: "Dark Souls level", band: "D4", intro: "Two slabs lean together over a stair that goes down into a hill beside a river.", truth: "Each kind of creature finds you in its own way, and the waterfall hides your noise until you stop it.",
  start: { map: "one", at: P("one", 91, 97), face: "N" }, items: {}, vars: {}, maps, things: THINGS, foes: FOES });
})();
