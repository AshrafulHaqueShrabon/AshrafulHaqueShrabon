"""Link buttons: contact (Email, LinkedIn, Website) and coding profiles.

Each button is its own small image so the README can wrap it in a link
(links inside SVG images don't work). Contact buttons use simple original line
icons; coding-profile buttons show the site's logo from assets/icons/judges/
(`<site>.svg` for dark, `<site>-light.svg` for light), or the code glyph for a
site without one.
"""

from __future__ import annotations

import re
from functools import cache

from .. import ROOT
from ..style import THEMES, Doc, accent
from ..svg import esc, group, rect

WIDTH, HEIGHT = 156, 34
LOGO_DIR = ROOT / "assets" / "icons" / "judges"
LOGO = 18   # logo box, px

GLYPHS = {
    "email": '<rect x="1.5" y="3.5" width="13" height="9" rx="1.5"/><path d="M2 4.5l6 4.6 6-4.6"/>',
    "linkedin": ('<rect x="1.5" y="5" width="13" height="8.5" rx="1.5"/>'      # briefcase
                 '<path d="M5.5 5V3.25h5V5M1.5 9.25h13"/>'),
    "website": ('<circle cx="8" cy="8" r="6.5"/><ellipse cx="8" cy="8" rx="2.75" ry="6.5"/>'
                '<path d="M1.5 8h13"/>'),
    "code": '<path d="M5.25 4.25L1.5 8l3.75 3.75M10.75 4.25L14.5 8l-3.75 3.75M9.1 2.75L6.9 13.25"/>',
}
ARROW = '<path d="M4.5 11.5l7-7M6 4.5h5.5V10"/>'


@cache
def logo(site: str, theme: str) -> tuple[str, str] | None:
    """(viewBox, inner SVG) of a site's logo for this theme, or None if there isn't one."""
    path = LOGO_DIR / (f"{site}.svg" if theme == "dark" else f"{site}-light.svg")
    if not path.exists():
        return None
    svg = path.read_text(encoding="utf-8")
    view_box = re.search(r'viewBox="([^"]+)"', svg)
    if not view_box:
        return None
    return view_box.group(1), svg[svg.index(">") + 1:svg.rindex("</svg>")]


def render(glyph: str, label: str, theme: str, accent_name: str, alt: str, site: str = "") -> str:
    t = THEMES[theme]
    doc = Doc(WIDTH, HEIGHT, alt)
    mid = HEIGHT / 2
    brand = logo(site, theme) if site else None
    if brand:
        view_box, inner = brand
        icon = (f'<svg x="10" y="{mid - LOGO / 2}" width="{LOGO}" height="{LOGO}" viewBox="{view_box}">'
                f'{inner}</svg>')
    else:
        icon = group(GLYPHS[glyph], transform=f"translate(11 {mid - 8})", fill="none",
                     stroke=accent(accent_name, theme), stroke_width=1.5, stroke_linecap="round",
                     stroke_linejoin="round")
    body = [
        rect(0.5, 0.5, WIDTH - 1, HEIGHT - 1, rx=6, fill=t.surface, stroke=t.border),
        icon,
        f'<text class="s" x="35" y="{mid}" dominant-baseline="central" font-size="13.5" font-weight="600" '
        f'fill="{t.text}">{esc(label)}</text>',
        group(ARROW, transform=f"translate({WIDTH - 23} {mid - 8}) scale(0.8)", fill="none", stroke=t.muted,
              stroke_width=1.6, stroke_linecap="round", stroke_linejoin="round"),
    ]
    return doc.render("".join(body))
