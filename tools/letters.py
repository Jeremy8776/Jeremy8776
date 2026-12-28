"""Words as outlines. An SVG in a README may not load a font, so its words must be shapes.

HarfBuzz places the letters (with kerning), and gives their outlines at any weight.
"""
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

MINE, SYSTEM = Path.home() / "AppData/Local/Microsoft/Windows/Fonts", Path("C:/Windows/Fonts")
FONTS = {
    "figtree": MINE / "Figtree-VariableFont_wght.ttf",  # free, from Google Fonts
    "mono": SYSTEM / "CascadiaMono.ttf",  # free, comes with Windows
    "chinese": SYSTEM / "msyhbd.ttc",
}


@dataclass(frozen=True)
class Letter:
    """One placed letter: its outline is in the units of the picture, with y going down."""

    char: str
    x: float  # where it starts
    wide: float
    outline: tuple  # fontTools pen calls

    def path(self, dx: float = 0, dy: float = 0) -> str:
        pen = SVGPathPen(None, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        _replay(self.outline, TransformPen(pen, (1, 0, 0, 1, dx, dy)))
        return pen.getCommands()

    def box(self) -> tuple[float, float, float, float]:
        from fontTools.pens.boundsPen import BoundsPen

        pen = BoundsPen(None)
        _replay(self.outline, pen)
        return pen.bounds or (self.x, 0, self.x, 0)


def _replay(calls: tuple, pen) -> None:
    for name, points in calls:
        getattr(pen, name)(*points)


@cache
def _face(font: str) -> hb.Face:
    return hb.Face(hb.Blob.from_file_path(str(FONTS[font])))


@cache
def place(words: str, size: float, weight: int = 900, font: str = "figtree") -> tuple[tuple[Letter, ...], float]:
    """The letters of one line that starts at (0, 0) on its baseline, and how wide the line is."""
    face = _face(font)
    shaper = hb.Font(face)
    shaper.set_variations({"wght": weight})
    text = hb.Buffer()
    text.add_str(words)
    text.guess_segment_properties()
    hb.shape(shaper, text, {"liga": False, "calt": False})
    scale, at, found = size / face.upem, 0.0, []
    for info, spot in zip(text.glyph_infos, text.glyph_positions):
        raw = RecordingPen()
        shaper.draw_glyph_with_pen(info.codepoint, raw)
        moved = RecordingPen()
        _replay(tuple(raw.value), TransformPen(moved, (scale, 0, 0, -scale, (at + spot.x_offset) * scale, 0)))
        found.append(Letter(words[info.cluster], at * scale, spot.x_advance * scale, tuple(moved.value)))
        at += spot.x_advance
    return tuple(found), at * scale


def width(words: str, size: float, weight: int = 900, font: str = "figtree") -> float:
    return place(words, size, weight, font)[1]


def fit(words: str, wide: float, weight: int = 900, most: float = 1e9) -> float:
    """The size at which the words are this wide, but not larger than `most`."""
    return min(1000 * wide / width(words, 1000, weight), most)


def polygons(letter: Letter, steps: int = 14) -> list[list[tuple[float, float]]]:
    """The outline as straight lines, for drawing in pixels."""
    shapes: list[list[tuple[float, float]]] = []
    for name, points in letter.outline:
        if name == "moveTo":
            shapes.append([points[0]])
        elif name == "lineTo":
            shapes[-1].append(points[0])
        elif name in ("qCurveTo", "curveTo"):
            for part in _simple(name, points, shapes[-1][-1]):
                shapes[-1] += [_bend(part, i / steps) for i in range(1, steps + 1)]
    return shapes


def _simple(name: str, points: tuple, start: tuple) -> list[list[tuple]]:
    if name == "curveTo":
        return [[start, *points]]
    parts, controls = [], list(points[:-1])
    for i, control in enumerate(controls):
        last = i == len(controls) - 1
        end = points[-1] if last else tuple((a + b) / 2 for a, b in zip(control, controls[i + 1]))
        parts.append([start, control, end])
        start = end
    return parts


def _bend(points: list[tuple], t: float) -> tuple[float, float]:
    while len(points) > 1:
        points = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(points, points[1:])]
    return points[0]
