"""The opening: a campaign film fills the picture, the camera pulls back, and the film turns out to play inside
the name. Two cuts later the camera goes back in, so the loop has no seam: it ends on a full picture, and a cut follows.

The films are Jeremy's own, from the portfolio. Needs ffmpeg.
"""
import math
import subprocess

import numpy as np
from PIL import Image

import webp
from common import ASSETS, BLACK, BONE, SIDE, SITE, WIDE, smooth, source
from letters import fit, place
from pixels import floor_line, mask, outlines

HIGH, FLOOR, FPS, QUALITY = 620, 440, 20, 66
NAME, LINE = "Jeremy", "I direct the pictures, and I build the software."
FILMS = {
    "pandora.mp4": "mmwknucq/1786710230517-350.mp4",
    "lu.mp4": "mps9frub/1786710280781-455.mp4",
    "sports.mp4": "mmxft4tq/1786713571951-665.mp4",
}
# film, first second, how many seconds. Choose shots with colour from edge to edge: a pale one is lost in the bone.
CUTS = [("sports.mp4", 8.2, 2.6), ("sports.mp4", 5.0, 1.5), ("lu.mp4", 5.0, 1.6), ("pandora.mp4", 9.75, 2.9)]
TOTAL = sum(cut[2] for cut in CUTS)
PULL, PUSH = (0.8, 2.3), (TOTAL - 2.1, TOTAL - 0.8)  # when the camera goes out, and when it goes in again
CLOSE = 17.0  # how near it starts: one stem of the m must fill the picture


def zoom(second: float) -> float:
    far = smooth((second - PULL[0]) / (PULL[1] - PULL[0])) - smooth((second - PUSH[0]) / (PUSH[1] - PUSH[0]))
    return math.exp(math.log(CLOSE) * (1 - far))


def film() -> "np.ndarray":
    """All cuts, one after another, as small pictures in one array."""
    parts = []
    for name, start, long in CUTS:
        words = ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(long), "-i", str(source(name, SITE + FILMS[name])),
                 "-vf", f"fps={FPS},scale={WIDE}:-2,crop={WIDE}:{HIGH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        raw = subprocess.run(words, check=True, capture_output=True).stdout
        parts.append(np.frombuffer(raw, np.uint8).reshape(-1, HIGH, WIDE, 3))
    return np.concatenate(parts)


def main() -> None:
    size = fit(NAME, WIDE - 2 * SIDE)
    letters, _ = place(NAME, size)
    shapes = outlines(NAME, SIDE, FLOOR, size)
    left, top, right, bottom = letters[4].box()
    aim = (SIDE + (left + right) / 2, FLOOR + top * 0.46)  # the middle stem of the m
    ground = Image.new("RGB", (WIDE, HIGH), BLACK)
    floor_line(ground, LINE, 562, BONE)
    words = np.asarray(ground, np.float32)[FLOOR:]
    bone, dark = (np.array(Image.new("RGB", (1, 1), c).getpixel((0, 0)), np.float32) for c in (BONE, BLACK))

    pictures = film()
    frames = []
    known: dict[float, np.ndarray] = {}
    for n, picture in enumerate(pictures):
        near = round(zoom(n / FPS), 4)
        if near >= CLOSE - 0.01:
            frame = picture
        else:
            part = (1 / near - 1 / CLOSE) / (1 - 1 / CLOSE)  # 0 inside the letter, 1 at rest
            seen = (WIDE / 2 + (aim[0] - WIDE / 2) * part, HIGH / 2 + (aim[1] - HIGH / 2) * part)
            if near not in known:
                moved = [[((x - aim[0]) * near + seen[0], (y - aim[1]) * near + seen[1]) for x, y in shape] for shape in shapes]
                known[near] = np.asarray(mask(moved, (WIDE, HIGH)), np.float32)[..., None] / 255
            line = round((FLOOR - aim[1]) * near + seen[1])
            around = np.empty((HIGH, WIDE, 3), np.float32)
            around[:] = bone
            if line < HIGH:
                around[max(line, 0):] = dark
                shift = line - FLOOR
                if shift < HIGH - FLOOR:  # the sentence comes up with the floor
                    around[FLOOR + shift:] = words[: HIGH - FLOOR - shift]
            hole = known[near]
            frame = (picture * hole + around * (1 - hole)).round().astype(np.uint8)
        frames.append(frame)
    still = frames[round((sum(cut[2] for cut in CUTS[:3]) + 0.4) * FPS)]
    Image.fromarray(still).save(ASSETS / "opening-still.webp", quality=88, method=6)
    to = ASSETS / "opening.webp"
    webp.write(to, frames, round(1000 / FPS), QUALITY)
    print(f"{to.name}: {len(pictures)} frames, {len(pictures) / FPS:.1f} s, {to.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
