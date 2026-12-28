"""Drawing in pixels, for the three scenes that need photographs or real art: an SVG in a README may not hold them.

Letters are drawn as polygons on a larger canvas and made smaller, so that their edges are smooth.
"""
from collections.abc import Iterable
from pathlib import Path

from PIL import Image, ImageDraw

from common import ASSETS, SIDE, WIDE
from letters import fit, place, polygons

FINE = 3


def mask(shapes: Iterable[list[tuple[float, float]]], size: tuple[int, int], fine: int = FINE) -> Image.Image:
    """White where the letters are. A shape that runs the other way round is a hole."""
    image = Image.new("L", (size[0] * fine, size[1] * fine), 0)
    draw = ImageDraw.Draw(image)
    for shape in sorted(shapes, key=lambda s: _area(s) < 0):
        if len(shape) > 2:
            draw.polygon([(x * fine, y * fine) for x, y in shape], fill=255 if _area(shape) > 0 else 0)
    return image.resize(size, Image.BOX)


def _area(shape: list[tuple[float, float]]) -> float:
    """Above 0 for an outline and below 0 for a hole, as Figtree draws them with y going down."""
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(shape, [*shape[1:], shape[0]]))


def outlines(text: str, x: float, y: float, size: float, weight: int = 900, anchor: str = "left") -> list[list[tuple[float, float]]]:
    letters, wide = place(text, size, weight)
    x -= wide if anchor == "right" else wide / 2 if anchor == "middle" else 0
    return [[(px + x, py + y) for px, py in shape] for letter in letters for shape in polygons(letter)]


def write(image: Image.Image, text: str, x: float, y: float, size: float, fill: str, weight: int = 600, anchor: str = "left") -> None:
    image.paste(fill, (0, 0), mask(outlines(text, x, y, size, weight, anchor), image.size))


def floor_line(image: Image.Image, text: str, y: float, fill: str, most: float = 50) -> None:
    write(image, text, SIDE, y, fit(text, WIDE - 2 * SIDE, 600, most), fill)


def save_film(name: str, frames: list[Image.Image], times: list[int], still: int, quality: int = 80, folder: Path = ASSETS) -> None:
    """`times` are milliseconds. Frame number `still` is also saved alone, for people who want less motion."""
    folder.mkdir(exist_ok=True)
    to = folder / f"{name}.webp"
    frames[0].save(to, save_all=True, append_images=frames[1:], duration=times, loop=0, quality=quality, method=4, kmin=0, kmax=0)
    frames[still].save(folder / f"{name}-still.webp", quality=88, method=6)
    print(f"{to.name}: {len(frames)} frames, {sum(times) / 1000:.1f} s, {to.stat().st_size / 1e6:.2f} MB")
