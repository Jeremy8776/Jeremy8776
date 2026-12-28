"""What every scene shares: where the sources come from, the size of the page and its colours.

Sources are public files on the portfolio and in the project repos. They are kept in `_inputs/`,
which git ignores. Delete that folder to fetch fresh copies.
"""
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUTS, ASSETS = ROOT / "_inputs", ROOT / "assets"
BANNERS = ROOT / "banners"  # for the READMEs of the projects, not for the profile
SITE = "https://jeremywalderwillows.co.uk/img/work/"
RAW = "https://raw.githubusercontent.com/"

WIDE = 1200  # every scene is this wide. GitHub shows it at about 830, and at about 317 on a phone
HIGH = 620  # every project scene and banner is this tall, so any two can stand side by side
SMALLEST = 42  # so no words smaller than this: they would be unreadable on the phone
SIDE = 60  # the names and the lines start and end this far from the edge

BONE, BLACK, INK = "#f2f0ec", "#000000", "#0d1b20"


def source(name: str, url: str) -> Path:
    to = INPUTS / name
    if not to.exists():
        INPUTS.mkdir(exist_ok=True)
        ask = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(ask, timeout=120) as answer:
            data = answer.read()
        to.write_bytes(data)  # only after a full read, so a broken download is not kept
    return to


def smooth(t: float) -> float:
    """0 to 1, slow at both ends."""
    t = min(max(t, 0.0), 1.0)
    return t * t * t * (t * (6 * t - 15) + 10)


def out(t: float) -> float:
    """0 to 1, fast first."""
    return 1 - (1 - min(max(t, 0.0), 1.0)) ** 4
