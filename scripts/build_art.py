"""Draws the small geometric Pacific Northwest artwork used across the site.

Writes to assets/img/:
  treeline.svg     Repeating evergreen ridge above the footer
  ridge.svg        Small peaks under section headings

The home page banner art, assets/img/sound.svg, is a separate hand-made file.
Run from the repository root: python3 scripts/build_art.py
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


def svg(w, h, body, attrs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" {attrs}>{body}</svg>\n'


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


if __name__ == "__main__":
    for name, make in {"treeline": treeline, "ridge": ridge}.items():
        (OUT / f"{name}.svg").write_text(make(), encoding="utf-8")
        print(name, (OUT / f"{name}.svg").stat().st_size)
