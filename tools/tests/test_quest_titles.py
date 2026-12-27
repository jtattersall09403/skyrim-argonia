"""A line of quests whose titles share one shape fails; Skyrim's own main quest passes."""
from tools.questform import titles as T

SKYRIM = ["Unbound", "Before the Storm", "Bleak Falls Barrow", "Dragon Rising", "The Way of the Voice",
          "The Horn of Jurgen Windcaller", "A Blade in the Dark", "Diplomatic Immunity", "A Cornered Rat", "Alduin's Wall",
          "The Throat of the World", "Elder Knowledge", "Alduin's Bane", "Paarthurnax", "The Fallen", "Season Unending",
          "The World-Eater's Eyrie", "Sovngarde", "Dragonslayer"]


def test_skyrims_main_quest_passes():
    assert T.faults("skyrim", SKYRIM) == []


def test_a_line_of_the_something_fails():
    habit = ["The Dry Tree", "The First Dream", "The Sap Camp", "The Handler", "Down into Vicrium", "Grave-Iron"]
    got = T.faults("main", habit)
    assert len(got) == 1 and '4 of 6 titles have the shape "The ..."' in got[0]


def test_another_single_habit_fails_too():
    assert T.faults("x", ["Taking One", "Buying Two", "Freeing Three", "Grave-Iron", "A Fall", "Down Below"])


def test_a_title_used_twice_fails():
    assert "used 2 times" in " ".join(T.faults("x", ["Eel-Slime", "Eel-Slime", "A Fall", "Down Below", "The Hut"]))


def test_our_lines_pass():
    assert T.main([]) == 0
