"""The new world's looks: each region kind's sky, sun, cloud, fog, ambient and colour grade, made from one palette so
they agree by construction, in three readings of Black Marsh the owner compares in game (A natural, B sombre,
C luminous). The recipe is docs/design/atmosphere.md; the references and the history
docs/research/world/nw-118-lighting.md.

    python3 -m tools.newworld.looks swatch [--out out/atmosphere]   # one sheet per region kind: looks-<kind>.png

A region kind's palette is its real place by the hour: the sky's zenith and horizon at dawn, noon, dusk and night,
its rain sky, the sun's colour, the bounce from its ground and leaves, and how close its canopy is. Every colour of a
weather is derived from that palette: the far fog is the horizon, the near fog the horizon dimmer, the ambient the
sky between zenith and horizon lit a little by the sun, the light from below the ground's bounce, the clouds the sun
over the horizon. A weather kind moves the sky toward the kind's rain sky and lets less sun through. A look sets the
levels (how bright the sky, the sun and the shade) and the grade. Warmth comes from the sun, the bounce and the
grade; the haze stays cream to white by day (humid haze scatters every colour alike), never olive or yellow.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

TODS = ("Sunrise", "Day", "Sunset", "Night")
HOURS = ("dawn", "noon", "dusk", "night")

# Each kind's real place, by the hour (sRGB). "close" is how much of the sky the canopy takes (0 open, 1 closed):
# it darkens the shade and the sun on the ground. "clear" is how clean the air is (0 thick haze, 1 clean): it deepens
# the sky's blue. "bounce" is the light thrown up by the ground and leaves.
CLASSES = {
    "blackwater-swamp": {
        "ref": "Sebangau and Belait peat-swamp forest, Borneo: stunted forest round tea-black water, a heavy white "
               "sky, green-gold light in shafts, close and dim under the trees",
        "close": 0.6, "clear": 0.2, "sun_k": 5300, "bounce": (96, 88, 44),
        "noon": ((124, 148, 160), (226, 214, 190)), "dawn": ((112, 118, 150), (236, 196, 160)),
        "dusk": ((86, 72, 120), (220, 140, 104)), "night": ((22, 34, 46), (40, 56, 66)), "rain": (162, 150, 134)},
    "green-marsh": {
        "ref": "Kerala's Kuttanad backwaters and Borneo's open marsh: open water and vivid paddy under a milky, "
               "luminous sky; bright and wide",
        "close": 0.0, "clear": 0.4, "sun_k": 5600, "bounce": (120, 136, 62),
        "noon": ((108, 156, 196), (240, 236, 218)), "dawn": ((128, 132, 176), (246, 190, 168)),
        "dusk": ((92, 80, 140), (242, 150, 110)), "night": ((24, 40, 58), (46, 66, 80)), "rain": (174, 170, 154)},
    "river-corridor": {
        "ref": "the Kinabatangan and Rajang, Borneo; the Periyar, Kerala: a wide sky over bronze water, towering "
               "cloud by afternoon, golden-white haze over the warm river, fog on the water at dawn",
        "close": 0.2, "clear": 0.45, "sun_k": 5500, "bounce": (112, 92, 54),
        "noon": ((96, 146, 196), (238, 228, 204)), "dawn": ((120, 124, 168), (244, 200, 150)),
        "dusk": ((90, 74, 132), (236, 138, 92)), "night": ((22, 38, 56), (44, 62, 76)), "rain": (158, 156, 140)},
    "rainforest": {
        "ref": "Danum Valley, Sabah: tall closed canopy, 1-2 % of the light on the floor, brilliant gaps, steam off the "
               "leaves after rain, far ridges fading into a pale haze",
        "close": 0.85, "clear": 0.3, "sun_k": 5400, "bounce": (84, 104, 46),
        "noon": ((100, 146, 178), (212, 224, 224)), "dawn": ((114, 122, 158), (232, 200, 170)),
        "dusk": ((80, 74, 124), (214, 146, 112)), "night": ((20, 34, 44), (38, 54, 62)), "rain": (130, 148, 158)},
    "highland": {
        "ref": "the Western Ghats at Munnar and the Nilgiris; Mulu's karst: cooler clean air, a deeper blue sky, crisp "
               "far ridges, cloud lying below you at dawn",
        "close": 0.1, "clear": 0.9, "sun_k": 5900, "bounce": (98, 104, 72),
        "noon": ((64, 124, 200), (206, 220, 232)), "dawn": ((110, 126, 182), (244, 204, 186)),
        "dusk": ((70, 68, 140), (226, 150, 130)), "night": ((20, 36, 66), (40, 60, 86)), "rain": (152, 158, 160)},
    "coast-east": {
        "ref": "the windward monsoon coast (Kerala's and Sabah's east): long swell, squalls off the sea, a silver-white "
               "salt haze, strong light on wet sand kept soft",
        "close": 0.0, "clear": 0.6, "sun_k": 5700, "bounce": (138, 126, 98),
        "noon": ((80, 140, 206), (214, 226, 238)), "dawn": ((122, 134, 184), (246, 196, 176)),
        "dusk": ((84, 80, 146), (232, 150, 128)), "night": ((22, 40, 62), (44, 66, 84)), "rain": (144, 160, 176)},
    "coast-south": {
        "ref": "the Sundarbans and the Mahakam delta: mud flats and mangrove on the hottest, haziest coast, a warm milky "
               "sky, light bounced off wet mud",
        "close": 0.2, "clear": 0.2, "sun_k": 5300, "bounce": (122, 104, 74),
        "noon": ((122, 156, 182), (240, 230, 208)), "dawn": ((126, 124, 164), (246, 190, 150)),
        "dusk": ((96, 76, 128), (236, 136, 96)), "night": ((24, 38, 52), (46, 62, 72)), "rain": (160, 156, 142)},
    "coast-west": {
        "ref": "the mangrove coasts of Sabah and Kerala's west: brackish channels between dark mangrove walls, a humid "
               "pale sky, still water",
        "close": 0.35, "clear": 0.35, "sun_k": 5450, "bounce": (96, 98, 62),
        "noon": ((108, 152, 188), (234, 230, 214)), "dawn": ((124, 128, 170), (242, 194, 164)),
        "dusk": ((88, 76, 134), (228, 142, 108)), "night": ((22, 38, 54), (44, 62, 74)), "rain": (154, 156, 146)},
    "island": {
        "ref": "Sabah's offshore islands and Lakshadweep: the cleanest air, the brightest light, a blue sky over blue "
               "sea, salt haze only",
        "close": 0.0, "clear": 0.85, "sun_k": 5800, "bounce": (150, 140, 110),
        "noon": ((66, 132, 206), (214, 228, 236)), "dawn": ((120, 134, 190), (248, 200, 180)),
        "dusk": ((76, 74, 150), (236, 146, 124)), "night": ((20, 38, 68), (42, 64, 88)), "rain": (152, 160, 164)},
}
# latitude: the south hotter and hazier (warmer sun, paler sky), the north clearer (cooler sun, deeper sky)
BANDS = {"north": {"sun_k": 200, "haze": -0.15}, "middle": {"sun_k": 0, "haze": 0.0}, "south": {"sun_k": -200, "haze": 0.15}}

# The three readings of Black Marsh: humid, heavy, ancient, sometimes sombre; never a beach holiday, never alien.
#   levels at noon (luminance of 255): the zenith, the horizon, the sun, the open-ground ambient; night levels are
#   kept at or above Skyrim's own (night ambient median 85 over its regional weathers).
LOOKS = {
    "A": {"name": "Natural", "words": "the real place on an ordinary day: a warm soft sun through humid air, cream-white "
          "haze, blue between the clouds, rich wet greens, shadows that stay readable",
          "levels": {"zenith": 148, "horizon": 214, "sun": 210, "ambient": 150, "night": 1.0},
          "warm": 0.0, "close": 0.0,
          "grade": {"Cinematic.Saturation": 1.55, "Cinematic.Contrast": 1.25, "Cinematic.Brightness": 1.06,
                    "Hdr.BloomScale": 1.6, "Hdr.BloomThreshold": 0.55, "Hdr.SunlightScale": 1.35}},
    "B": {"name": "Sombre", "words": "a peat forest under cloud: lower, heavier light, deeper warm shade, the sun "
          "golder and weaker, colour rich but dark; old and close",
          "levels": {"zenith": 100, "horizon": 158, "sun": 165, "ambient": 80, "night": 0.85},
          "warm": 0.2, "close": 0.25,
          "grade": {"Cinematic.Saturation": 1.35, "Cinematic.Contrast": 1.45, "Cinematic.Brightness": 0.92,
                    "Hdr.BloomScale": 1.2, "Hdr.BloomThreshold": 0.62, "Hdr.SunlightScale": 1.15}},
    "C": {"name": "Luminous", "words": "steam lit from inside: a glowing cream sky, bright soft light from everywhere, "
          "low contrast, the haze shining gold where the sun strikes",
          "levels": {"zenith": 188, "horizon": 238, "sun": 222, "ambient": 200, "night": 1.25},
          "warm": 0.08, "close": -0.25,
          "grade": {"Cinematic.Saturation": 1.6, "Cinematic.Contrast": 1.05, "Cinematic.Brightness": 1.18,
                    "Hdr.BloomScale": 2.2, "Hdr.BloomThreshold": 0.45, "Hdr.SunlightScale": 1.3}},
}
DEFAULT = "A"
# a weather kind: how far its sky goes to the rain sky, how much sun gets through, how dark it is overall
OVERCAST = {"fair": 0.0, "cloudy": 0.4, "mist": 0.65, "steam": 0.5, "rain": 0.85, "storm": 0.95}
SUN_THROUGH = {"fair": 1.0, "cloudy": 0.78, "mist": 0.6, "steam": 0.72, "rain": 0.5, "storm": 0.4}
DARKEN = {"fair": 1.0, "cloudy": 0.94, "mist": 1.0, "steam": 1.0, "rain": 0.76, "storm": 0.62}
PALE = {"mist", "steam"}       # mist and steam go to a pale luminous veil of the horizon's own colour, not to grey
WET = (134, 148, 152)          # rain light is cool-neutral, so wet leaves stay a deep green instead of olive
NIGHT_KEEP = 0.4               # at night a weather keeps only this share of its darkening: a rain night stays walkable
# the hour against noon: sky and light levels, the low sun's colour temperature
HOUR = {"Sunrise": {"sky": 0.7, "light": 0.82, "sun_k": 3200}, "Day": {"sky": 1.0, "light": 1.0, "sun_k": None},
        "Sunset": {"sky": 0.62, "light": 0.78, "sun_k": 2900}, "Night": {"sky": 1.0, "light": 1.0, "sun_k": None}}
MOON = (150, 182, 214)        # moonlight through humid air: blue-teal
NIGHT = {"zenith": 34, "horizon": 54, "sun": 96, "ambient": 90}   # Skyrim's night ambient median is 85


def kelvin_rgb(k: float) -> tuple[float, float, float]:
    t = k / 100
    r = 255 if t <= 66 else 329.698727446 * (t - 60) ** -0.1332047592
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * (t - 60) ** -0.0755148492
    b = 255 if t >= 66 else 0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307
    return tuple(min(255.0, max(0.0, v)) for v in (r, g, b))


def lum(c) -> float:
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def mix(a, b, f: float):
    return tuple(x * (1 - f) + y * f for x, y in zip(a, b))


def at(c, y: float) -> list[int]:
    """c's hue at luminance y (held under 255)."""
    l = lum(c) or 1
    v = [x * y / l for x in c]
    m = max(v)
    if m > 255:
        v = [x * 255 / m for x in v]
    return [int(round(min(255, max(0, x)))) for x in v]


def palette(look: str, cid: str, band: str, tod: str, kind: str = "fair") -> dict[str, list[int]]:
    """Every colour of one weather at one hour, each derived from the kind's place and the look's levels."""
    lk, c, h, b = LOOKS[look], CLASSES[cid], HOUR[tod], BANDS[band]
    L, o, dk = lk["levels"], OVERCAST[kind], DARKEN[kind]
    key = {"Sunrise": "dawn", "Day": "noon", "Sunset": "dusk", "Night": "night"}[tod]
    zen, hor = c[key]
    if tod == "Day":       # latitude: haze pales the zenith toward the horizon; clean air keeps it
        zen = mix(zen, hor, max(0.0, b["haze"]) * 0.5)
        zen = mix(zen, (40, 100, 200), max(0.0, -b["haze"]) * 0.5)
    if tod == "Night":
        sun = MOON
        lv = {k: NIGHT[k] * L["night"] for k in NIGHT}
    else:
        sun = kelvin_rgb(h["sun_k"] or (c["sun_k"] + b["sun_k"]))
        sun = mix(sun, (255, 196, 120), lk["warm"])
        lv = {k: L[k] * (h["sky"] if k in ("zenith", "horizon") else h["light"]) for k in ("zenith", "horizon", "sun", "ambient")}
    if kind in PALE:
        veil = mix(hor, (244, 238, 228), 0.45)
        zen, hor = mix(zen, veil, o), mix(hor, veil, o * 0.6)
        lv = dict(lv, zenith=lv["zenith"] * (1 + 0.3 * o), horizon=lv["horizon"] * (1 + 0.08 * o))
    else:
        rain = mix(c["rain"], WET, 0.3) if tod != "Night" else mix(c["rain"], c["night"][1], 0.7)
        zen, hor = mix(zen, rain, o), mix(hor, rain, o)
    sun = mix(sun, hor, o * 0.4)
    through = SUN_THROUGH[kind]
    if tod == "Night":
        dk, through = 1 - (1 - dk) * NIGHT_KEEP, 1 - (1 - through) * NIGHT_KEEP
    close = min(1.0, max(0.0, c["close"] + lk["close"]))
    shade = 1 - (0.1 if tod == "Night" else 0.35) * close   # a night stays readable under a canopy
    zl = lv["zenith"] * dk
    hl = lv["horizon"] * dk
    sl = lv["sun"] * dk * through * (1 - 0.15 * close)
    al = lv["ambient"] * dk * shade * (1 + 0.1 * o)
    sky_mid = mix(zen, hor, 0.6)
    amb = mix(sky_mid, sun, 0.25)
    bounce = mix(c["bounce"], sun, 0.3)
    side = mix(amb, bounce, 0.25)
    return {
        "SkyUpperColor": at(zen, zl), "SkyLowerColor": at(mix(zen, hor, 0.7), (zl + hl) / 2), "HorizonColor": at(hor, hl),
        "FogFarColor": at(hor, hl * 0.95), "FogNearColor": at(hor, hl * 0.8),
        "SunlightColor": at(sun, sl), "EffectLightingColor": at(sun, sl * 0.9), "AmbientColor": at(amb, al),
        "Cloud": at(mix(hor, sun, 0.45), min(250, hl * 1.06)),
        "DirectionalXPlus": at(side, al), "DirectionalXMinus": at(side, al * 0.95), "DirectionalYPlus": at(side, al),
        "DirectionalYMinus": at(side, al * 0.95),
        "DirectionalZPlus": at(bounce, al * 0.6),        # light thrown up by the ground and leaves
        "DirectionalZMinus": at(zen, al * 1.1),          # the sky's light from above
    }


def grade(look: str, tod: str, kind: str) -> dict[str, float]:
    g = dict(LOOKS[look]["grade"])
    o = OVERCAST[kind]
    g["Cinematic.Saturation"] = round(g["Cinematic.Saturation"] * (1 - 0.08 * o) * (0.9 if tod == "Night" else 1), 3)
    g["Cinematic.Contrast"] = round(g["Cinematic.Contrast"] * (1 - 0.05 * o), 3)
    return g


NIGHT_WARMTH = 0.86         # red to blue in the night's tint: the middle of the 52 weathers `Skyrim*` of Skyrim.esm (.63 to 2.16)


def tint(look: str, cid: str, band: str, tod: str, kind: str) -> list[int]:
    """The image space's tint: the hour's sunlight over the horizon, so the grade leans the way the light does."""
    p = palette(look, cid, band, tod, kind)
    c = at(mix(p["SunlightColor"], p["HorizonColor"], 0.5), 200)
    if tod == "Night":      # the night's sky and light are blue already; a blue grade over them takes the warmth from every lamp
        grey = at([1, 1, 1], 200)
        c = next(q for k in range(21) if min((q := mix(c, grey, k / 20))[0] / q[2], 1.0) >= NIGHT_WARMTH)
    return [round(v) for v in c]     # the image space's colour is whole numbers, and the plugin's writer refuses a fraction


# ---- the height fog (Community Shaders' Exponential Height Fog, tools/newworld/atmosphere_cs.py) -------------------
# The feature's fog (ExponentialHeightFog.hlsli) has no top: its density is `density` at and below the floor and
# halves every 1000 / FALLOFF units above it, the same at every hour. A ray to the sky at elevation e sees
# 2^(-density / (FALLOFF sin e)) of the sky (the camera at or below the floor, the worst case). Its thinnest layer
# (falloff 2.0, the feature's most) halves every 500 units, about seven metres: a camera at the floor stands inside
# it. So the feature cannot draw mist that stops below the eye. It is the air's haze: thin, the same colour as the
# horizon, softening the distance and denser down in the hollows and over the water. The visible low drifting cloud
# is the placed mist (FXMistLow statics, tools/newworld/world/mist.py).
FOG_FALLOFF = 2.0
FOG_HALF = 1000 / FOG_FALLOFF       # units over the floor at which the fog's density is half its floor's
EYE = 120                           # the camera's height over the ground, units
FOG_ZENITH_MIN = 0.95               # the sky straight up through the fog, every weather, every look
FOG_LOW_MIN = 0.8                   # the sky at 15 degrees through the fog, every weather (the cap above gives 0.82)
FOG_CAP = round(-FOG_FALLOFF * math.log2(FOG_ZENITH_MIN), 4)   # the densest fog that leaves FOG_ZENITH_MIN: 0.148
# share of the cap by weather kind (mist and steam thicken the air, they do not paint the sky), by region kind (thick
# over the peat swamp and the open marsh, thin on the highland, the islands and the windward coasts), by look
FOG_KIND = {"fair": 0.3, "cloudy": 0.4, "mist": 1.0, "steam": 0.9, "rain": 0.6, "storm": 0.6}
FOG_CLASS = {"blackwater-swamp": 1.0, "green-marsh": 1.0, "river-corridor": 0.9, "rainforest": 0.85,
             "coast-south": 0.8, "coast-west": 0.6, "coast-east": 0.55, "island": 0.4, "highland": 0.4}
FOG_LOOK = {"A": 0.9, "B": 1.0, "C": 0.8}


def fog_density(look: str, cid: str, kind: str) -> float:
    """The height fog's density (the feature's "Fog Density") for one weather: never past FOG_CAP."""
    return round(min(FOG_CAP, FOG_CAP * FOG_KIND[kind] * FOG_CLASS[cid] * FOG_LOOK[look]), 4)


def fog_through(density: float, elevation_deg: float, above_floor: float = 0.0) -> float:
    """The share of the sky seen at an elevation through the fog: the shader's line integral to the far plane."""
    d0, f = density * 1e-3 * 2 ** (-FOG_FALLOFF * 1e-3 * max(above_floor, 0.0)), FOG_FALLOFF * 1e-3
    return 2 ** (-d0 / (f * math.sin(math.radians(max(elevation_deg, 0.5)))))


def sky_seen(look: str, cid: str, band: str, tod: str, kind: str, elevation_deg: float) -> list[int]:
    """The sky at an elevation as the player sees it through the height fog (the fog takes the weather's near fog
    colour, the feature's "Original Fog Color Amount" 1; the sun's forward scatter left out)."""
    p = palette(look, cid, band, tod, kind)
    f = min(1.0, elevation_deg / 40)
    sky = mix(p["HorizonColor"], mix(p["SkyLowerColor"], p["SkyUpperColor"], f), min(1.0, elevation_deg / 8))
    t = fog_through(fog_density(look, cid, kind), elevation_deg)
    return [int(round(v)) for v in mix(p["FogNearColor"], sky, t)]


# ---- swatches -----------------------------------------------------------------------------------------------------

MATERIALS = {"leaf": (58, 92, 34), "water": (34, 40, 36), "skin": (96, 112, 70), "thatch": (132, 104, 66)}


def lit(albedo, p, up: float = 1.0) -> tuple[int, int, int]:
    """A flat material facing up-and-sunward, lit by the sun and the sky (a rough stand-in for the engine)."""
    sun, sky = p["SunlightColor"], p["DirectionalZMinus"]
    return tuple(int(min(255, albedo[i] / 255 * (sun[i] * 0.75 + sky[i] * 0.45 * up) * 1.6)) for i in range(3))


def _ball(draw, cx, cy, r, p, img):
    """A grey ball lit by the sun from the upper left and the ambient around it (Lambert, sRGB-ish)."""
    sun = p["SunlightColor"]
    up, down, side = p["DirectionalZMinus"], p["DirectionalZPlus"], p["DirectionalXPlus"]
    lx, ly, lz = -0.5, -0.6, 0.62
    alb = 0.55
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y > r * r:
                continue
            nx, ny = x / r, y / r
            nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny))
            d = max(0.0, nx * lx + ny * ly + nz * lz)
            t = (1 - ny) / 2                                   # up 1, down 0
            amb = [down[i] * (1 - t) + up[i] * t * 0.7 + side[i] * 0.3 for i in range(3)]
            col = tuple(int(min(255, alb * (amb[i] * 0.55 + sun[i] * d * 0.9))) for i in range(3))
            img.putpixel((cx + x, cy + y), col)


REFERENCES = Path(__file__).resolve().parents[2] / "newworld/sources/atmosphere/references.json"
CELLS = (("Sunrise", "fair"), ("Day", "fair"), ("Sunset", "fair"), ("Night", "fair"), ("Sunrise", "mist"),
         ("Day", "rain"), ("Night", "rain"))


def swatch(out: Path, looks=("A", "B", "C")) -> list[Path]:
    """One sheet per region kind: its reference palette (five colours picked from a photograph of its real place, by
    k-means, with the source), then a row per look of the hours and weathers: the sky from zenith to horizon with the
    sun and a cloud, the land fading into the fog, a grey ball lit by the sun and the ambient, and leaf, water,
    Argonian skin and thatch lit the same way."""
    import json
    from PIL import Image, ImageDraw
    refs = json.loads(REFERENCES.read_text()) if REFERENCES.exists() else {}
    cw, ch, lw = 170, 150, 260
    paths = []
    out.mkdir(parents=True, exist_ok=True)
    for cid, c in CLASSES.items():
        img = Image.new("RGB", (lw + cw * len(CELLS), 40 + ch * len(looks) + 70), (22, 22, 22))
        dr = ImageDraw.Draw(img)
        dr.text((6, 6), f"{cid}: {c['ref'][:150]}", fill=(235, 235, 235))
        for ci, (t, k) in enumerate(CELLS):
            dr.text((lw + ci * cw + 4, 24), f"{k} {dict(zip(TODS, HOURS))[t]}", fill=(220, 220, 220))
        for ri, lk in enumerate(looks):
            y0 = 40 + ri * ch
            dr.text((6, y0 + 50), f"{lk}: {LOOKS[lk]['name']}", fill=(230, 230, 230))
            for ci, (t, k) in enumerate(CELLS):
                p = palette(lk, cid, "middle", t, k)
                x0 = lw + ci * cw
                for yy in range(80):   # the sky through the height fog, from 90 degrees down to the horizon
                    col = sky_seen(lk, cid, "middle", t, k, 90 * (1 - yy / 80))
                    dr.line([(x0, y0 + yy), (x0 + cw - 56, y0 + yy)], fill=tuple(col))
                for sy, el in ((y0 + 4, 90), (y0 + 50, 10)):   # swatches: straight up, and 10 degrees up
                    dr.rectangle([x0 + cw - 78, sy, x0 + cw - 60, sy + 18], fill=tuple(sky_seen(lk, cid, "middle", t, k, el)),
                                 outline=(20, 20, 20))
                dr.ellipse([x0 + 8, y0 + 8, x0 + 22, y0 + 22], fill=tuple(p["SunlightColor"]))
                dr.ellipse([x0 + 40, y0 + 16, x0 + 90, y0 + 32], fill=tuple(p["Cloud"]))
                for yy in range(80, 110):
                    f = (yy - 80) / 29
                    dr.line([(x0, y0 + yy), (x0 + cw - 56, y0 + yy)], fill=tuple(int(v) for v in mix(p["FogFarColor"], p["FogNearColor"], f)))
                for mi, alb in enumerate(MATERIALS.values()):
                    dr.rectangle([x0 + mi * 28, y0 + 112, x0 + mi * 28 + 26, y0 + 140], fill=lit(alb, p))
                _ball(dr, x0 + cw - 30, y0 + 60, 22, p, img)
        yb = 40 + ch * len(looks) + 6
        dr.text((6, yb), "each cell: the sky as seen through the height fog (squares: straight up, 10 degrees up); chips: leaf, water, Argonian skin, thatch; the ball is grey", fill=(200, 200, 200))
        r = refs.get(cid)
        if r:
            dr.text((6, yb + 20), f"reference: {r['file']} ({r['page']})"[:200], fill=(200, 200, 200))
            for i, col in enumerate(r["palette"]):
                dr.rectangle([6 + i * 50, yb + 38, 54 + i * 50, yb + 64], fill=tuple(col))
        path = out / f"looks-{cid}.png"
        img.save(path)
        paths.append(path)
    return paths


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("swatch",))
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[2] / "out/atmosphere")
    a = ap.parse_args(argv)
    for p in swatch(a.out):
        print(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
