"""Skills: one chip per skill (icon tile + name), grouped in labeled rows.

Each chip is its own small image, so a row wraps like text on narrow screens
instead of shrinking into an unreadable strip. The label is pinned with
textLength to the width estimated for GitHub's system font, so the chip fits
its text on every platform.
"""

from __future__ import annotations

from .. import icons
from ..style import THEMES, Doc, text_width
from ..svg import esc, num, rect

HEIGHT, ICON = 30, 20
PAD = (HEIGHT - ICON) / 2      # icon inset, all sides
GAP, RIGHT = 7, 11             # icon → text, text → edge
FONT, WEIGHT = 13, 600


def name(slug: str, override: str | None) -> str:
    return icons.label(slug, override)


def width(slug: str, override: str | None) -> int:
    return round(PAD + ICON + GAP + text_width(name(slug, override), FONT, WEIGHT) + RIGHT + 0.5)


def render(slug: str, override: str | None, theme: str) -> str:
    t = THEMES[theme]
    label = name(slug, override)
    w = width(slug, override)
    text_x = PAD + ICON + GAP
    span = w - RIGHT - text_x
    doc = Doc(w, HEIGHT, label)
    body = [
        rect(0.5, 0.5, w - 1, HEIGHT - 1, rx=7, fill=t.surface, stroke=t.border),
        icons.embed(slug, PAD, PAD, ICON, theme),
        f'<text class="s" x="{num(text_x)}" y="{HEIGHT / 2}" dominant-baseline="central" font-size="{FONT}" '
        f'font-weight="{WEIGHT}" fill="{t.text}" textLength="{num(span)}" lengthAdjust="spacing">{esc(label)}</text>',
    ]
    return doc.render("".join(body))


def alt_text(groups: list[tuple[str, list[tuple[str, str | None]]]]) -> str:
    return "Skills. " + " ".join(f"{title(g)}: {', '.join(name(s, o) for s, o in items)}." for g, items in groups)


def title(group: str) -> str:
    """Row title in sentence case: 'tools & platforms' → 'Tools & platforms'."""
    return group[:1].upper() + group[1:]
