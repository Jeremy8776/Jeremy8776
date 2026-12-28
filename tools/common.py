"""What the two picture scripts share: where the sources come from, the font and the colours.

Sources are public files on the portfolio and in the project repos. They are kept in `_inputs/`,
which git ignores. Delete that folder to fetch fresh copies.
"""
import urllib.request
from pathlib import Path

from PIL import Image, ImageFont

ROOT = Path(__file__).resolve().parent.parent
INPUTS, ASSETS = ROOT / "_inputs", ROOT / "assets"
SITE = "https://jeremywalderwillows.co.uk/img/work/"
RAW = "https://raw.githubusercontent.com/"
BONE, BLACK = "#f2f0ec", "#000000"  # the portfolio's own two colours
FONT = "Figtree-VariableFont_wght.ttf"  # free, from Google Fonts


def source(name: str, url: str) -> Path:
    to = INPUTS / name
    if not to.exists():
        INPUTS.mkdir(exist_ok=True)
        ask = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(ask, timeout=60) as answer:
            data = answer.read()
        to.write_bytes(data)  # only after a full read, so a broken download is not kept
    return to


def font(size: int, weight: int) -> ImageFont.FreeTypeFont:
    try:
        face = ImageFont.truetype(FONT, size)
    except OSError:
        face = ImageFont.truetype(str(Path.home() / "AppData/Local/Microsoft/Windows/Fonts" / FONT), size)
    face.set_variation_by_axes([weight])
    return face


def cover(image: Image.Image, wide: int, high: int, across: float = 0.5, down: float = 0.5) -> Image.Image:
    """Fills the box. `across` and `down` say which part survives the crop, from 0 to 1."""
    scale = max(wide / image.width, high / image.height)
    image = image.resize((round(image.width * scale), round(image.height * scale)), Image.LANCZOS)
    x, y = round((image.width - wide) * across), round((image.height - high) * down)
    return image.crop((x, y, x + wide, y + high))
