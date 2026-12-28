"""The four smaller projects: two tiles in a row, each with one small joke that shows what the thing does."""
import math

from common import INK
from letters import fit, width
from svg import Scene, group, path, rect, words

WIDE, HIGH, FLOOR, SIDE = 600, 480, 318, 36


def tile(ground: str, floor: str, name: str, about: str, ink: str = "#fff", soft: str = "#fff") -> tuple[Scene, str]:
    """An empty tile, and its words. Add the words last, so that nothing can cover them."""
    scene = Scene(HIGH, ground, WIDE)
    under = rect(0, FLOOR, WIDE, HIGH - FLOOR, floor)
    size = fit(name, WIDE - 2 * SIDE, most=68)
    return scene, under + words(name, SIDE, 396, size, ink, 900) + words(about, SIDE, 450, 42, soft, 600)


def press_stops(saves: tuple, loop: float) -> list[tuple]:
    """A key that goes down at each of these seconds."""
    stops = [(0, "transform:translateY(0)")]
    for at in saves:
        stops += [(at - 0.12, "transform:translateY(0)"), (at, "transform:translateY(18px)"), (at + 0.12, "transform:translateY(0)")]
    return [*stops, (loop, "transform:translateY(0)")]


def rust_ui_live() -> None:
    """Ctrl and S go down, and the button on the right is a different one."""
    scene, text = tile("#f74c00", INK, "Rust UI Live", "Save. The app changes.")
    loop, saves = 6.0, (1.2, 3.2, 5.2)
    for x, wide, label in ((36, 176, "Ctrl"), (228, 112, "S")):
        scene.add(rect(x, 122, wide, 126, "#8f2b00", 24))
        cap = rect(x, 104, wide, 126, "#fff", 24) + words(label, x + wide / 2, 188, 62, INK, 800, anchor="middle")
        scene.add(group(cap, cls="cap"))
    scene.move("cap", loop, press_stops(saves, loop))
    looks = [rect(392, 122, 172, 92, INK, 46) + words("OK", 478, 186, 52, "#fff", 800, anchor="middle"),
             rect(392, 82, 172, 172, "#facc15", 0) + words("OK", 478, 196, 78, INK, 900, anchor="middle"),
             f'<circle cx="478" cy="168" r="98" fill="#8fd3ff"/>' + words("OK?", 478, 192, 72, INK, 900, anchor="middle")]
    for i, look in enumerate(looks):
        scene.add(group(look, cls=f"l{i}", more='opacity="0"' if i else ""))
    scene.show("l0", loop, [(0, saves[0]), (saves[2], loop)])
    scene.show("l1", loop, [(saves[0], saves[1])])
    scene.show("l2", loop, [(saves[1], saves[2])])
    scene.add(text)
    scene.save("rust-ui-live")


def speech_mark(dark: str, warm: str, purple: str) -> str:
    """The app's own mark (scripts/make-icons.py, on its grid of 100). The sound arcs have the classes w0 and w1."""
    def bubble(x0: float, y0: float, x1: float, y1: float, r: float, colour: str, tail: str) -> str:
        return rect(x0, y0, x1 - x0, y1 - y0, colour, r) + path(tail, colour)

    front = "M36 34L36 52L18 38z"
    waves = "".join(
        f'<path d="M{2 + r * math.cos(.768):.1f} {15 - r * math.sin(.768):.1f}A{r} {r} 0 0 1 {2 + r * math.cos(.768):.1f} {15 + r * math.sin(.768):.1f}" '
        f'fill="none" stroke="{dark}" stroke-width="5.5" stroke-linecap="round" class="w{i}"/>' for i, r in enumerate((13, 24)))
    return (bubble(-46, -42, 12, 8, 14, warm, "M-36 2L-36 24L-16 6z") + f'<circle cx="-27" cy="-22" r="6" fill="{dark}" class="voice"/>'
            + bubble(-19, -15, 51, 45, 19, dark, "M40 30L40 60L10 40z") + bubble(-14, -10, 46, 40, 14, purple, front)
            + f'<circle cx="2" cy="15" r="4.5" fill="{dark}"/>' + waves)


def translater() -> None:
    """A voice goes in, another language comes out."""
    dark, warm, purple, loop = "#18171c", "#ffb878", "#b99bff", 6.0
    scene, text = tile(dark, purple, "Translater", "Works with no internet.", dark, dark)
    mark = speech_mark(dark, warm, purple)
    scene.add(f'<g transform="translate(150 146) scale(2.45)">{mark}</g>')
    pairs = [("你好", "Hello"), ("谢谢", "Thanks")]
    half = loop / 2
    for i, (heard, said) in enumerate(pairs):
        start = i * half
        scene.add(words(heard, 316, 146, 104, warm, 700, "chinese", more=f'class="h{i}"' + (' opacity="0"' if i else "")))
        scene.add(words(said, 316, 256, fit(said, 246, most=92), purple, 900, more=f'class="s{i}"' + (' opacity="0"' if i else "")))
        scene.show(f"h{i}", loop, [(start + 0.1 * (i > 0), start + half)])
        scene.show(f"s{i}", loop, [(start + 0.9, start + half)])
    for i in range(2):
        on = 0.6 + i * 0.15
        scene.show(f"w{i}", half, [(on, half - 0.5)])
    scene.add(text)
    scene.save("translater")


def cairn_key(red: str, amber: str, plum: str) -> str:
    """The icon (assets/cairn.svg in its repo), 256 wide: a key with a dial in its corner. The hand has the class hand."""
    key = ("M0 36A36 36 0 0 1 36 0L220 0A36 36 0 0 1 256 36L256 220A36 36 0 0 1 220 256L148 256A20 20 0 0 1 128 236"
           "L128 200A72 72 0 0 0 56 128L36 128A36 36 0 0 1 0 92Z")
    hand = f'<path d="M56 200L84 172" stroke="{plum}" stroke-width="15" stroke-linecap="round" class="hand" style="transform-origin:56px 200px"/>'
    return f'{path(key, red)}<circle cx="56" cy="200" r="56" fill="{amber}"/>{hand}'


def cairn() -> None:
    """The dial of the icon (assets/cairn.svg) turns, and the light runs over the keys."""
    red, amber, plum, loop = "#e8384f", "#ffb400", "#5b1230", 3.2
    scene, text = tile(plum, red, "Cairn", "Runs my keyboard.")
    scene.add(f'<g transform="translate(324 40) scale(.94)">{cairn_key(red, amber, plum)}</g>')
    scene.move("hand", loop, [(0, "transform:rotate(0)", "cubic-bezier(.5,0,.2,1)"), (loop, "transform:rotate(360deg)")])
    for row in range(4):
        for col in range(4 if row < 2 else 5):
            x, y = 36 + col * 62 - (0 if col < 4 else 0), 40 + row * 62
            if x + 54 > 318:
                continue
            away = math.dist((x + 27, y + 27), (377, 228))
            name = f"k{row}{col}"
            scene.add(rect(x, y, 54, 54, "#86264c", 12, f'class="{name}"'))
            at = away / 330 * 1.3
            scene.move(name, loop, [(0, "fill:#86264c"), (at, "fill:#86264c"), (at + 0.12, f"fill:{amber}"), (at + 0.45, f"fill:{red}"), (at + 1.1, "fill:#86264c"), (loop, "fill:#86264c")])
    scene.add(text)
    scene.save("cairn")


def car() -> str:
    """Seen from above. It points to the right, and its middle is at 0, 0."""
    glass = "#14323f"
    return (rect(-62, -36, 124, 72, "#ff6b4a", 22) + rect(6, -28, 26, 56, glass, 8) + rect(-46, -26, 18, 52, glass, 7)
            + rect(52, -30, 10, 16, "#fff4c2", 4) + rect(52, 14, 10, 16, "#fff4c2", 4))


def parkmap() -> None:
    """Seen from above. An amber ring means that the permit zone is on, a blue one that it is off."""
    road, blue, amber, loop = "#3a3d44", "#0a84ff", "#ffb020", 7.0
    scene, text = tile(road, "#111214", "ParkMap", "Can I park here?")
    bays = [36, 168, 300, 432]
    for x in (*bays, 564):
        scene.add(rect(x - 3, 0, 6, 150, "#fff"))
    for i, x in enumerate(bays):
        colour = blue if i == 3 else amber
        scene.add(f'<circle cx="{x + 66}" cy="70" r="40" fill="none" stroke="{colour}" stroke-width="12"/>')
        scene.add(words("P", x + 66, 87, 48, "#fff", 800, anchor="middle"))
    scene.add(*[rect(x, 292, 60, 8, "#fff", 0, 'opacity=".55"') for x in range(20, 600, 110)])
    at = lambda x, y, turn: f"transform:translate({x}px,{y}px) rotate({turn}deg)"
    # It drives past, slows down at every amber bay, and turns into the blue one.
    stops = [(0, at(-90, 222, 0), "ease-out"), (1.0, at(100, 222, -8), "ease-in-out"), (1.9, at(234, 222, -8), "ease-in-out"), (2.8, at(366, 222, -8), "ease-in"),
             (3.5, at(452, 214, -30)), (4.1, at(494, 150, -75), "ease-out"), (4.7, at(498, 78, -90)), (6.4, at(498, 78, -90), "ease-in"), (7.0, at(498, -110, -90))]
    scene.add(group(car(), cls="car", more='transform="translate(498 78) rotate(-90)"'))
    scene.move("car", loop, stops)
    scene.add(text)
    scene.save("parkmap")


def main() -> None:
    rust_ui_live()
    translater()
    cairn()
    parkmap()


if __name__ == "__main__":
    main()
