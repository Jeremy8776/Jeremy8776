"""Builds one animated SVG that works as a picture in a README.

GitHub shows an SVG as an <img>: no scripts, no fonts, no other files. CSS animation does play.
All movement sits inside `prefers-reduced-motion: no-preference`, so the shapes as written, without
any animation, must already be a good still picture.
"""
from pathlib import Path

from common import ASSETS, SIDE, SMALLEST, WIDE
from letters import fit, place


LAP = 1.5  # names go this far into the floor. Without it a thin line of the background shows between the two


def path(d: str, fill: str, more: str = "") -> str:
    return f'<path d="{d}" fill="{fill}"{" " + more if more else ""}/>'


def rect(x: float, y: float, w: float, h: float, fill: str, r: float = 0, more: str = "") -> str:
    round_ = f' rx="{r:g}"' if r else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"{round_} fill="{fill}"{" " + more if more else ""}/>'


def words(text: str, x: float, y: float, size: float, fill: str, weight: int = 600, font: str = "figtree",
          anchor: str = "left", more: str = "") -> str:
    """One line on the baseline y, as a single shape."""
    assert size >= SMALLEST, f"{text!r} is too small for a phone: {size:.0f}"
    letters, wide = place(text, size, weight, font)
    x -= {"left": 0, "middle": wide / 2, "right": wide}[anchor]
    return path("".join(letter.path(x, y) for letter in letters), fill, more)


def line(text: str, y: float, fill: str, most: float = 50, wide: float = WIDE - 2 * SIDE, weight: int = 600) -> str:
    """The sentence on the floor of a scene: as large as fits, and never larger than its neighbours."""
    return words(text, SIDE, y, fit(text, wide, weight, most), fill, weight)


def group(*inside: str, cls: str = "", more: str = "") -> str:
    name = f' class="{cls}"' if cls else ""
    return f"<g{name}{' ' + more if more else ''}>{''.join(inside)}</g>"


class Scene:
    def __init__(self, high: int, ground: str, wide: int = WIDE):
        self.wide, self.high = wide, high
        self.body: list[str] = [rect(0, 0, wide, high, ground)]
        self.defs: list[str] = []
        self.rules: list[str] = []
        self.moves = 0

    def add(self, *shapes: str) -> None:
        self.body += shapes

    def move(self, cls: str, seconds: float, stops: list[tuple], ease: str = "linear", more: str = "") -> None:
        """Animates a class for ever. A stop is (second, css) or (second, css, easing to the next stop)."""
        self.moves += 1
        name = f"m{self.moves}"
        frames = []
        for at, css, *own in stops:
            timing = f";animation-timing-function:{own[0]}" if own else ""
            frames.append(f"{100 * at / seconds:.2f}".rstrip("0").rstrip(".") + f"%{{{css}{timing}}}")
        self.rules.append(f"@keyframes {name}{{{''.join(frames)}}}")
        self.rules.append(f".{cls}{{animation:{name} {seconds:g}s {ease} infinite;{more}}}")

    def show(self, cls: str, seconds: float, spans: list[tuple[float, float]]) -> None:
        """Visible only during these spans. No fade: it is there or it is not."""
        stops = [(0, "opacity:0")]
        for start, end in spans:
            stops = [s for s in stops if s[0] < start or start > 0]
            stops.append((start, "opacity:1"))
            if end < seconds:
                stops.append((end, "opacity:0"))
        self.move(cls, seconds, [*stops, (seconds, stops[-1][1])], ease="step-end")

    def save(self, name: str, folder: Path = ASSETS) -> None:
        style = f"<style>@media (prefers-reduced-motion:no-preference){{{''.join(self.rules)}}}</style>" if self.rules else ""
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        to = folder / f"{name}.svg"
        folder.mkdir(exist_ok=True)
        to.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.wide} {self.high}" width="{self.wide}" '
            f'height="{self.high}">{style}{defs}{"".join(self.body)}</svg>\n', encoding="utf-8")
        print(f"{to.name}: {to.stat().st_size / 1000:.0f} KB")
