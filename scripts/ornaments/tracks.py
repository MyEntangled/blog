"""Draws the dividers of the site: Nina's tracks for the raccoon version, and dots for the standard version.

Files in public/ornaments/: paw.svg, tracks.svg, tracks-short.svg, dots.svg, dots-short.svg.

The print is a raccoon's front foot: a broad palm pad and five long, separated toes, like a small hand.
The trail crosses [-1, 1] with one print at each Chebyshev node of degree N, so the steps become
shorter towards the two ends, where the nodes crowd. The short trail, with fewer prints, is for phones.
The dots sit at Chebyshev nodes too. They are smaller than the prints, so there are more of them.
The site colours all these files through a CSS mask.

    python3 scripts/ornaments/tracks.py
"""
import math
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "public", "ornaments")
N = 10                      # number of prints in the trail
WIDTH, HEIGHT = 640, 34     # size of the trail
PRINT = 19                  # size of one print in the trail
GAP = 5.2                   # vertical offset between the left and the right foot
DOTS = 22                   # number of dots in the divider of the standard version


def toe(cx, cy, rx, ry, angle):
    return (f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" '
            f'transform="rotate({angle:.1f} {cx:.2f} {cy:.2f})"/>')


def paw_shapes():
    """One print in a 32 x 32 box, toes up."""
    palm = ('<path d="M8.7 22.1 C8.4 19.1 11.5 17.2 16 17.2 C20.5 17.2 23.8 19 23.4 22.2 '
            'C23.1 24.8 21.1 26.8 18.6 26.5 C17.6 26.4 16.9 25.8 16 25.8 C15.1 25.8 14.4 26.4 13.4 26.5 '
            'C10.9 26.8 9 24.8 8.7 22.1 Z"/>')
    toes = [toe(6.1, 16.0, 1.55, 4.0, -56), toe(9.4, 9.3, 1.62, 4.8, -25), toe(16.0, 6.8, 1.72, 5.2, 0),
            toe(22.6, 9.3, 1.62, 4.8, 25), toe(25.9, 16.0, 1.55, 4.0, 56)]
    return palm + "".join(toes)


def paw():
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">{paw_shapes()}</svg>\n'


def trail(n=N, width=WIDTH, height=HEIGHT, size=PRINT, gap=GAP, margin=14):
    half = (width - 2 * margin) / 2
    scale = size / 32
    prints = []
    for k in range(n):
        x = -math.cos((2 * k + 1) * math.pi / (2 * n))      # the Chebyshev nodes, from about -1 to 1
        left = k % 2 == 0
        cx, cy = width / 2 + half * x, height / 2 + (-gap if left else gap)
        # walking to the right: the toes point right, and every other foot is mirrored
        transform = (f"translate({cx:.2f} {cy:.2f}) rotate(90) "
                     f"scale({-scale if left else scale:.4f} {scale:.4f}) translate(-16 -16)")
        prints.append(f'<g transform="{transform}">{paw_shapes()}</g>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">{"".join(prints)}</svg>\n'


def dots(n=DOTS, width=WIDTH, height=HEIGHT, radius=1.9, margin=14):
    half = (width - 2 * margin) / 2
    xs = [width / 2 - half * math.cos((2 * k + 1) * math.pi / (2 * n)) for k in range(n)]
    circles = "".join(f'<circle cx="{x:.2f}" cy="{height / 2:g}" r="{radius:g}"/>' for x in xs)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">{circles}</svg>\n'


if __name__ == "__main__":
    files = (("paw.svg", paw()), ("tracks.svg", trail()),
             ("tracks-short.svg", trail(n=8, width=360, height=34, size=17, gap=4.8, margin=10)),
             ("dots.svg", dots()), ("dots-short.svg", dots(n=16, width=360, height=34, radius=1.8, margin=10)))
    for name, svg in files:
        with open(os.path.join(OUT, name), "w") as f:
            f.write(svg)
        print("wrote", name)
