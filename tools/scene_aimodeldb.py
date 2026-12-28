"""AI Model DB: an endless list runs past, stops, and the row in the middle opens into the name."""
from common import BLACK, SIDE, WIDE
from letters import fit
from svg import Scene, group, line, path, rect, words

LOOP, HIGH, FLOOR = 8.0, 640, 500
ROW, PURPLE = 84, "#8b5cf6"
MIDDLE, OPEN = 250, 244  # the middle of the list, and how high the open row is
# Real entries, with the licence that each one states.
ROWS = [
    ("Qwen/Qwen3-8B", "Apache-2.0"), ("microsoft/playwright-mcp", "MCP server"), ("deepseek-ai/DeepSeek-R1", "MIT"),
    ("anthropics/skills/pdf", "Skill"), ("openai/whisper-large-v3", "Apache-2.0"), ("microsoft/phi-4", "MIT"),
    ("FLUX.1-schnell", "Apache-2.0"), ("github/github-mcp-server", "MCP server"), ("google/gemma-3-27b-it", "Gemma"),
    ("skills/frontend-design", "Skill"), ("mistralai/Mistral-7B-v0.1", "Apache-2.0"),
]
STOP, GROWN, CLOSE, START = 2.3, 2.75, 7.1, 7.5  # seconds
ICON = ("M128 160h256M128 256h192M128 352h128", "M336 352a48 48 0 1 0 96 0a48 48 0 1 0-96 0")  # public/icon-static.svg


def rows(times: int) -> str:
    shapes = []
    for n in range(times * len(ROWS)):
        y = n * ROW
        shapes.append(rect(28, y + 5, WIDE - 56, ROW - 10, "#0d0d0f", 16, 'stroke="#2a2a30" stroke-width="2"'))
        shapes.append(f'<use href="#r{n % len(ROWS)}" y="{y}"/>')
    return "".join(shapes)


def main() -> None:
    scene = Scene(HIGH, BLACK)
    for i, (name, kind) in enumerate(ROWS):
        scene.defs.append(group(words(name, SIDE, 57, 43, "#ececf1", 600),
                                words(kind, WIDE - SIDE, 57, 43, "#8d8d99", 500, anchor="right"), more=f'id="r{i}"'))
    scene.defs.append(f'<g id="list">{rows(3)}</g>')
    period, top = len(ROWS) * ROW, MIDDLE - ROW / 2 - 4 * ROW  # the fifth row rests in the middle
    push = (OPEN - ROW) / 2
    halves = (("up", 0, MIDDLE - ROW / 2, -push), ("down", MIDDLE - ROW / 2, FLOOR, push))
    for name, start, end, shift in halves:
        # The list twice: the half above the middle is pushed up when the row opens, the other half down.
        far = 900
        box = rect(0, start - (far if name == "up" else 0), WIDE, end - start + far, "#000")
        scene.defs.append(f'<clipPath id="{name}c">{box}</clipPath>')
        run = group('<use href="#list"/>', cls="run", more=f'transform="translate(0 {top - period:g})"')
        scene.add(group(group(run, more=f'clip-path="url(#{name}c)"'), cls=name, more=f'transform="translate(0 {shift:g})"'))
        rest, open_ = "transform:translateY(0)", f"transform:translateY({shift:g}px)"
        spring = "cubic-bezier(.2,1.5,.4,1)"
        scene.move(name, LOOP, [(0, rest), (STOP, rest, spring), (GROWN, open_), (CLOSE, open_, "ease-in"), (START, rest), (LOOP, rest)])
    # The list starts to run at the end of the loop, and goes on at its beginning.
    y = lambda part: f"transform:translateY({top - period * part:g}px)"
    scene.move("run", LOOP, [(0, y(0.12), "cubic-bezier(.12,.55,.25,1)"), (STOP - 0.1, y(1)), (START, y(1)), (START + .001, y(0), "ease-in"), (LOOP, y(0.12))])

    size = fit("AI Model DB", 760)
    at = MIDDLE - OPEN / 2
    mark = group(rect(0, 0, 512, 512, "#0a0a0b", 96),
                 path(ICON[0], "none", f'stroke="{PURPLE}" stroke-width="32" stroke-linecap="round"'), path(ICON[1], PURPLE),
                 more=f'transform="translate(68 {MIDDLE - 82}) scale(.32)"')
    name = words("AI Model DB", 272, MIDDLE + size * 0.35, size, "#0a0a0b", 900)
    bar = rect(28, at, WIDE - 56, OPEN, PURPLE, 30)
    scene.add(group(bar, mark, name, cls="bar", more=f'style="transform-origin:600px {MIDDLE}px"'))
    shut, open_ = f"transform:scaleY({ROW / OPEN:.2f});opacity:0", "transform:scaleY(1);opacity:1"
    scene.move("bar", LOOP, [(0, shut), (STOP - 0.02, shut), (STOP, shut.replace("opacity:0", "opacity:1"), "cubic-bezier(.2,1.5,.4,1)"), (GROWN, open_), (CLOSE, open_, "ease-in"),
                             (START, shut.replace("opacity:0", "opacity:1")), (START + 0.02, shut), (LOOP, shut)])
    scene.add(rect(0, FLOOR, WIDE, HIGH - FLOOR, PURPLE))
    scene.add(line("AI models, MCP servers and skills, in one list.", 588, "#0a0a0b", 50))
    scene.save("aimodeldb")


if __name__ == "__main__":
    main()
