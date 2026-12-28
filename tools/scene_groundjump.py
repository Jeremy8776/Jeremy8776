"""Groundjump: someone says "Press every button." The droplet, which is the dot of the j, does exactly that."""
from common import INK, SIDE, WIDE
from droplet import droplet
from letters import fit, place, width
from svg import LAP, Scene, group, line, path, rect, words

YELLOW = "#facc15"
LOOP, HIGH, FLOOR, R = 10.0, 620, 450, 50
FIRST, HOP = 2.6, 0.36  # when it lands on the G, and the time from letter to letter
SINK = 26


def bubble(text: str, right: float, cls: str, hidden: bool = False) -> str:
    """The words, a white bubble round them, and its tail towards the droplet."""
    wide = width(text, 60, 800) + 80
    tail = path(f"M{right - 40} 92L{right + 30} 128L{right - 70} 136z", "#fff")
    return group(rect(right - wide, 36, wide, 106, "#fff", 34), tail, words(text, right - wide + 40, 110, 60, INK, 800),
                 cls=cls, more='opacity="0"' if hidden else "")


def main() -> None:
    scene = Scene(HIGH, YELLOW)
    scene.add(rect(0, FLOOR, WIDE, HIGH - FLOOR, INK))
    size = fit("Groundjump", WIDE - 2 * SIDE)
    letters, _ = place("Groundȷump", size)  # the j without its dot
    above, below, spots = [], [], []
    for i, letter in enumerate(letters):
        left, top, right, bottom = letter.box()
        spots.append((SIDE + (left + right) / 2, FLOOR + top - R * 0.8))
        above.append(group(path(letter.path(SIDE, FLOOR + LAP), INK), cls=f"k{i}"))
        if bottom > size * 0.1:  # only the j and the p really go below the line
            below.append(group(path(letter.path(SIDE, FLOOR), YELLOW), cls=f"k{i}"))
        press(scene, i)
    scene.defs.append(f'<clipPath id="a">{rect(0, 0, WIDE, FLOOR + LAP, "#000")}</clipPath><clipPath id="b">{rect(0, FLOOR, WIDE, 400, "#000")}</clipPath>')
    scene.add(group(*above, more='clip-path="url(#a)"'), group(*below, more='clip-path="url(#b)"'))

    home = (SIDE + letters[6].box()[2] - 0.095 * size, 208)  # above the stem of the j
    hop(scene, spots, home)
    end = FIRST + 10 * HOP + 0.25
    moods = [("listening", (-0.5, -0.4), 1.2, [(0, 2.1)]), ("working", (0.4, 0.5), 1.0, [(2.1, end)]), ("done", (0, 0), 1.0, [(end, LOOP)])]
    faces = []
    for mood, look, eyes, spans in moods:
        faces.append(group(droplet(mood, R, look, eyes), cls=mood, more="" if mood == "working" else 'opacity="0"'))
        scene.show(mood, LOOP, spans)
    still = f'transform="translate({home[0]:.0f} {home[1]:.0f})"'
    scene.add(group(group(group(*faces, cls="squash"), cls="gy"), cls="gx", more=still))

    scene.add(bubble("Press every button.", home[0] - 90, "ask"), bubble("Done.", home[0] - 90, "end", hidden=True))
    scene.show("ask", LOOP, [(0.5, end)])
    scene.show("end", LOOP, [(end + 0.1, LOOP - 0.4)])
    scene.add(line("Talk to your computer. It presses the buttons.", 572, "#fff", 50))
    scene.save("groundjump")


def press(scene: Scene, i: int) -> None:
    at, up, down = FIRST + i * HOP, "transform:translateY(0)", f"transform:translateY({SINK}px)"
    scene.move(f"k{i}", LOOP, [(0, up), (at - 0.03, up), (at + 0.04, down), (at + 0.1, down, "cubic-bezier(.3,1.8,.5,1)"), (at + 0.4, up), (LOOP, up)])


def hop(scene: Scene, spots: list, home: tuple[float, float]) -> None:
    """Sideways at an even speed, up and down like a ball. Two groups, because each has its own easing."""
    x0, y0 = home
    stay = lambda x: f"transform:translate({x:.0f}px,{y0:.0f}px)"
    lift = lambda y: f"transform:translateY({y - y0:.0f}px)"
    begin, back = FIRST - 0.55, FIRST + 9 * HOP
    across, height, squash = [(0, stay(x0)), (begin, stay(x0))], [(0, lift(y0)), (begin, lift(y0), "ease-out")], [(0, "transform:none"), (FIRST - 0.03, "transform:none")]
    height.append((begin + 0.2, lift(205), "ease-in"))
    for i, (x, y) in enumerate(spots):
        at = FIRST + i * HOP
        across.append((at, stay(x)))
        height += [(at, lift(y)), (at + 0.05, lift(y + SINK), "cubic-bezier(.2,.6,.4,1)"), (at + 0.2, lift(min(y - 45, 222)), "ease-in")]
        squash += [(at, "transform:none"), (at + 0.05, "transform:scale(1.18,.78)"), (at + 0.16, "transform:scale(.92,1.1)"), (at + 0.3, "transform:none")]
    across += [(back + 0.05, stay(spots[-1][0]), "ease-in-out"), (back + 0.6, stay(x0)), (LOOP, stay(x0))]
    height[-1] = (back + 0.3, lift(150), "ease-in-out")
    height += [(back + 0.6, lift(y0)), (LOOP, lift(y0))]
    squash.append((LOOP, "transform:none"))
    scene.move("gx", LOOP, across)
    scene.move("gy", LOOP, height)
    scene.move("squash", LOOP, squash)


if __name__ == "__main__":
    main()
