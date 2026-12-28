"""The made-up terrain under the ARMOZE scene: grey relief, dotted woods, a river and roads.

The same idea as `docs/art/terrain.js` in the ARMOZE repo. No real or game map is used, and the same seeds always
give the same land.
"""
import numpy as np
from PIL import Image, ImageDraw

RIVER = [(-20, 452), (170, 424), (330, 446), (520, 372), (700, 398), (880, 340), (1040, 356), (1220, 300)]
ROADS = [[(150, -20), (128, 130), (176, 280), (120, 400), (150, 640)],
         [(1220, 60), (1010, 150), (930, 300), (985, 420), (950, 640)],
         [(-20, 300), (240, 306), (480, 268), (700, 292), (960, 262), (1220, 214)]]


def _noise(x: np.ndarray, y: np.ndarray, seed: int) -> np.ndarray:
    """Smooth random hills between -0 and 1, one per whole step of x and y."""
    grid = np.random.default_rng(seed).random((int(y.max()) + 3, int(x.max()) + 3))
    x0, y0 = x.astype(int), y.astype(int)
    u, v = (t * t * t * (t * (t * 6 - 15) + 10) for t in (x - x0, y - y0))
    top = grid[y0, x0] * (1 - u) + grid[y0, x0 + 1] * u
    low = grid[y0 + 1, x0] * (1 - u) + grid[y0 + 1, x0 + 1] * u
    return top * (1 - v) + low * v


def _layers(x: np.ndarray, y: np.ndarray, seed: int, count: int) -> np.ndarray:
    return sum(_noise(x * 2 ** i, y * 2 ** i, seed + i) / 2 ** (i + 1) for i in range(count))


def _path(points: list[tuple[float, float]], fine: int, steps: int = 30) -> list[tuple[float, float]]:
    """A soft line through all points (Catmull-Rom)."""
    ends, found = [points[0], *points, points[-1]], []
    for p, q, r, s in zip(ends, ends[1:], ends[2:], ends[3:]):
        for i in range(steps):
            t = i / steps
            found.append(tuple(fine * 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                             + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p, q, r, s)))
    return found


def terrain(wide: int, high: int, fine: int) -> Image.Image:
    """The land, `fine` times larger than the scene it is for."""
    y, x = np.mgrid[0:high * fine, 0:wide * fine] / fine
    height = _layers(x / 190, y / 190, 7, 6) * 150
    east, south = np.diff(height, axis=1, append=height[:, -1:]), np.diff(height, axis=0, append=height[-1:])
    light = np.clip(236 + (east + south) * 62 * fine, 150, 255).astype(np.uint8)
    land = Image.fromarray(np.stack([light] * 3, axis=2))
    draw = ImageDraw.Draw(land)

    step, dice = 5, np.random.default_rng(90)
    rows, columns = np.mgrid[0:high // step, 0:wide // step]
    dots_x, dots_y = (columns + dice.random(columns.shape)) * step, (rows + dice.random(rows.shape)) * step
    woods = _layers(dots_x / 230, dots_y / 230, 40, 4) > 0.53
    for a, b in zip(dots_x[woods] * fine, dots_y[woods] * fine):
        draw.rectangle([a, b, a + 2 * fine, b + 2 * fine], fill="#8fb58f")

    for points, edge, inside, size in [(RIVER, "#8fa9b8", "#c9dbe5", 15), *((road, "#8b8b8b", "#ffffff", 9) for road in ROADS)]:
        line = _path(points, fine)
        draw.line(line, fill=edge, width=(size + 4) * fine, joint="curve")
        draw.line(line, fill=inside, width=size * fine, joint="curve")
    return land
