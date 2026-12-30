"""Every height in Bled Root, in metres above the red floor of the knot. The plan, the model and the tables in design.md all read them from here."""
GROUND, RIVER, ROOF = 29, 28, 31
SPRING = 0            # the brim of the spring's basin: the only height it ever stands at
LOWER, LOWER_BED = -9, -13
SHEET = [.5, 6, 12, 17.95]      # its top, at each step
UNDER = [0, 5, 11, 16.95]       # its underside
WATER = [None, 4.9, 10.9, 16.85]
RAFT = [None, 5.8, 11.8, 17.75, 9.5]     # its deck: in the sheet, or stuck, at each step, and on its line
RINGS = [None, None, 13, 19]    # one above the sheet at 12, one above the sheet at 18, none lower
STEP, RAMP_FOOT = 11.6, 10      # the step outside the raft shed, and the bottom of the ramp
EYE, REACH, JUMP, LEAP = 1.7, 2.6, 1.1, 6.7      # a player: eye, arm from the eye, a jump up, a sprinting jump along
SILL = dict(bottom=.6, low_door=6, lobby=8, cup=9.5, ramp=12, hall=12, landing=18, loft=18)
TROUGH, PIPE = 11.8, 10.5
NARROW, WIDE = 5, 11

rise = lambda x: 0 if x < 26 else min(18, (x + .5 - 26) * 18 / 34)      # the slope
shore = lambda h: 26 + h * 34 / 18                                      # how far along a height meets it


def table():
    s = ["| Step | Water stands at | The sheet's underside, and its top | Its shore, metres along | The raft's deck, in it | What the water shuts |", "|---|---|---|---|---|---|"]
    shut = ["Nothing", "The round door, the bronze door, the den's inner door", "Those, the low door, the lobby's door, the ninth cup's panel. If the sheet's on it, the raft shed's wide gate as well", "Those, the hall's door and the wide gate"]
    for i in range(4):
        s.append(f"| {i} | {WATER[i] or 'none'} | {UNDER[i]} and {SHEET[i]} | {'the knot' if i == 0 else round(shore(SHEET[i]))} | {RAFT[i] or 'aground on the slope, at ' + str(round(rise(32.5), 1))} | {shut[i]} |")
    s += ["", "| What | Height |", "|---|---|",
          f"| The roof of the Split, the ground, the river outside | {ROOF}, {GROUND}, {RIVER} |",
          f"| Landing and loft | {SILL['landing']} |", f"| Hall, pier, raft shed, book room | {SILL['hall']} |",
          f"| The trough's top, and the closed pipe under it | {TROUGH} and {PIPE} |", f"| The raft on its line, and the ninth cup | {RAFT[4]} |",
          f"| The two rings | {RINGS[3]} and {RINGS[2]} |",
          f"| The highest that somebody can reach from the sheet at 6, standing and jumping | {SHEET[1] + EYE + REACH:.1f} and {SHEET[1] + EYE + REACH + JUMP:.1f} |",
          f"| The highest that they can reach from the raft on its line, standing | {RAFT[4] + EYE + REACH:.1f} |",
          f"| The step outside the raft shed, and the foot of its ramp | {STEP} and {RAMP_FOOT} |",
          f"| Lobby, low door | {SILL['lobby']} and {SILL['low_door']} |", f"| Sills of every door at the bottom, above the sheet at its lowest | {SILL['bottom']} |",
          f"| The spring's brim, the lower river, its bed | {SPRING}, {LOWER} and {LOWER_BED} |"]
    return "\n".join(s)
