"""The pictures of the profile grid: the finished scenes, each with a clear edge, so that gaps divide them on the page.

Space between two images in a README cannot be set, so the gap is part of the pictures. It is transparent, and takes the
colour of the page in light and in dark mode. The two pictures of a row must have the same shape.
"""
import re
import struct
from pathlib import Path

from PIL import Image

from common import ASSETS, BANNERS

CARDS = ASSETS / "cards"
GAP = 20  # in the units of a scene 1200 wide, which is half of the page
ROWS = [(ASSETS / "craft.webp", ASSETS / "aimodeldb.svg"), (ASSETS / "veil.svg", ASSETS / "groundjump.svg"),
        (ASSETS / "reshell.svg", BANNERS / "cairn-tall.svg"), (ASSETS / "armoze.webp", BANNERS / "translater.svg"),
        (BANNERS / "rust-ui-live.svg", BANNERS / "parkmap.svg")]
LINKS = [ASSETS / f"link-{name}.svg" for name in ("portfolio", "linkedin", "instagram")]


def _svg(file: Path, left: float, top: float, right: float, bottom: float) -> tuple[float, float]:
    """The scene goes into a second <svg>, which also cuts off what moves in from outside."""
    inside = file.read_text(encoding="utf-8")
    wide, high = map(float, re.match(r'<svg [^>]*width="([\d.]+)" height="([\d.]+)"', inside).groups())
    size = left + wide + right, top + high + bottom
    inside = inside.replace("<svg ", f'<svg x="{left:g}" y="{top:g}" ', 1)
    (CARDS / file.name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size[0]:g} {size[1]:g}" width="{size[0]:g}" '
                                   f'height="{size[1]:g}">{inside.strip()}</svg>\n', encoding="utf-8")
    return size


def _webp(file: Path, right: int, bottom: int) -> tuple[float, float]:
    """Only the canvas grows, and the frames stay as they are. So nothing is compressed twice."""
    data = bytearray(file.read_bytes())
    assert data[12:16] == b"VP8X", f"{file.name} is not a film"
    wide, high = (int.from_bytes(data[at:at + 3], "little") + 1 for at in (24, 27))
    size = wide + right, high + bottom
    data[20] |= 0x10  # the canvas has transparent parts
    data[24:30] = struct.pack("<I", size[0] - 1)[:3] + struct.pack("<I", size[1] - 1)[:3]
    (CARDS / file.name).write_bytes(data)
    still = Image.new("RGBA", size)
    still.paste(Image.open(file.with_name(f"{file.stem}-still.webp")).convert("RGB"), (0, 0))
    still.save(CARDS / f"{file.stem}-still.webp", quality=88, method=6)
    return size


def main() -> None:
    CARDS.mkdir(parents=True, exist_ok=True)
    for left, right in ROWS:
        one = _webp(left, GAP // 2, GAP) if left.suffix == ".webp" else _svg(left, 0, 0, GAP / 2, GAP)
        two = _svg(right, GAP / 2, 0, 0, GAP)
        assert one == two, f"{left.name} {one} and {right.name} {two} are not equally tall"
    third = GAP / 6  # a link is drawn at twice the scale of a scene, and all three must stay equally wide
    for file, (before, after) in zip(LINKS, ((0, 2 * third), (third, third), (2 * third, 0))):
        _svg(file, before, GAP / 2, after, GAP / 2)
    print(f"cards: {len(list(CARDS.iterdir()))} files")


if __name__ == "__main__":
    main()
