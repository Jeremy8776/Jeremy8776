"""Groundjump's droplet as SVG shapes. The outline, the eyes, the shine and the colours are the app's own
formulas (`overlay/droplet.py` and `overlay/character.py` in the groundjump repo), not a new drawing."""
import math

from common import INK

COLOURS = {"listening": "#5eead4", "working": "#2dd4bf", "done": "#2dd4bf"}


def droplet(mood: str, r: float, look: tuple[float, float] = (0, 0), eyes: float = 1.0) -> str:
    """Round (0, 0), with its point up."""
    edge = []
    for n in range(56):
        a = 2 * math.pi * n / 56
        off = math.remainder(a + math.pi / 2, 2 * math.pi)
        reach = r * (1 + 0.42 * math.exp(-((off / 0.3) ** 2)))
        edge.append(f"{reach * math.cos(a):.1f} {reach * math.sin(a):.1f}")
    body = f'<path d="M{"L".join(edge)}z" fill="{COLOURS[mood]}" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>'
    shine = f'<ellipse cx="{-.185 * r:.1f}" cy="{-.57 * r:.1f}" rx="{.435 * r:.1f}" ry="{.25 * r:.1f}" fill="#fff" fill-opacity=".37"/>'
    x, y, face = look[0] * 0.3 * r, look[1] * 0.26 * r, ""
    for way in (-1, 1):
        at = x + way * 0.33 * r
        if mood == "done":
            face += (f'<path d="M{at - .2 * r:.1f} {y + .02 * r:.1f}A{.2 * r:.1f} {.18 * r:.1f} 0 0 1 {at + .2 * r:.1f} {y + .02 * r:.1f}" '
                     f'fill="none" stroke="{INK}" stroke-width="{.11 * r:.1f}"/>')
            continue
        high = 0.27 * r * eyes
        face += f'<ellipse cx="{at:.1f}" cy="{y:.1f}" rx="{.135 * r:.1f}" ry="{high:.1f}" fill="{INK}"/>'
        face += f'<circle cx="{at + .03 * r:.1f}" cy="{y - .6 * high:.1f}" r="{.06 * r:.1f}" fill="#fff"/>'
    return body + shine + face
