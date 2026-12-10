"""A new quest person never takes its template's AI packages: a vanilla template's home packages carry it to the
template's home (the proving ground's keepers, templated on Neetrenaza, stood in Windhelm's Argonian Assemblage). It
keeps a sandbox at its editor location instead. Text checks of the generic builder; the build itself is pg-test's."""
import re
from pathlib import Path

CS = (Path(__file__).resolve().parents[1] / "ArgoniaPlugin/QuestForm.cs").read_text()


def _person() -> str:
    start = CS.index("static FormKey Person(Ctx c")
    return CS[start:CS.index("c.Mod.Npcs.Add(n);", start)]


def test_a_new_person_never_takes_the_template_s_packages():
    body = _person()
    flags = re.search(r"n\.Configuration\.TemplateFlags = \((.*?)\);", body, re.S).group(1)
    assert "~NpcConfiguration.TemplateFlag.AIPackages" in body and "~NpcConfiguration.TemplateFlag.DefPackList" in body
    assert "all" in flags


def test_a_new_person_sandboxes_where_it_is_placed():
    assert 'StayPackage = "DefaultSandboxEditorLocation512"' in CS
    # a new person sandboxes at its spot (a held one stands there on our Ignore Combat copy of the stay)
    body = _person()
    assert "var stayKey = held ? HeldStay(c, stay) : stay.FormKey;" in body
    assert "n.Packages.Add(new FormLink<IPackageGetter>(stayKey));" in body


def test_the_readback_refuses_a_person_that_would_leave():
    rd = (Path(__file__).resolve().parents[1] / "ArgoniaPlugin/QuestFormRead.cs").read_text()
    assert "takes its template's packages" in rd and "QuestForm.StayPackage" in rd


def test_a_copied_container_always_has_a_name():
    # read without strings files, a localized base's name is lost in the copy; a nameless container cannot be opened
    start = CS.index("static FormKey Contents(Ctx c")
    body = CS[start:CS.index("c.Mod.Containers.Add(cont);", start)]
    assert 'cont.Name = So(r.Json, "name") ?? ContainerWord(src.EditorID);' in body
    read = (Path(__file__).resolve().parents[1] / "ArgoniaPlugin/QuestFormRead.cs").read_text()
    assert "!DefaultContainerName(c, baseKey, shown)" in read
    assert 'return "Container";' in CS
