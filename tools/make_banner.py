"""Draws assets/banner.webp: the name, with real campaign films playing inside the letters.

An animated WebP, because GitHub removes <video> from a README. Also writes banner-still.webp for
people who ask their system for less motion. Needs Pillow and ffmpeg.
"""
import subprocess

from PIL import Image, ImageDraw

from common import ASSETS, BLACK, BONE, INPUTS, SITE, font, source

WIDE, HIGH, GROUND, FINE, FPS = 1200, 450, 332, 3, 14
NAME, LINE = "Jeremy", "I direct the pictures, and I build the software."

FILMS = {
    "pandora.mp4": "mmwknucq/1786710230517-350.mp4",
    "lu.mp4": "mps9frub/1786710280781-455.mp4",
    "sports.mp4": "mmxft4tq/1786713571951-665.mp4",
}
# film, first second, how many seconds, which height of the frame stays (0 top, 1 bottom).
# Choose shots with colour from edge to edge: a pale sky disappears into the bone background.
CUTS = [
    ("pandora.mp4", 0.6, 2.2, 0.6),
    ("sports.mp4", 8.6, 2.2, 0.9),
    ("pandora.mp4", 4.9, 2.0, 0.5),
    ("lu.mp4", 5.0, 2.2, 0.2),
]


def layers() -> None:
    """front.png is the whole banner with holes where the letters are. The film goes behind it."""
    size = (WIDE * FINE, HIGH * FINE)
    fits = 1080 / font(1000, 900).getlength(NAME)  # 60 pixels of air on both sides
    face = font(round(1000 * fits * FINE), 900)
    left = round((size[0] - face.getlength(NAME)) / 2)
    letters = Image.new("L", size, 255)
    ImageDraw.Draw(letters).text((left, GROUND * FINE), NAME, font=face, fill=0, anchor="ls")
    front = Image.new("RGB", size, BONE)
    draw = ImageDraw.Draw(front)
    draw.rectangle([0, GROUND * FINE, *size], fill=BLACK)
    draw.text((60 * FINE, 396 * FINE), LINE, font=font(34 * FINE, 600), fill=BONE, anchor="lm")
    front.putalpha(letters)
    front.resize((WIDE, HIGH), Image.LANCZOS).save(INPUTS / "front.png")


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    films = {name: source(name, SITE + path) for name, path in FILMS.items()}
    layers()
    words, steps = [], []
    for i, (name, start, long, down) in enumerate(CUTS):
        words += ["-ss", str(start), "-t", str(long), "-i", str(films[name])]
        steps.append(f"[{i}:v]fps={FPS},scale={WIDE}:-2,crop={WIDE}:{HIGH}:0:(ih-{HIGH})*{down},setsar=1[c{i}]")
    n = len(CUTS)
    steps.append("".join(f"[c{i}]" for i in range(n)) + f"concat=n={n}:v=1[film]")
    steps.append(f"[film][{n}:v]overlay=format=rgb,format=yuv420p[out]")
    out = ASSETS / "banner.webp"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", *words, "-i", str(INPUTS / "front.png"), "-filter_complex", ";".join(steps),
         "-map", "[out]", "-an", "-c:v", "libwebp_anim", "-q:v", "68", "-compression_level", "6", "-loop", "0", str(out)],
        check=True,
    )
    with Image.open(out) as moving:
        moving.seek(12)
        moving.convert("RGB").save(ASSETS / "banner-still.webp", quality=88, method=6)
        print(f"{out.name}: {moving.n_frames} frames, {out.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
