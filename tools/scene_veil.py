"""Veil: the name is a call. The green ring goes to whoever speaks. Then the picture is wiped to what
anyone outside the call gets, which is noise, and back again."""
import random

from common import BLACK, SIDE, WIDE
from letters import place
from svg import Scene, group, line, path, rect, words

LOOP, HIGH, FLOOR = 11.0, 620, 440
TOP, TALL, GAP, SIDES = 36, 368, 16, 36
EACH = (WIDE - 2 * SIDES - 3 * GAP) / 4
TALK = [(0, 0.0, 1.5), (2, 1.5, 2.6), (1, 2.6, 3.3), (3, 3.3, 4.8), (0, 4.8, 5.6), (1, 5.6, 6.3), (2, 9.6, 11.0)]
WIPE, BACK = (6.3, 7.1), (8.9, 9.6)  # when the noise comes and goes
CELL = 23


def tile(i: int) -> float:
    return SIDES + i * (EACH + GAP)


def noise(seed: int) -> str:
    """One frame of noise over all four tiles. Cells of one grey are one shape, to keep the file small."""
    dice, shades = random.Random(seed), ["#101014", "#3b3a44", "#6b6a77", "#a9a8b3"]
    found = {shade: "" for shade in shades}
    for i in range(4):
        for row in range(16):
            for col in range(12):
                shade = dice.choices([None, *shades], [3, 3, 3, 2, 1])[0]
                if shade:
                    found[shade] += f"M{tile(i) + col * EACH / 12:.0f} {TOP + row * CELL}h{EACH / 12 + .6:.1f}v{CELL}h-{EACH / 12 + .6:.1f}z"
    return "".join(path(d, shade) for shade, d in found.items())


def main() -> None:
    scene = Scene(HIGH, "#17161b")
    scene.add(rect(0, FLOOR, WIDE, HIGH - FLOOR, BLACK))
    for i, char in enumerate("Veil"):
        (letter,), wide = place(char, 330)
        x, middle = tile(i), tile(i) + EACH / 2
        scene.add(rect(x, TOP, EACH, TALL, "#2a2930", 24))
        shape = path(letter.path(middle - wide / 2, TOP + 300), "#fff")
        scene.add(group(shape, cls=f"p{i}", more=f'style="transform-origin:{middle:.0f}px {TOP + 300}px"'))
        ring = rect(x + 4, TOP + 4, EACH - 8, TALL - 8, "none", 20, f'stroke="#4ade94" stroke-width="9" class="r{i}"')
        scene.add(ring if i == 0 else ring.replace("/>", ' opacity="0"/>'))
        spans = [(a, b) for who, a, b in TALK if who == i]
        scene.show(f"r{i}", LOOP, spans)
        speak(scene, i, spans)

    scene.defs.append(f'<clipPath id="out"><rect class="wipe" x="0" y="0" width="{WIDE}" height="{FLOOR}" transform="translate({WIDE} 0)"/></clipPath>')
    scene.defs.append('<clipPath id="tiles">' + "".join(rect(tile(i), TOP, EACH, TALL, "#000", 24) for i in range(4)) + "</clipPath>")
    frames = [group(noise(n), cls=f"n{n}", more='opacity="0"' if n else "") for n in range(3)]
    covers = "".join(rect(tile(i), TOP, EACH, TALL, "#1d1c22") for i in range(4))
    scene.add(group(group(covers, *frames, more='clip-path="url(#tiles)"'), more='clip-path="url(#out)"'))
    for n in range(3):
        scene.move(f"n{n}", 0.36, [(0, f"opacity:{int(n == 0)}"), (0.12, f"opacity:{int(n == 1)}"), (0.24, f"opacity:{int(n == 2)}"),
                                   (0.36, f"opacity:{int(n == 0)}")], ease="step-end")
    slide = "cubic-bezier(.7,0,.2,1)"
    away, here = f"transform:translateX({WIDE}px)", "transform:translateX(0)"
    stops = [(0, away), (WIPE[0], away, slide), (WIPE[1], here), (BACK[0], here, slide), (BACK[1], away), (LOOP, away)]
    scene.move("wipe", LOOP, stops)
    scene.add(group(rect(0, 0, 10, FLOOR, "#4ade94"), cls="wipe", more=f'transform="translate({WIDE} 0)"'))

    turn, end = sum(WIPE) / 2, sum(BACK) / 2
    scene.add(words("What you see", SIDE, 518, 60, "#fff", 800, more='class="you"'))
    scene.add(words("What everyone else sees", SIDE, 518, 60, "#a9a8b3", 800, more='class="they" opacity="0"'))
    scene.show("you", LOOP, [(0, turn), (end, LOOP)])
    scene.show("they", LOOP, [(turn, end)])
    scene.add(line("Private video calls. Early, no independent audit yet.", 582, "#a9a8b3", 44))
    scene.save("veil")


def speak(scene: Scene, i: int, spans: list[tuple[float, float]]) -> None:
    """The letter stretches while it talks, in uneven steps so that it looks like speech."""
    dice, stops = random.Random(i + 3), [(0.0, "transform:scaleY(1)")]
    for start, end in spans:
        at = start + 0.08
        stops.append((start + 0.01, "transform:scaleY(1)"))
        while at < end - 0.12:
            stops.append((at, f"transform:scaleY({dice.uniform(0.9, 1.1):.2f})"))
            at += dice.uniform(0.1, 0.17)
        stops.append((end, "transform:scaleY(1)"))
    scene.move(f"p{i}", LOOP, [*[s for s in stops if s[0] < LOOP], (LOOP, "transform:scaleY(1)")], ease="ease-in-out")


if __name__ == "__main__":
    main()
