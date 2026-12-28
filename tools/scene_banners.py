"""Wide banners for the READMEs of the projects that are only a small tile on the profile, and one for the Craft launcher.

They go to `banners/`, not `assets/`: the profile itself does not show them. Copy them into each project's repo.
"""
import math

import scene_craft
from common import BANNERS, BLACK, INK, SIDE, WIDE
from letters import fit, width
from scene_tiles import cairn_key, car, press_stops, speech_mark
from svg import Scene, group, line, rect, words

ROOM = WIDE - 2 * SIDE


def rust_ui_live() -> None:
    """One line of code changes, Ctrl and S go down, and only then the middle of the name is a different button."""
    scene, loop, saves = Scene(620, "#f74c00"), 9.0, (2.0, 5.0, 8.0)
    scene.add(rect(0, 460, WIDE, 160, INK))
    box, gap, middle = 250, 30, 158
    size = (ROOM - box - 2 * gap) / (width("Rust", 1) + width("Live", 1))
    base, at = middle + size * 0.35, SIDE + width("Rust", size) + gap + box / 2
    scene.add(words("Rust", SIDE, base, size, "#fff", 900), words("Live", WIDE - SIDE, base, size, "#fff", 900, anchor="right"))
    label = lambda tall, ink, weight: words("UI", at, middle + tall * 0.35, tall, ink, weight, anchor="middle")
    looks = [("INK", 40, rect(at - 125, middle - 85, 250, 170, INK, 40) + label(130, "#fff", 800)),
             ("YELLOW", 0, rect(at - 125, middle - 85, 250, 170, "#facc15") + label(160, INK, 900)),
             ("SKY", 85, rect(at - 125, middle - 85, 250, 170, "#8fd3ff", 85) + label(130, INK, 900))]
    scene.add(rect(SIDE + 338, 300, ROOM - 338, 116, INK, 24))
    for i, (fill, radius, look) in enumerate(looks):
        hidden = ' opacity="0"' if i else ""
        scene.add(group(look, cls=f"l{i}", more=hidden))
        code = words("fill: ", SIDE + 372, 374, 44, "#8fa3ab", 600, "mono") + words(f"{fill}, radius: {radius}", SIDE + 372 + width("fill: ", 44, 600, "mono"), 374, 44, "#ffb38f", 600, "mono")
        scene.add(group(code, cls=f"c{i}", more=hidden))
        # The code is new 0.9 s before the save, and the button is new at the save.
        for name, early in ((f"l{i}", 0.0), (f"c{i}", 0.9)):
            start, end = saves[i - 1] - early, saves[i] - early
            scene.show(name, loop, [(start, end)] if i else [(0, end), (saves[2] - early, loop)])
    for x, wide, text in ((SIDE, 190, "Ctrl"), (SIDE + 208, 112, "S")):
        scene.add(rect(x, 314, wide, 116, "#8f2b00", 24))
        scene.add(group(rect(x, 296, wide, 116, "#fff", 24) + words(text, x + wide / 2, 376, 62, INK, 800, anchor="middle"), cls="cap"))
    scene.move("cap", loop, press_stops(saves, loop))
    scene.add(line("Edit the code. Save. The running app changes.", 560, "#fff"))
    scene.save("rust-ui-live", BANNERS)


def translater() -> None:
    """Chinese is heard on the left. While the voice crosses the name, the name changes colour, and English comes out."""
    dark, warm, purple, loop = "#18171c", "#ffb878", "#b99bff", 9.0
    scene = Scene(660, dark)
    size, base = fit("Translater", ROOM), 452
    pairs = [("你好", "Hello"), ("谢谢", "Thanks"), ("多少钱？", "How much?")]
    part = loop / len(pairs)
    scene.add(f'<g transform="translate(600 142) scale(2.3)">{speech_mark(dark, warm, purple)}</g>')
    for i, (heard, said) in enumerate(pairs):
        hidden, start = (' opacity="0"' if i else ""), i * part
        scene.add(words(heard, SIDE, 186, min(130, 390 / width(heard, 1, 700, "chinese")), warm, 700, "chinese", more=f'class="h{i}"{hidden}'))
        scene.add(words(said, WIDE - SIDE, 182, fit(said, 390, most=118), purple, 900, anchor="right", more=f'class="s{i}"{hidden}'))
        scene.show(f"h{i}", loop, [(start, start + part)])
        scene.show(f"s{i}", loop, [(start + 1.3, start + part)])
    scene.add(words("Translater", SIDE, base, size, warm, 900))
    scene.defs.append(f'<clipPath id="said"><rect class="cross" x="0" y="230" width="{WIDE}" height="290"/></clipPath>')
    scene.add(group(words("Translater", SIDE, base, size, purple, 900), more='clip-path="url(#said)"'))
    away, here = f"transform:translateX(-{WIDE}px)", "transform:translateX(0)"
    scene.move("cross", part, [(0, away), (0.45, away, "cubic-bezier(.6,0,.3,1)"), (1.3, here), (part - 0.01, here, "step-end"), (part, away)])
    for i in range(2):
        scene.show(f"w{i}", part, [(1.2 + i * 0.15, part - 0.3)])
    scene.add(rect(0, 512, WIDE, 148, purple), line("Chinese to English, with no internet.", 604, dark, 54))
    scene.save("translater", BANNERS)


def cairn(name: str = "cairn", more: int = 0) -> None:
    """The letters are keys. The dial of the icon turns, and its light runs out over the board.

    `more` rows of small keys go above the rest. The profile needs a taller picture than the repo of Cairn."""
    red, amber, plum, dim, loop = "#e8384f", "#ffb400", "#5b1230", "#86264c", 3.2
    edge = 49 if more else 40
    top = edge + 66 * more  # of the letters and the dial
    floor = top + 340 + edge
    scene = Scene(floor + 160, plum)
    dial, right = 340, WIDE - SIDE - 340
    board, hub = right - 14 - SIDE, (right + 56 * dial / 256, top + 200 * dial / 256)

    def key(name: str, x: float, y: float, w: float, h: float, r: float, char: str = "") -> None:
        scene.add(rect(x, y, w, h, dim, r, f'class="{name}"'))
        if char:
            scene.add(words(char, x + w / 2, y + h / 2 + 62, 184, "#fff", 900, anchor="middle"))
        on = 0.1 + math.dist((x + w / 2, y + h / 2), hub) / 830 * 1.7
        off = f"fill:{dim}"
        scene.move(name, loop, [(0, off), (on, off), (on + 0.12, f"fill:{amber}"), (on + 0.4, f"fill:{red}"), (on + 1.0, off), (loop, off)])

    small, big = (board - 10 * 12) / 11, (board - 4 * 14) / 5
    for row, y in enumerate((top, top + 286)):
        for col in range(11):
            key(f"k{row}x{col}", SIDE + col * (small + 12), y, small, 54, 12)
    over = (dial - 4 * 12) / 5  # the keys above the dial
    for row in range(more):
        for col in range(16):
            x = SIDE + col * (small + 12) if col < 11 else right + (col - 11) * (over + 12)
            key(f"m{row}x{col}", x, edge + 66 * row, small if col < 11 else over, 54, 12)
    for i, char in enumerate("Cairn"):
        key(f"c{i}", SIDE + i * (big + 14), top + 66, big, 208, 26, char)
    scene.add(f'<g transform="translate({right} {top}) scale({dial / 256:.4f})">{cairn_key(red, amber, plum)}</g>')
    scene.move("hand", loop, [(0, "transform:rotate(0)", "cubic-bezier(.5,0,.2,1)"), (loop, "transform:rotate(360deg)")])
    scene.add(rect(0, floor, WIDE, 160, red), line("Runs the Everest Max keyboard from the tray.", floor + 98, "#fff"))
    scene.save(name, BANNERS)


def parkmap() -> None:
    """The name is painted on the road, one letter to a bay. Amber: the permit zone is on. Blue: it is off."""
    blue, amber, loop = "#0a84ff", "#ffb020", 8.0
    scene, each = Scene(620, "#3a3d44"), ROOM / 8
    for i in range(9):
        scene.add(rect(SIDE + i * each - 4, 0, 8, 236, "#fff"))
    for i, char in enumerate("ParkMap"):
        scene.add(rect(SIDE + i * each + 4, 0, each - 8, 20, amber))
        scene.add(words(char, SIDE + (i + 0.5) * each, 172, 140, "#fff", 900, anchor="middle"))
    last = SIDE + 7.5 * each
    scene.add(rect(last - each / 2 + 4, 0, each - 8, 20, blue))
    scene.add(f'<circle cx="{last}" cy="128" r="50" fill="none" stroke="{blue}" stroke-width="13"/>', words("P", last, 149, 60, "#fff", 800, anchor="middle"))
    scene.add(*[rect(x, 430, 90, 9, "#fff", 0, 'opacity=".55"') for x in range(30, WIDE, 175)])
    at = lambda x, y, turn: f"transform:translate({x:.0f}px,{y}px) rotate({turn}deg) scale(1.45)"
    # It looks into three bays on the way, and turns into the blue one.
    stops = [(0, at(-130, 340, 0), "ease-out"), (1.1, at(200, 340, -8), "ease-in-out"), (2.1, at(470, 340, -8), "ease-in-out"), (3.1, at(740, 340, -8), "ease-in"),
             (4.0, at(last - 110, 326, -28)), (4.6, at(last - 16, 236, -72), "ease-out"), (5.2, at(last, 122, -90)), (7.2, at(last, 122, -90), "ease-in"), (loop, at(last, -160, -90))]
    scene.add(group(car(), cls="car", more='transform="translate(600 340) scale(1.45)"'))
    scene.move("car", loop, stops)
    scene.add(rect(0, 460, WIDE, 160, "#111214"), line("Who owns the road? When is the permit zone on?", 560, "#fff"))
    scene.save("parkmap", BANNERS)


def main() -> None:
    rust_ui_live()
    translater()
    cairn()
    cairn("cairn-tall", more=2)  # as tall as Reshell, which is beside it on the profile
    parkmap()
    scene_craft.main("Open source creative apps, in Rust.", BANNERS)


if __name__ == "__main__":
    main()
