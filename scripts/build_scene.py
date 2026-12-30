"""Draws the geometric Pacific Northwest artwork used across the site.

Writes to assets/img/:
  scene.svg        Wide home page scene (mountain, orca, evergreens, water)
  scene-phone.svg  The same scene composed for narrow screens
  treeline.svg     Repeating evergreen ridge above the footer
  ridge.svg        Small peaks under section headings
  rainier.svg      The scene's mountain, simplified, beside the name in the navigation bar
  favicon.svg      The same mountain on a square tile for the browser tab

The sky is transparent, so the page's own gradient shows through.
Run from the repository root: python3 scripts/build_scene.py
"""
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "img"


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def poly(pts, fill, opacity=None):
    p = " ".join(f"{n(x)},{n(y)}" for x, y in pts)
    o = f' opacity="{opacity}"' if opacity is not None else ""
    # A hairline stroke of the same color hides seams between facets.
    s = f' stroke="{fill}" stroke-width=".7" stroke-linejoin="round"' if opacity is None else ""
    return f'<polygon points="{p}" fill="{fill}"{s}{o}/>'


def lerp(a, b, t):
    return a + (b - a) * t


def mountain(cx, base, s=1.0, cols=10):
    """Ridges run down from the crest. Left faces catch the light, right faces are in shade."""
    rng = random.Random(11)
    # even columns are valleys, odd columns are ridges
    # (left x, right x, y) of each row, relative to the center and base
    rows = [(-78, 74, -430), (-205, 190, -322), (-352, 338, -196), (-600, 590, 0)]
    crest = [14, 4, 0, -5, -3, 1, 4, 0, -2, 5, 16]
    grid = []
    for r, (left, right, y) in enumerate(rows):
        row = []
        for k in range(cols + 1):
            edge = k in (0, cols)
            x = lerp(left, right, k / cols)
            dy = 0
            if r == 0:
                dy = crest[round(k * 10 / cols)]
            elif not edge:
                x += rng.uniform(-9, 9) * r
                if r == 1:
                    dy = rng.uniform(-22, 22)
                elif r == 2:  # snow reaches lower in the valleys
                    dy = (-46 if k % 2 else 44) + rng.uniform(-14, 14)
            row.append((cx + x * s, base + (y + dy) * s))
        grid.append(row)
    snow_lit = ["#fffaf6", "#fbf3f1", "#fdf6f3"]
    snow_dim = ["#c3c8e6", "#b3bade", "#d3d5ec"]
    rock_lit = ["#b9b7d8", "#c3bfdc", "#b1b1d5"]
    rock_dim = ["#8089bb", "#7580b4", "#8e95c4"]
    out = []
    for r in range(3):
        for k in range(cols):
            a, b, c, d = grid[r][k], grid[r][k + 1], grid[r + 1][k + 1], grid[r + 1][k]
            lit = k % 2 == 0
            pal = (snow_lit if lit else snow_dim) if r < 2 else (rock_lit if lit else rock_dim)
            i = rng.randrange(3)
            one, two = pal[i], pal[(i + 1) % 3]
            if (k + r) % 2:
                out += [poly([a, b, d], one), poly([b, c, d], two)]
            else:
                out += [poly([a, b, c], one), poly([a, c, d], two)]
    return "".join(out)


def hill(top, bottom, colors):
    """A ridge line filled with broad facets."""
    out = [poly(top + [(top[-1][0], bottom), (top[0][0], bottom)], colors[0])]
    for i in range(len(top) - 1):
        (x1, y1), (x2, y2) = top[i], top[i + 1]
        mid = lerp(x1, x2, 0.62 if i % 2 else 0.3)
        out.append(poly([(x1, y1), (x2, y2), (mid, bottom)], colors[1 + i % (len(colors) - 1)]))
    return "".join(out)


def y_on(top, x):
    for (x1, y1), (x2, y2) in zip(top, top[1:]):
        if x1 <= x <= x2:
            return lerp(y1, y2, (x - x1) / (x2 - x1))
    return top[-1][1]


def far_trees(top, x1, x2, seed, lit="#4f9088", dim="#3a7872", size=30):
    rng = random.Random(seed)
    out, x = [], x1
    while x < x2:
        h = size * rng.uniform(0.7, 1.25)
        w = h * 0.24
        y = y_on(top, x) + 5
        out.append(poly([(x, y - h), (x, y), (x - w, y)], lit))
        out.append(poly([(x, y - h), (x + w, y), (x, y)], dim))
        x += size * rng.uniform(0.38, 0.72)
    return "".join(out)


def tree(x, y, h, lit="#33786d", mid="#286459", dim="#1b4b4b"):
    """A tiered evergreen, light on the left half and dark on the right."""
    tiers = 5
    out = [poly([(x - h * .018, y - h * .1), (x + h * .018, y - h * .1), (x + h * .018, y), (x - h * .018, y)], "#6f4f55")]
    for i in reversed(range(tiers)):
        top = y - h * (1 - i * 0.165)
        bot = y - h * (0.72 - i * 0.162)
        w = h * (0.085 + i * 0.043)
        lift = h * 0.026
        out.append(poly([(x, top), (x, bot), (x - w * .5, bot - lift * .4), (x - w, bot + lift)], lit if i % 2 == 0 else mid))
        out.append(poly([(x, top), (x + w, bot + lift), (x + w * .5, bot - lift * .4), (x, bot)], dim))
    return "".join(out)


def water(w, y, h, seed):
    rng = random.Random(seed)
    out = [f'<rect y="{y}" width="{w}" height="{h}" fill="url(#water)"/>']
    rows = [y, y + h * .16, y + h * .4, y + h * .7, y + h]
    step = [250, 330, 430, 520]
    for r in range(4):
        x = -rng.uniform(0, 200)
        while x < w:
            s = step[r] * rng.uniform(.8, 1.25)
            t, b = rows[r], rows[r + 1]
            light = rng.random() < .5
            tri = [(x, b), (x + s * .55, t), (x + s * 1.1, b)] if rng.random() < .5 else [(x, t), (x + s * 1.1, t), (x + s * .5, b)]
            out.append(poly(tri, "#ffffff" if light else "#2d6690", round(rng.uniform(.05, .13), 2)))
            x += s
    return "".join(out)


def glints(cx, y, s=1.0):
    out = []
    for dx, dy, w in [(-120, 24, 330), (40, 46, 220), (-60, 72, 260), (70, 102, 130)]:
        x, yy = cx + dx * s, y + dy * s
        w *= s
        out.append(poly([(x - w / 2, yy), (x - w * .1, yy - 4 * s), (x + w / 2, yy), (x + w * .1, yy + 4 * s)], "#fff3f0", .5))
    return "".join(out)


def orca(x, y, s=1.0):
    """A breaching orca. (x, y) is where it leaves the water."""
    navy, light, dark, white, grey = "#26324b", "#3a4866", "#182236", "#fffaf6", "#a9b3cf"
    p = [
        # far flipper and dorsal fin
        ([(100, 136), (76, 44), (152, 93)], navy), ([(76, 44), (152, 93), (122, 112)], dark),
        # body
        ([(20, 232), (58, 178), (100, 134), (150, 93), (205, 62), (252, 48), (284, 52), (304, 68), (298, 80),
          (274, 100), (246, 128), (216, 166), (186, 206), (168, 232)], navy),
        ([(58, 178), (100, 134), (150, 93), (205, 62), (190, 92), (128, 146)], light),
        ([(205, 62), (252, 48), (284, 52), (244, 66), (190, 92)], "#46557a"),
        ([(20, 232), (58, 178), (128, 146), (96, 232)], navy),
        ([(128, 146), (190, 92), (236, 92), (196, 138), (140, 200), (96, 232)], dark),
        # belly
        ([(298, 80), (274, 100), (246, 128), (216, 166), (186, 206), (168, 232), (106, 232), (150, 200), (196, 146),
          (232, 104), (262, 86)], white),
        ([(246, 128), (216, 166), (186, 206), (168, 232), (138, 232), (196, 162)], "#d5dbee"),
        # saddle and eye patch
        ([(84, 166), (122, 134), (142, 140), (112, 168), (76, 190)], grey),
        ([(214, 82), (238, 66), (260, 64), (256, 74), (232, 88)], white),
        ([(268, 70), (274, 68), (276, 74), (270, 76)], white),
        # near flipper
        ([(196, 132), (222, 116), (238, 160), (232, 200), (212, 184)], navy),
        ([(222, 116), (238, 160), (232, 200), (218, 150)], dark),
    ]
    out = [f'<g transform="translate({n(x)} {n(y)}) scale({s}) translate(-120 -226)">']
    out.append(poly([(-110, 232), (-10, 212), (120, 206), (260, 212), (350, 230), (250, 250), (90, 258), (-30, 250)], "#d9ecf3", .38))
    out.append(poly([(-40, 230), (40, 217), (200, 217), (270, 230), (190, 243), (30, 243)], "#ffffff", .5))
    out += [poly(a, c) for a, c in p]
    for bx, tip, h, w in [(-22, -52, 42, 13), (6, -14, 58, 14), (30, 26, 34, 12), (62, 50, 40, 13), (110, 116, 26, 13),
                          (150, 160, 34, 13), (190, 208, 46, 14), (222, 256, 44, 13), (92, 84, 22, 14)]:
        out.append(poly([(bx - w, 232), (tip, 232 - h), (bx + w * .2, 238)], "#ffffff"))
        out.append(poly([(tip, 232 - h), (bx + w, 231), (bx + w * .2, 238)], "#cfe0ee"))
    return "".join(out) + "</g>"


DEFS = ('<defs><linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#8fbfcd"/>'
        '<stop offset="1" stop-color="#5a90b3"/></linearGradient></defs>')
FAR = ["#a9ccd1", "#b3d3d6", "#9fc5cc"]
NEAR = ["#69a598", "#76b0a1", "#5f9b90"]
SHORE = ["#3f8375", "#4a8f80", "#35766b", "#448979"]


def svg(w, h, body, attrs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" {attrs}>{body}</svg>\n'


def wide():
    w, h, wl = 2400, 760, 560
    far = [(0, 470), (150, 436), (330, 478), (520, 446), (720, 486), (900, 458), (1130, 494), (1400, 480), (1700, 500), (1980, 474), (2220, 430), (2400, 452)]
    left = [(0, 500), (260, 484), (430, 510), (660, 502), (850, 530), (1090, wl)]
    right = [(1560, wl), (1740, 530), (1900, 502), (2080, 508), (2260, 462), (2400, 474)]
    shore = [(1830, h), (1930, 716), (2080, 700), (2220, 668), (2310, 676), (2400, 650)]
    b = [DEFS, mountain(1640, 520), hill(far, wl, FAR)]
    b += [far_trees(left, 4, 1040, 3), hill(left, wl, NEAR), far_trees(right, 1600, 2400, 5), hill(right, wl, NEAR)]
    b += [tree(x, wl + 4, t, "#4a9184", "#3f8478", "#2f6d68") for x, t in
          [(52, 84), (98, 108), (150, 76), (410, 94), (452, 70), (1890, 84), (1936, 108), (1980, 76)]]
    b += [water(w, wl, h - wl, 4), glints(1690, wl), orca(1235, 668, 1.0)]
    b += [tree(1985, 722, 150), tree(2070, 712, 220)]
    b += [hill(shore, h, SHORE), tree(2165, 706, 330), tree(2350, 690, 360), tree(2262, 712, 430)]
    return svg(w, h, "".join(b), 'preserveAspectRatio="xMidYMax slice"')


def phone():
    w, h, wl = 1000, 700, 500
    far = [(0, 404), (140, 380), (300, 420), (520, 432), (760, 424), (900, 380), (1000, 398)]
    left = [(0, 442), (120, 452), (260, 472), (400, wl)]
    right = [(600, wl), (740, 458), (870, 440), (1000, 420)]
    shore = [(690, h), (780, 660), (880, 634), (1000, 610)]
    b = [DEFS, mountain(520, 460, .94), hill(far, wl, FAR)]
    b += [far_trees(left, 4, 370, 3, size=36), hill(left, wl, NEAR), far_trees(right, 640, 1000, 5, size=36), hill(right, wl, NEAR)]
    b += [tree(x, wl + 4, t, "#4a9184", "#3f8478", "#2f6d68") for x, t in [(40, 110), (100, 84)]]
    b += [water(w, wl, h - wl, 4), orca(290, 622, 1.05)]
    b += [tree(770, 672, 190), hill(shore, h, SHORE), tree(850, 658, 290), tree(945, 646, 370)]
    return svg(w, h, "".join(b), 'preserveAspectRatio="xMidYMax slice"')


def treeline():
    """Tiles left to right: the ridge starts and ends at the same height."""
    w, h = 1600, 120
    rng = random.Random(21)
    top = [(0, 92), (220, 78), (470, 96), (760, 74), (1040, 94), (1330, 80), (1600, 92)]
    b, x = [], 24
    while x < w - 20:
        t = rng.choice([34, 42, 50, 58, 72])
        if rng.random() < .72:
            b.append(tree(x, y_on(top, x) + 6, t, "#3a8074", "#2f7065", "#1f5350"))
        x += t * rng.uniform(.5, 1.0)
    b.append(hill(top, h, ["#1f5a54", "#24635b", "#1f5a54", "#22605a"]))
    return svg(w, h, "".join(b))


def ridge():
    b = [poly([(0, 14), (14, 3), (14, 14)], "#8fbfcd"), poly([(14, 3), (26, 14), (14, 14)], "#5a90b3"),
         poly([(18, 14), (34, 0), (34, 14)], "#c3c8e6"), poly([(34, 0), (50, 14), (34, 14)], "#8089bb"),
         poly([(44, 14), (55, 5), (55, 14)], "#69a598"), poly([(55, 5), (64, 14), (55, 14)], "#286459")]
    return svg(64, 14, "".join(b))



def small_mountain(w, h, sky=""):
    """Fewer, larger facets than the scene, so it stays clear at navigation bar size."""
    cx, base = w / 2, h - 90
    far = [(0, base - 40), (w * .3, base - 4), (w * .62, base - 14), (w, base - 58)]
    shore = [(0, h - 62), (w * .35, h - 40), (w * .7, h - 74), (w, h - 92)]
    b = [sky, mountain(cx, base, 1.0, cols=6), hill(far, h, NEAR), hill(shore, h, SHORE)]
    b += [tree(cx + dx, h - 34, t) for dx, t in [(-370, 210), (300, 190), (400, 270)]]
    return "".join(b)


def rainier():
    return svg(1000, 560, small_mountain(1000, 560))


def favicon():
    sky = ('<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#b9c0e6"/><stop offset=".5" '
           'stop-color="#e4c9e0"/><stop offset=".85" stop-color="#f9d9cb"/></linearGradient><clipPath id="c">'
           '<rect width="760" height="760" rx="150"/></clipPath></defs>')
    body = ('<g clip-path="url(#c)"><rect width="760" height="760" fill="url(#s)"/>'
            '<g transform="translate(-120 130)">' + small_mountain(1000, 630) + '</g></g>')
    return svg(760, 760, sky + body)


if __name__ == "__main__":
    for name, make in {"scene": wide, "scene-phone": phone, "treeline": treeline, "ridge": ridge,
                       "rainier": rainier, "favicon": favicon}.items():
        (OUT / f"{name}.svg").write_text(make(), encoding="utf-8")
        print(name, (OUT / f"{name}.svg").stat().st_size)
