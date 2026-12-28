"""The end of the film: the credits roll, then a way to say hello, then three links."""
from common import BLACK, BONE, INK, SIDE, WIDE
from letters import fit, place
from svg import LAP, Scene, group, line, path, rect, words

CREDITS = [
    ("Directed by", "Jeremy Walder-Willows"),
    ("Written in", "Rust, mostly"),
    ("Stunts", "The borrow checker"),
    ("Catering", "The kettle"),
    ("Filmed on location in", "London, indoors"),
    ("Produced as", "Just a hobby"),
]
STEP, SECONDS = 210, 2.3  # the height of one credit, and how long it takes to pass


def credits() -> None:
    high = 620
    scene = Scene(high, BLACK)
    roll = []
    for n in range(len(CREDITS) + 4):  # the first ones again at the end, so that the loop has no seam
        role, who = CREDITS[n % len(CREDITS)]
        y = n * STEP + 90
        roll.append(words(role, WIDE / 2, y, 46, "#8f8c86", 500, anchor="middle"))
        roll.append(words(who, WIDE / 2, y + 84, 88, BONE, 800, anchor="middle"))
    scene.add(group(*roll, cls="roll"))
    whole = len(CREDITS) * STEP
    scene.move("roll", len(CREDITS) * SECONDS, [(0, "transform:translateY(0)"), (len(CREDITS) * SECONDS, f"transform:translateY(-{whole}px)")])
    fade = '<linearGradient id="{0}" x2="0" y2="1"><stop offset="0" stop-opacity="{1}"/><stop offset="1" stop-opacity="{2}"/></linearGradient>'
    scene.defs += [fade.format("t", 1, 0), fade.format("b", 0, 1)]
    scene.add(rect(0, 0, WIDE, 110, "url(#t)"), rect(0, high - 110, WIDE, 110, "url(#b)"))
    scene.save("credits")


def hello() -> None:
    high, floor, loop = 560, 390, 5.0
    scene = Scene(high, BONE)
    scene.add(rect(0, floor, WIDE, high - floor, BLACK))
    size = fit("Say hello", WIDE - 2 * SIDE)
    letters, _ = place("Say hello", size)
    scene.defs.append(f'<clipPath id="a">{rect(0, 0, WIDE, floor + LAP, "#000")}</clipPath><clipPath id="b">{rect(0, floor, WIDE, 300, "#000")}</clipPath>')
    over, under = [], []
    for i, letter in enumerate(letters):
        if letter.char == " ":
            continue
        over.append(group(path(letter.path(SIDE, floor + LAP), BLACK), cls=f"w{i}"))
        if letter.char == "y":
            under.append(group(path(letter.path(SIDE, floor), BONE), cls=f"w{i}"))
        at, up, rest = 0.6 + i * 0.09, "transform:translateY(-62px)", "transform:translateY(0)"
        scene.move(f"w{i}", loop, [(0, rest), (at, rest, "ease-out"), (at + 0.2, up, "ease-in"), (at + 0.4, rest), (loop, rest)])
    scene.add(group(*over, more='clip-path="url(#a)"'), group(*under, more='clip-path="url(#b)"'))
    scene.add(line("Open to permanent roles, freelance and consulting.", 516, BONE, 46))
    scene.save("hello")


def links() -> None:
    """Three in a row, in colours from the scenes above."""
    for name, colour in (("Portfolio", "#ff6b4a"), ("LinkedIn", "#facc15"), ("Instagram", "#4ade94")):
        scene = Scene(200, colour, 400)
        size = fit("Instagram", 330)  # all three at the size of the longest
        scene.add(words(name, 200, 100 + size * 0.34, size, INK, 900, anchor="middle"))
        scene.save(f"link-{name.lower()}")


def main() -> None:
    credits()
    hello()
    links()


if __name__ == "__main__":
    main()
