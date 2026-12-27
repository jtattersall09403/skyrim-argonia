"""tools/newart/menus.py: the fontconfig merge, the loading menu's recipe on the measured layout, the R's gap filled."""
from PIL import Image

from tools.newart import menus

VANILLA = ('fontlib "Interface\\fonts_console.swf"\r\nfontlib "Interface\\fonts_en.swf"\r\n'
           'map "$ConsoleFont" = "Consolas" Normal\r\nmap "$StartMenuFont" = "Futura Condensed" Normal\r\n'
           'map "$EverywhereFont" = "Futura CondensedLight" Normal\r\nvalidNameChars "abc"\r\n')

# the measured shape of SkyUI's loadingmenu.swf as JPEXS writes it (2026-12-15), cut to what the recipe reads
XML = ('<item type="DefineEditTextTag" align="1" autoSize="false" characterID="2" initialText="&lt;p align=&quot;right'
       '&quot;&gt;&lt;font face=&quot;$EverywhereMediumFont&quot; size=&quot;22&quot; color=&quot;#ffffff&quot;&gt;x'
       '&lt;/font&gt;&lt;/p&gt;"><bounds type="RECT" Xmax="9960" Xmin="-40" Ymax="3954" Ymin="-40" nbits="15"/></item>'
       '<item type="PlaceObject2Tag" characterId="3" depth="1" name="LoadingText" placeFlagHasMatrix="true">'
       '<matrix type="MATRIX" hasRotate="false" hasScale="false" nTranslateBits="15" translateX="-11000" '
       'translateY="-4706"/></item>'
       '<item type="PlaceObject2Tag" characterId="4" depth="2" name="LoadingTextFader" placeFlagHasMatrix="true">'
       '<matrix type="MATRIX" hasRotate="false" hasScale="false" nTranslateBits="16" translateX="26798" '
       'translateY="10034"/></item>')
LM = {"width": 860, "centre_x": 640, "top": 548, "size": 22, "colour": "#E9DFC6", "face": "$ArgoniaLoadingFont"}


def test_fontconfig_adds_our_library_and_maps_keeping_the_rest():
    out = menus.fontconfig(VANILLA, "fonts_argonia.swf", {"$StartMenuFont": "IM Fell Double Pica", "$ArgoniaLoadingFont": "A I"})
    lines = out.split("\r\n")
    assert lines[2] == 'fontlib "Interface\\fonts_argonia.swf"'
    assert 'map "$StartMenuFont" = "IM Fell Double Pica" Normal' in lines
    assert 'map "$ArgoniaLoadingFont" = "A I" Normal' in lines
    assert 'map "$EverywhereFont" = "Futura CondensedLight" Normal' in lines
    assert lines.index('map "$ArgoniaLoadingFont" = "A I" Normal') < lines.index('validNameChars "abc"')


def test_loading_recipe_centres_the_field_where_the_mockup_has_it():
    xml, missing = menus.loading_recipe(XML, LM)
    assert not missing
    assert 'align="2"' in xml and "align=&quot;center&quot;" in xml and "$ArgoniaLoadingFont" in xml
    assert 'Xmax="17160"' in xml                       # 860 px wide
    left = (640 - 430) * 20 - 26798 - 40               # the field's left edge at 210 px on the stage
    assert f'translateX="{left}"' in xml and f'translateY="{548 * 20 - 10034 - 40}"' in xml


def test_loading_recipe_refuses_a_changed_file():
    _, missing = menus.loading_recipe(XML.replace('characterID="2"', 'characterID="9"'), LM)
    assert missing


def test_r_gap_filled():
    im = Image.new("RGB", (10, 10), (0, 0, 0))
    for x in range(10):
        for y in (2, 3, 6, 7):
            im.putpixel((x, y), (230, 220, 200))
    assert menus.r_gaps(im, (0, 0, 10, 10)) == 20
    assert menus.fill_r_gap(im, (0, 0, 10, 10)) == 20
    assert menus.r_gaps(im, (0, 0, 10, 10)) == 0


# the measured shape of a placement in SkyUI's startmenu.swf as JPEXS writes it (walk 128), cut to what the recipe reads
def _place(name):
    return (f'<item type="PlaceObject2Tag" characterId="336" depth="1" name="{name}" placeFlagHasMatrix="true">\n'
            '          <matrix type="MATRIX" hasRotate="false" hasScale="true" nRotateBits="0" nScaleBits="21" '
            'nTranslateBits="16" rotateSkew0="0.0" rotateSkew1="0.0" scaleX="0.25" scaleY="0.25" '
            'translateX="-24400" translateY="-1800"/></item>')


def test_start_recipe_takes_bethesda_things_off_the_stage():
    panels = "".join(_place(f"p{c}").replace('characterId="336"', f'characterId="{c}"') for c in menus.PANELS)
    xml, missing = menus.start_recipe("".join(_place(n) for n in menus.START_HIDE) + _place("MainListHolder") + panels)
    assert not missing
    assert xml.count(f'scaleY="{menus.PANEL_TIMES}.0"') == len(menus.PANELS) == 3   # the saves' panels have no end on a tall screen
    for n in menus.START_HIDE:
        assert f'name="{n}"' not in xml and f'name="ArgHidden_{n}"' in xml
    assert xml.count(f'translateX="{menus.OFF_STAGE}"') == len(menus.START_HIDE)
    assert 'name="MainListHolder"' in xml and 'translateX="-24400"' in xml


def test_start_recipe_refuses_a_changed_file():
    _, missing = menus.start_recipe(_place("Logo_mc"))
    assert "MessageOfTheDay_mc" in missing


def test_plane_u_runs_from_minus_x_to_plus_x():
    """Both menu views show +X at screen right (walk 128, 17718 and 17817): u=0, the picture's left, sits at -X."""
    import numpy as np
    from tools.newworld.world import lodmodels
    seen = {}
    real = lodmodels.shapes_file
    lodmodels.shapes_file = lambda shapes: seen.setdefault("s", shapes) and b""
    try:
        menus.plane_shapes(10, 5, (0, 0, 0), "t.dds")
    finally:
        lodmodels.shapes_file = real
    s = seen["s"][0]
    left = s["UV"][:, 0] == 0
    assert np.all(s["P"][left, 0] < 0) and np.all(s["P"][~left, 0] > 0)


def test_selector_swap_keeps_id_and_bounds():
    import struct

    import numpy as np
    from PIL import Image

    from tools.newart import menus
    from tools.ui_theme import swf
    from tools.newart import menu_cover as mc
    # a movie holding a vector DefineShape 358 of SkyUI's bounds (0..580, 0..615 twips)
    vec = swf.Tag(2, struct.pack("<H", 358) + swf.rect(0, 580, 0, 615) + b"\x00\x00\x00", True)
    frame = swf.rect(0, 25600, 0, 14400) + struct.pack("<HH", 30 << 8, 1)
    blob = swf.Movie(b"FWS", 10, frame, [swf.Tag(69, b"\x10\0\0\0"), vec, swf.Tag(1, b""), swf.Tag(0, b"")]).to_bytes()
    assert not menus.selector_swapped(blob)
    im = Image.new("L", (200, 100), 0); im.paste(255, (40, 30, 160, 70))
    rgba = menus.selector_mark(im)
    assert rgba.shape == (123, 116, 4) and rgba[..., 3].max() == 255 and (rgba[..., :3] == 255).all()
    out = menus.swap_selector(blob, rgba)
    assert menus.selector_swapped(out)
    m = swf.read(out)
    shape = next(t for t in m.tags if t.code == 2)
    assert struct.unpack_from("<H", shape.data)[0] == 358
    assert swf.read_rect(swf.BitReader(shape.data, 2)) == (0, 580, 0, 615)
    assert [t.code for t in m.tags].index(36) < [t.code for t in m.tags].index(2)
    assert mc.free_ids(m, 1)[0] != 358 and np.asarray(rgba).dtype == "u1"


def test_recolour_list_replaces_only_the_white_pushes():
    from tools.ui_theme import swf
    white = menus.WHITE_PUSH
    bs = swf.Tag(59, b"\x01\x00BSScrollingList textColor" + white + b"x" + white)
    cs = swf.Tag(59, b"\x02\x00BSScrollingList CenteredScrollingList textColor" + white + b"\x07\x60\x60\x60\x00")
    m = swf.Movie(b"FWS", 8, b"\x00\x00\x18\x01\x00", [bs, cs, swf.Tag(0, b"")])
    out = menus.recolour_list(m.to_bytes(), (233, 227, 208))
    assert menus.list_pushes(out, (233, 227, 208)) == 3 and white not in out and b"\x07\x60\x60\x60\x00" in out


def test_rename_entries_rewrites_the_pool_only():
    import struct
    from tools.ui_theme import swf
    pool = [b"$NEW", b"x", b"$QUIT"]
    body = struct.pack("<H", len(pool)) + b"".join(p + b"\0" for p in pool)
    code = b"\x05\x00\x88" + struct.pack("<H", len(body)) + body + b"setupMainMenu\x00"
    m = swf.Movie(b"FWS", 8, b"\x00\x00\x18\x01\x00", [swf.Tag(59, code), swf.Tag(0, b"")])
    out = menus.rename_entries(m.to_bytes(), {"$NEW": "New", "$QUIT": "Quit"})
    assert menus.entry_names(out) == {"New", "x", "Quit"}


def _face_movie(names, height=480, box=2000):
    """A movie importing each name from gfxfontlib.swf, a one-line field in each."""
    import struct
    from tools.ui_theme import swf
    tags = []
    for k, n in enumerate(names):
        tags.append(swf.Tag(71, b"gfxfontlib.swf\0\x01\0" + struct.pack("<HH", 1, 10 + k) + n.encode() + b"\0"))
        html = f'<p align="left"><font face="{n}" size="{height // 20}" color="#ffffff" letterSpacing="0.0">X</font></p>'
        tags.append(swf.Tag(37, struct.pack("<H", 50 + k) + swf.rect(0, box, 0, 600) + b"\x81\x12"
                            + struct.pack("<HH", 10 + k, height) + b"\0" + html.encode() + b"\0"))
    return swf.Movie(b"FWS", 10, swf.rect(0, 25600, 0, 14400) + struct.pack("<HH", 30 << 8, 1), [*tags, swf.Tag(1, b""), swf.Tag(0, b"")]).to_bytes()


def test_set_face_gives_every_field_the_menu_face_by_one_import():
    names = ["$EverywhereFont", "$EverywhereMediumFont"]
    blob = _face_movie([*names, "$ConsoleFont"])
    assert len(menus.other_faces(blob, names)) >= 2
    out = menus.set_face(blob, names, {51: 0.5})
    assert menus.other_faces(out, names) == []
    from tools.ui_theme import swf
    m = swf.read(out)
    assert [n for t in m.tags if t.code == 71 for _, n in menus._imports(t)[1]] == [menus.MENU_FACE, "$ConsoleFont"]
    fields = [t.data for t in m.tags if t.code == 37]
    assert [menus._field(d)["height"] for d in fields] == [480, 240, 480]
    assert b'size="12"' in fields[1] and b'face="$ConsoleFont"' in fields[2]


def test_a_field_whose_longest_text_does_not_fit_is_set_smaller():
    from tools.ui_theme.swf import Font, Glyph
    font = Font(1, "wide", {ord("W"): Glyph(ord("W"), b"", 20480, (0, 0, 0, 0))}, 0, 0, 0)
    blob = _face_movie(["$EverywhereFont"])            # a 96 px line in letters 24 px high
    assert menus.fit_sizes(blob, {"50": "WWWW"}, font) == {50: 0.98}
    k = menus.fit_sizes(blob, {"50": "W" * 8}, font)[50]
    assert 0.48 < k < 0.5
    small = menus.set_face(blob, ["$EverywhereFont"], {50: k})
    assert menus.fit_sizes(small, {"50": "W" * 8}, font)[50] >= 0.98


def test_every_menu_behind_the_first_is_in_the_menu_face():
    mf = menus.spec()["menu_face"]
    assert {"startmenu.swf", "messagebox.swf", "quest_journal.swf", "creationclubmenu.swf", "creditsmenu.swf",
            "modmanager.swf", "bethesdanetlogin.swf", "logindialog.swf", "skyui/configpanel.swf"} <= set(mf["movies"])
    assert set(mf["longest"]) <= set(mf["movies"])
