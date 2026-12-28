"""Writes the README. It is one paragraph of linked pictures with no space between them: a space or a line break
would show as a gap on GitHub, and nobody could edit that line by hand.

The projects stand two in a row, to keep the page short. The two pictures of a row must be equally tall on the page: either
they have the same shape, or their widths make up for it (see Reshell and Cairn)."""
from common import ROOT

SITE, GIT = "https://jeremywalderwillows.co.uk", "https://github.com/"
MINE = GIT + "Jeremy8776/"
FULL, HALF, THIRD = "100%", "50%", "33.33%"

# picture, where a click goes, how wide, what it shows and the facts (this is the text of the page for a screen reader)
PAGE = [
    ("assets/opening.webp", SITE, FULL,
     "Jeremy. I direct the pictures, and I build the software. Campaign films play inside the letters of the "
     "name. Jeremy Walder-Willows is an art director and creative technologist in London, with ten years in "
     "fashion and commercial images."),
    ("assets/link-portfolio.svg", SITE, THIRD,
     "Portfolio"),
    ("assets/link-linkedin.svg", "https://www.linkedin.com/in/jeremy-walder-willows", THIRD,
     "LinkedIn"),
    ("assets/link-instagram.svg", "https://www.instagram.com/jeremyjfww", THIRD,
     "Instagram"),
    ("assets/craft.webp", GIT + "storytold/craft-launcher", HALF,
     "Craft apps: PhotoCraft, LightCraft, VectorCraft, FilmCraft and more, each with its animal. An open source"
     " creative suite in Rust by ArtCraft. I am a main contributor to its launcher and to the AI layer that the"
     " apps share."),
    ("assets/aimodeldb.svg", MINE + "AIModelDB", HALF,
     "AI Model DB: AI models, MCP servers and agent skills from more than 60 sources in one list, so you can "
     "compare licences and prices. For Windows, macOS and Linux."),
    ("assets/veil.svg", GIT + "UCSLabs/veil", HALF,
     "Veil: private video calls, encrypted end to end and peer to peer, in Rust, made with UCS Labs. The "
     "letters talk on a call, and everyone else sees only noise. It is early, and has had no independent "
     "security audit yet."),
    ("assets/groundjump.svg", MINE + "groundjump", HALF,
     "Groundjump: talk to your computer, and it presses the buttons. Someone says: press every button. A small "
     "droplet jumps on every letter of the name. Works with almost any model, also one on your own machine. "
     "Early version, Windows first."),
    # Reshell is taller than Cairn, so it is narrower: 580 / (730 + 580) of the page
    ("assets/reshell.svg", MINE + "reshell", "44.27%",
     "Reshell: a Windows 11 desktop made of text files. One line is edited, and the dock and the clock move, "
     "change shape and change colour. Then Ctrl+Z, three times. Early version, in Rust."),
    ("banners/cairn.svg", MINE + "cairn", "55.73%",
     "Cairn: a small tray app that runs the Mountain Everest Max keyboard, in place of Base Camp."),
    ("assets/armoze.webp", MINE + "ARMOZE-Map-Editor", HALF,
     "ARMOZE: draw it on the map, play it in Arma Reforger. A free editor for zones, markers and routes, which "
     "go to your mod at the right coordinates."),
    ("banners/translater.svg", MINE + "translater", HALF,
     "Translater: an Android interpreter for Chinese and English that works with no internet."),
    ("banners/rust-ui-live.svg", MINE + "rust-ui-live", HALF,
     "Rust UI Live: edit the interface of a Rust app, save, and see the running app change."),
    ("banners/parkmap.svg", MINE + "parkmap", HALF,
     "ParkMap: who owns a road, who enforces it, and when the permit zone applies. It starts with Newham, "
     "London."),
    ("assets/hello.svg", SITE + "/#contact", FULL,
     "Say hello. I am open to permanent roles, freelance projects and consulting. I prefer remote, and hybrid "
     "is fine."),
]


def piece(picture: str, link: str, wide: str, about: str) -> str:
    assert (ROOT / picture).exists(), f"{picture} is not made yet"
    assert '"' not in about and "\u2014" not in about
    image = f'<img src="{picture}" width="{wide}" align="top" alt="{about}">'
    if picture.endswith(".webp"):  # an SVG holds its own still, a WebP cannot
        still = picture.replace(".webp", "-still.webp")
        image = f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="{still}">{image}</picture>'
    return f'<a href="{link}">{image}</a>'


def main() -> None:
    note = "<!-- Made by tools/readme.py. Change the words there, not here. -->"
    text = f"{note}\n<p>{''.join(piece(*row) for row in PAGE)}</p>\n"
    (ROOT / "README.md").write_text(text, encoding="utf-8")
    used = {row[0] for row in PAGE}
    used |= {name.replace(".webp", "-still.webp") for name in used if name.endswith(".webp")}
    print(f"README.md: {len(PAGE)} pictures, {sum((ROOT / name).stat().st_size for name in used) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
