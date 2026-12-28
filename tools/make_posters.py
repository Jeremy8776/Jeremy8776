"""Makes the small pictures: one poster for each project, and the row of campaign stills.

Four projects have a banner in their own repo, and it is only made smaller here. Run this again
when one of those changes. Needs Pillow.
"""
from PIL import Image, ImageDraw

from common import ASSETS, RAW, SITE, cover, font, source

WIDE, HIGH = 1000, 375

BANNERS = {
    "aimodeldb": "Jeremy8776/AIModelDB/HEAD/docs/art/banner.png",
    "groundjump": "Jeremy8776/groundjump/HEAD/docs/art/banner.png",
    "reshell": "Jeremy8776/reshell/HEAD/docs/art/banner.png",
    "armoze": "Jeremy8776/ARMOZE-Map-Editor/HEAD/docs/art/banner.jpg",
}
LAUNCHER = "storytold/craft-launcher/HEAD/docs/screenshots/artcraft-launcher-design-grid-dark.png"
# name: file on the portfolio, which part stays (across, down)
STILLS = {
    "pandora": ("mmwknucq/1773919601979-586.webp", 0.42, 0.5),
    "zalando": ("mmwn732j/1773919670239-520.webp", 0.5, 0.6),
    "sarilla": ("mmxfrrg6/1773922755829-773.webp", 0.5, 0.0),
    "sports": ("mmxft4tq/1773922808812-802.webp", 0.52, 0.5),
}


def save(image: Image.Image, name: str) -> None:
    to = ASSETS / f"{name}.webp"
    image.convert("RGB").save(to, quality=86, method=6)
    print(f"{to.name}: {to.stat().st_size // 1024} KB")


def veil() -> Image.Image:
    """The name as a call: every letter is a person, and the first one is speaking."""
    fine = 3
    image = Image.new("RGB", (WIDE * fine, HIGH * fine), "#17161b")
    draw = ImageDraw.Draw(image)
    side, gap, top, tall = 32, 14, 32, 240
    each = (WIDE - 2 * side - 3 * gap) / 4
    for i, letter in enumerate("Veil"):
        x = side + i * (each + gap)
        box = [round(v * fine) for v in (x, top, x + each, top + tall)]
        speaking = i == 0
        draw.rounded_rectangle(box, 16 * fine, fill="#2a2930", outline="#4ade94" if speaking else None, width=5 * fine)
        middle = (box[0] + box[2]) // 2
        draw.text((middle, (top + 197) * fine), letter, font=font(218 * fine, 900), fill="#ffffff", anchor="ms")
    line = "Private video calls, encrypted end to end."
    draw.text((side * fine, 325 * fine), line, font=font(30 * fine, 600), fill="#ffffff", anchor="lm")
    return image.resize((WIDE, HIGH), Image.LANCZOS)


def craft() -> Image.Image:
    """Four cards of the real launcher. The ArtCraft logo has its own terms, so it is not used here."""
    shot = Image.open(source("craft.png", RAW + LAUNCHER)).convert("RGB")
    cards = shot.crop((500, 181, 1401, 534))
    room = Image.new("RGB", (968, 363), shot.getpixel((490, 175)))
    room.paste(cards, ((room.width - cards.width) // 2, (room.height - cards.height) // 2))
    return room.resize((WIDE, HIGH), Image.LANCZOS)


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    for name, path in BANNERS.items():
        banner = Image.open(source(f"{name}{path[-4:]}", RAW + path)).convert("RGB")
        save(cover(banner, WIDE, HIGH), f"poster-{name}")
    save(veil(), "poster-veil")
    save(craft(), "poster-craft")
    for name, (path, across, down) in STILLS.items():
        save(cover(Image.open(source(f"{name}.webp", SITE + path)).convert("RGB"), 480, 600, across, down), f"still-{name}")


if __name__ == "__main__":
    main()
