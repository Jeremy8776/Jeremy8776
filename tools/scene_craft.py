"""Craft apps: the page fills with one app after another. The word "Craft" stays, and all else changes.

The animals are the apps' own icons, taken from each app's repo (MIT or Apache-2.0). They sit on one flat colour,
so the icon's ground can run on over the whole scene. The ArtCraft logo has its own terms and is not used.
"""
from pathlib import Path

from PIL import Image

from common import ASSETS, INK, RAW, SIDE, WIDE, out, source
from letters import fit
from pixels import floor_line, mask, outlines, save_film, write

HIGH, FLOOR = 640, 500
APPS = ["Photo", "Light", "Vector", "Film", "Fig", "Effect", "Design", "Ani"]
SIZE = 214
HOLD, STEPS, STEP = 1050, 7, 45  # milliseconds of rest, and the frames of one change
TALL = 640  # how large the icon is. Its lower edge, with the round corners, is under the floor


def animal(app: str) -> tuple[Image.Image, tuple[int, int, int]]:
    """The icon without the empty edge that some files have, and its ground colour."""
    name = f"{app.lower()}craft"
    icon = Image.open(source(f"icon-{name}.png", f"{RAW}storytold/{name}/HEAD/assets/app-icon/{name}-1024.png")).convert("RGBA")
    icon = icon.crop(icon.getbbox())
    ground = icon.getpixel((icon.width // 2, round(icon.height * 0.03)))[:3]
    return icon.resize((TALL, TALL), Image.LANCZOS), ground


def main(about: str = "Open source creative apps in Rust. I help build them.", folder: Path = ASSETS) -> None:
    size = (WIDE, HIGH)
    worlds, grounds = [], []
    for app in APPS:
        icon, ground = animal(app)
        world = Image.new("RGB", size, ground)
        world.paste(icon, (WIDE - TALL + 14, 0), icon)
        worlds.append(world)
        grounds.append(ground)
    craft = mask(outlines("Craft", SIDE - 6, 420, SIZE), size)
    words = [mask(outlines(app, SIDE - 6, 226, min(SIZE, fit(app, 560))), size) for app in APPS]
    ink = Image.new("RGB", size, INK)
    base = Image.new("RGB", size, INK)
    floor_line(base, about, 584, "#ffffff")
    base = base.crop((0, FLOOR, WIDE, HIGH))

    def finish(frame: Image.Image) -> Image.Image:
        frame.paste(ink, (0, 0), craft)
        frame.paste(base, (0, FLOOR))
        return frame

    frames, times = [], []
    for i in range(len(APPS)):
        after = (i + 1) % len(APPS)
        rest = worlds[i].copy()
        rest.paste(ink, (0, 0), words[i])
        frames.append(finish(rest))
        times.append(HOLD)
        for step in range(1, STEPS):
            # The next world is wiped in from below, and the first half of the name rolls up with the edge.
            edge = round(FLOOR * (1 - out(step / STEPS)))
            frame = worlds[i].copy()
            frame.paste(ink, (0, edge - FLOOR), words[i])
            new = worlds[after].copy()
            new.paste(ink, (0, 0), words[after])
            frame.paste(new.crop((0, edge, WIDE, HIGH)), (0, edge))
            frames.append(finish(frame))
            times.append(STEP)
    save_film("craft", frames, times, still=0, quality=78, folder=folder)


if __name__ == "__main__":
    main()
