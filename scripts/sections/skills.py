"""Skills: icon-only tiles, grouped in labeled rows, like a compact table.

Each tile is its own small image, so every skill can link to its website and a
row wraps like text on narrow screens. The skill's name is the image's alt text
and hover title, so the rows stay clean.
"""

from __future__ import annotations

from .. import icons
from ..style import Doc

TILE = 32       # icon size, px
TILE_GAP = 2    # transparent margin on the right: with the space between images, about 6 px between icons


def name(slug: str, override: str | None) -> str:
    return icons.label(slug, override)


def tile(slug: str, label: str) -> str:
    """The skill's icon alone, as a solid dark tile in both color modes (skillicons.dev's default
    look, as in the first README); `label` becomes the image's title for screen readers."""
    return Doc(TILE + TILE_GAP, TILE, label).render(icons.embed(slug, 0, 0, TILE, "dark"))


def alt_text(groups: list[tuple[str, list[tuple[str, str | None]]]]) -> str:
    return "Skills. " + " ".join(f"{title(g)}: {', '.join(name(s, o) for s, o in items)}." for g, items in groups)


def title(group: str) -> str:
    """Row title in sentence case: 'tools & platforms' → 'Tools & platforms'."""
    return group[:1].upper() + group[1:]
