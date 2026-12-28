"""Reshell: one line of a text file is edited at the top, and the desktop under it follows at every save."""
from common import SIDE, WIDE
from letters import fit, place, width
from svg import LAP, Scene, group, line, path, rect, words

CREAM, NAVY, SKY, BLUE, CORAL = "#f3efe7", "#1d2140", "#8fd3ff", "#2149e8", "#ff6b4a"
LOOP, HIGH, FLOOR, STRIP, TYPE = 13.0, 730, 570, 130, 74
MOVED, SQUARE, PAINTED = (2.1, 11.0), (5.0, 10.65), (8.0, 10.3)  # when each change is saved, and undone
KEY, VALUE = "#ffffff", "#ffd27a"
APPS = [("L", "#45b36b"), ("H", "#8446b4"), ("W", "#43a5b8")]  # the buttons in the dock skin's own picture
SPRING = "cubic-bezier(.3,1.4,.5,1)"


def edits() -> list[tuple[float, str, str]]:
    """What the line says from each moment on: (second, key, value)."""
    found = [(0.0, "place = ", '"top"')]

    def change(start: float, key: str, old: str, new: str) -> None:
        steps = [old[:n] for n in range(len(old), 0, -1)] + [new[:n] for n in range(1, len(new) + 1)]
        for i, value in enumerate(steps):
            found.append((start + i * 0.07, key, value))

    change(0.9, "place = ", '"top"', '"right"')
    found.append((3.5, "radius = ", "30"))
    change(4.4, "radius = ", "30", "0")
    found.append((6.3, "paper = ", '"navy"'))
    change(7.0, "paper = ", '"navy"', '"coral"')
    for i, at in enumerate((PAINTED[1], SQUARE[1], MOVED[1])):
        found.append((at - 0.05, "Ctrl+Z " * (i + 1), ""))
    found.append((11.9, "place = ", '"top"'))
    return found


def file_line(scene: Scene) -> None:
    states = edits()
    for i, (at, key, value) in enumerate(states):
        end = states[i + 1][0] if i + 1 < len(states) else LOOP
        x = SIDE + width(key, TYPE, 600, "mono")
        shapes = [words(key.rstrip(), SIDE, 92, TYPE, KEY, 600, "mono")]
        if value:
            shapes.append(words(value, x, 92, TYPE, VALUE, 600, "mono"))
        x += width(value, TYPE, 600, "mono") if value else 0
        shapes.append(rect(x + 4, 30, 8, 76, CORAL))
        scene.add(group(*shapes, cls=f"e{i}", more='opacity="0"' if i else ""))
        scene.show(f"e{i}", LOOP, [(at, end)])


def icon(x: float, y: float, size: float) -> str:
    """crates/reshell/icon/reshell.svg, as it is in the repo."""
    return (f'<g transform="translate({x} {y}) scale({size / 256})"><rect width="256" height="256" rx="58" fill="{SKY}" class="round58"/>'
            f'<path d="M57.95 218.85A106 106 0 0 1 207.85 68.95Z" fill="{BLUE}"/><path d="M104.62 172.18A73 73 0 0 0 207.85 68.95Z" fill="{NAVY}"/>'
            f'<path d="M104.62 172.18A42 42 0 0 1 164.01 112.79Z" fill="{CORAL}"/></g>')


def dock(x: float, y: float, upright: bool) -> str:
    """Four buttons on a panel, lying or standing."""
    long, thick, each = 420, 110, 78
    step = 98
    spots = [(x + 16, y + 24 + i * step) if upright else (x + 24 + i * step, y + 16) for i in range(4)]
    panel = rect(x, y, thick if upright else long, long if upright else thick, NAVY, 34, 'class="paint"')
    buttons = [icon(*spots[0], each)]
    for (char, colour), (bx, by) in zip(APPS, spots[1:]):
        buttons.append(rect(bx, by, each, each, colour, 20, 'class="round20"'))
        buttons.append(words(char, bx + each / 2, by + 57, 52, "#fff", 700, anchor="middle"))
    return panel + "".join(buttons)


def main() -> None:
    scene = Scene(HIGH, CREAM)
    scene.add(rect(0, FLOOR, WIDE, HIGH - FLOOR, NAVY))
    size = fit("Reshell", 890)
    letters, _ = place("Reshell", size)
    scene.defs.append(f'<clipPath id="up">{rect(0, 0, WIDE, FLOOR + LAP, "#000")}</clipPath>')
    scene.add(group(path("".join(one.path(SIDE - 8, FLOOR + LAP) for one in letters), NAVY), more='clip-path="url(#up)"'))

    scene.add(group(dock(SIDE, 160, False), cls="lying"))
    scene.add(group(dock(1030, 142, True), cls="standing", more='transform="translate(220 0)"'))
    clock = rect(840, 160, 300, 110, NAVY, 34, 'class="paint"') + words("10:24", 990, 240, 72, "#fff", 700, anchor="middle", more='class="ink"')
    scene.add(group(clock, cls="clock"))

    def between(cls: str, when: tuple[float, float], before: str, after: str, quick: float = 0.5) -> None:
        a, b = when
        scene.move(cls, LOOP, [(0, before), (a, before, SPRING), (a + quick, after), (b, after, SPRING), (b + quick, before), (LOOP, before)])

    between("lying", MOVED, "transform:translateY(0)", "transform:translateY(-300px)")
    between("standing", MOVED, "transform:translateX(220px)", "transform:translateX(0)")
    between("clock", MOVED, "transform:translateX(0)", "transform:translateX(-780px)")
    # Two changes on one shape must be one rule, or the second would replace the first.
    for r in (20, 34, 58):
        scene.rules.append(f"@keyframes r{r}{{0%,{pc(SQUARE[0])}%{{rx:{r}px}}{pc(SQUARE[0] + .3)}%,{pc(SQUARE[1])}%{{rx:0px}}{pc(SQUARE[1] + .3)}%,to{{rx:{r}px}}}}"
                           f".round{r}{{animation:r{r} {LOOP}s linear infinite}}")
    scene.rules.append(f"@keyframes pt{{0%,{pc(PAINTED[0])}%{{fill:{NAVY}}}{pc(PAINTED[0] + .2)}%,{pc(PAINTED[1])}%{{fill:{CORAL}}}{pc(PAINTED[1] + .2)}%,to{{fill:{NAVY}}}}}"
                       f".paint{{animation:r34 {LOOP}s linear infinite,pt {LOOP}s linear infinite}}")
    scene.add(rect(0, 0, WIDE, STRIP, BLUE))
    file_line(scene)
    scene.add(line("A Windows 11 desktop made of text files.", 672, "#fff", 50))
    scene.save("reshell")


def pc(second: float) -> str:
    return f"{100 * second / LOOP:.2f}"


if __name__ == "__main__":
    main()
