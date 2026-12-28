"""ARMOZE: the name stands on the map as zones. The O is drawn point by point, then a route finds its way
from one marker to the other. The map is Belleau Wood from the app's own library, and the letters are the polygons
of the app's banner (docs/art/scenes.js in its repo)."""
import math

from PIL import Image, ImageDraw

from common import WIDE, out, smooth, source
from pixels import floor_line, save_film

HIGH, FLOOR, FINE = 660, 520, 2
MAP = "https://github.com/Jeremy8776/ARMOZE-Map-Editor/releases/download/maps-library-v1/Belleau.png"
DARK, ORANGE, BLUE, RED = (16, 32, 26), (255, 122, 0), (0, 87, 217), (214, 40, 57)
LETTERS = {
    "A": (80, [0, 100, 0, 20, 20, 0, 37, 0, 37, 24, 24, 24, 24, 50, 56, 50, 56, 24, 43, 24, 43, 0, 60, 0, 80, 20, 80, 100, 56, 100, 56, 72, 24, 72, 24, 100]),
    "R": (80, [0, 0, 60, 0, 80, 20, 80, 46, 68, 58, 80, 70, 80, 100, 56, 100, 56, 78, 46, 68, 24, 68, 24, 100, 0, 100, 0, 38, 24, 38, 24, 46, 56, 46, 56, 24, 24, 24, 24, 32, 0, 32]),
    "M": (100, [0, 100, 0, 0, 24, 0, 50, 34, 76, 0, 100, 0, 100, 100, 76, 100, 76, 40, 50, 73, 24, 40, 24, 100]),
    "O": (80, [20, 0, 37, 0, 37, 24, 24, 24, 24, 76, 56, 76, 56, 24, 43, 24, 43, 0, 60, 0, 80, 20, 80, 80, 60, 100, 20, 100, 0, 80, 0, 20]),
    "Z": (80, [0, 0, 80, 0, 80, 26, 34, 76, 80, 76, 80, 100, 0, 100, 0, 74, 46, 24, 0, 24]),
    "E": (76, [0, 0, 76, 0, 76, 24, 24, 24, 24, 38, 62, 38, 62, 62, 24, 62, 24, 76, 76, 76, 76, 100, 0, 100]),
}
SCALE, GAP, TOP = 1.99, 11, 72
ROUTE = [(92, 420), (300, 372), (452, 440), (640, 352), (838, 446), (1010, 330), (1106, 398)]
FPS, DRAW, WALK, REST = 20, (0.3, 2.6), (3.1, 5.0), 8.0


def zones() -> dict[str, list[tuple[float, float]]]:
    total = sum(LETTERS[c][0] + GAP for c in "ARMOZE") - GAP
    left, found = (WIDE - total * SCALE) / 2, {}
    for char in "ARMOZE":
        wide, flat = LETTERS[char]
        found[char] = [(left + x * SCALE, TOP + y * SCALE) for x, y in zip(flat[::2], flat[1::2])]
        left += (wide + GAP) * SCALE
    return found


def curve(points: list[tuple[float, float]], steps: int = 40) -> list[tuple[float, float]]:
    """A soft line through all points (Catmull-Rom)."""
    ends, found = [points[0], *points, points[-1]], []
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        for i in range(steps):
            t = i / steps
            found.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)))
    return [*found, points[-1]]


def big(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    return [(x * FINE, y * FINE) for x, y in points]


def dot(draw: ImageDraw.ImageDraw, at: tuple[float, float], r: float, **colours) -> None:
    x, y = at
    draw.ellipse([(x - r) * FINE, (y - r) * FINE, (x + r) * FINE, (y + r) * FINE], **colours)


def pointer(draw: ImageDraw.ImageDraw, x: float, y: float) -> None:
    shape = [(0, 0), (0, 46), (11, 36), (19, 54), (28, 50), (20, 33), (35, 33)]
    draw.polygon(big([(x + a, y + b) for a, b in shape]), fill="#ffffff", outline="#000000", width=3 * FINE)


def marker(draw: ImageDraw.ImageDraw, at: tuple[float, float], second: float, enemy: bool) -> None:
    """A friendly box or a hostile diamond, as in the editor. It drops onto the map from above."""
    if second < 0:
        return
    x, y = at[0], at[1] - 190 * (1 - out(second / 0.35))
    half = 40 if enemy else 46
    shape = [(x, y - half), (x + half, y), (x, y + half), (x - half, y)] if enemy else [(x - half, y - 30), (x + half, y - 30), (x + half, y + 30), (x - half, y + 30)]
    draw.polygon(big(shape), fill="#ff8f8f" if enemy else "#7fd4ff", outline="#000000", width=5 * FINE)
    if enemy:
        dot(draw, (x, y), 10, fill="#000000")
    else:
        draw.line(big([shape[0], shape[2]]), fill="#000000", width=5 * FINE)
        draw.line(big([shape[1], shape[3]]), fill="#000000", width=5 * FINE)


def main() -> None:
    Image.MAX_IMAGE_PIXELS = None  # the map is 6016 pixels square, and it is ours
    field = Image.open(source("belleau.png", MAP)).convert("RGB").crop((1300, 1500, 1300 + 3000, 1500 + 1650))
    field = field.resize((WIDE * FINE, HIGH * FINE), Image.LANCZOS)
    shapes, way = zones(), curve(ROUTE)
    draw = ImageDraw.Draw(field)
    for char, points in shapes.items():
        if char != "O":
            draw.polygon(big(points), fill=DARK)
    ring = shapes["O"]
    draw.polygon(big(ring), fill="#ffd9b8", outline=ORANGE, width=2 * FINE)  # a pale O, so the name can always be read

    under = Image.new("RGB", (WIDE, HIGH), DARK)
    floor_line(under, "Draw it on the map. Play it in Arma Reforger.", 604, "#ffffff")
    under = under.crop((0, FLOOR, WIDE, HIGH))
    frames, times = [], []
    for n in range(round(REST * FPS)):
        second = n / FPS
        if second > WALK[1] + 0.6 and n < round(REST * FPS) - 1:
            times[-1] += 1000 // FPS  # nothing moves any more
            continue
        image = field.copy()
        draw = ImageDraw.Draw(image)
        done = min(max((second - DRAW[0]) / (DRAW[1] - DRAW[0]), 0), 1) * len(ring)
        whole = int(done)
        if whole >= len(ring):
            draw.polygon(big(ring), fill=ORANGE, outline="#ffffff", width=3 * FINE)
            tip = ring[0]
        else:
            a, b = ring[whole], ring[(whole + 1) % len(ring)]
            part = smooth((done - whole) * 1.5)
            tip = (a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part)
            if second > DRAW[0]:
                draw.line(big([*ring[: whole + 1], tip]), fill=ORANGE, width=9 * FINE, joint="curve")
        for corner in ring[: whole + 1] if second > DRAW[0] else []:
            x, y = corner
            draw.rectangle([(x - 7) * FINE, (y - 7) * FINE, (x + 7) * FINE, (y + 7) * FINE], fill="#ffffff", outline="#000000", width=2 * FINE)
        gone = smooth((second - WALK[0]) / (WALK[1] - WALK[0]))
        if gone > 0:
            line = big(way[: max(2, round(gone * len(way)))])
            draw.line(line, fill="#ffffff", width=22 * FINE, joint="curve")
            draw.line(line, fill=BLUE, width=13 * FINE, joint="curve")
            if gone < 1:
                tip = (line[-1][0] / FINE, line[-1][1] / FINE)
                dot(draw, tip, 15, fill=BLUE, outline="#ffffff", width=5 * FINE)
        elif second > DRAW[1]:
            part = smooth((second - DRAW[1]) / (WALK[0] - DRAW[1]))
            tip = (tip[0] + (ROUTE[0][0] - tip[0]) * part, tip[1] + (ROUTE[0][1] - tip[1]) * part)
        marker(draw, ROUTE[0], second - WALK[0], enemy=False)
        marker(draw, ROUTE[-1], second - WALK[1], enemy=True)
        if second < WALK[1]:
            pointer(draw, *tip)
        small = image.resize((WIDE, HIGH), Image.LANCZOS)
        small.paste(under, (0, FLOOR))
        frames.append(small)
        times.append(1000 // FPS)
    save_film("armoze", frames, times, still=len(frames) - 2, quality=74)


if __name__ == "__main__":
    main()
