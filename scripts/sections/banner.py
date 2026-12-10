"""Name banner: the name in a racing italic, in Red Bull Racing colors, plus an alias badge.

`profile.name = "ADA LOVELACE [ADA]"` draws ADA in navy and LOVELACE (the last
word) in red, in Saira ExtraBold Italic, followed by [ADA] on a yellow badge
slanted like the letters. Text is drawn from vendored outlines (fonts.py), so
it is identical for every viewer; a name with characters the font lacks falls
back to the system font.
"""

from __future__ import annotations

import math
import re

from .. import fonts
from ..style import RACING, Doc, text_width
from ..svg import esc, num

FONT = "saira-800-italic"
NAME_SIZE, TAG_SIZE = 40, 17
TRACKING, TAG_TRACKING = 0.5, 1.0   # px between letters
PAD = 3                             # breathing room so nothing touches the image edge
GAP = 20                            # name → badge
BADGE_PAD_X, BADGE_PAD_Y = 12, 7


def split(name: str) -> tuple[str, str]:
    """'NAME [ALIAS]' → ('NAME', 'ALIAS'); anything else → (name, '')."""
    match = re.fullmatch(r"(.+?)\s*\[([^\[\]]+)\]", name.strip())
    return (match.group(1), match.group(2).strip()) if match else (name.strip(), "")


def parts(main: str) -> tuple[str, str]:
    """'ADA KING LOVELACE' → ('ADA KING ', 'LOVELACE'): the last word is drawn in red."""
    head, _, last = main.rpartition(" ")
    return (head + " ", last) if head else ("", main)


def slant() -> float:
    """Horizontal shift per px of height that matches the font's italic angle."""
    return math.tan(math.radians(-fonts.load(FONT).get("italic_angle", -12)))


def badge(x: float, mid: float, w: float, h: float, fill: str) -> str:
    """Parallelogram leaning like the italic letters, vertically centered on `mid`."""
    k = slant() * h
    top, bottom = mid - h / 2, mid + h / 2
    return (f'<path d="M{num(x + k)} {num(top)}H{num(x + w + k)}L{num(x + w)} {num(bottom)}H{num(x)}Z" '
            f'fill="{fill}"/>')


def render(name: str, theme: str) -> str:
    main, alias = split(name)
    title = name.strip()
    tag_text = f"[{alias}]" if alias else ""
    c = RACING[theme]

    cap = fonts.cap_height(FONT, NAME_SIZE)
    baseline = PAD + cap
    if fonts.missing(FONT, main + tag_text):
        return _fallback(main, tag_text, title, theme, baseline)

    head, last = parts(main)

    def draw(base: float):
        first = fonts.shape(FONT, head, NAME_SIZE, PAD, base, TRACKING)
        second = fonts.shape(FONT, last, NAME_SIZE, PAD + first.width + (TRACKING if head else 0), base, TRACKING)
        return first, second

    first, second = draw(baseline)
    ink_top = min(first.top, second.top) if head else second.top
    if ink_top < PAD:  # accents or tall letters reach above the caps: move everything down
        baseline += PAD - ink_top
        first, second = draw(baseline)
    runs = [r for r in (first, second) if r.d]
    shift = max(0.0, PAD - min(r.left for r in runs))   # italic feet can lean left of the origin
    body = [f'<path d="{first.d}" fill="{c["name"]}"/>' if head else "",
            f'<path d="{second.d}" fill="{c["surname"]}"/>']
    right = max(r.right for r in runs)
    bottom = max(r.bottom for r in runs)

    if tag_text:
        probe = fonts.shape(FONT, tag_text, TAG_SIZE, 0, 0, TAG_TRACKING)
        mid = baseline - cap / 2                       # optical middle of the name's capitals
        tag_baseline = mid - (probe.top + probe.bottom) / 2
        text_h = probe.bottom - probe.top
        h = text_h + 2 * BADGE_PAD_Y
        x = right + GAP
        tag = fonts.shape(FONT, tag_text, TAG_SIZE, x + BADGE_PAD_X + slant() * h / 2, tag_baseline,
                          TAG_TRACKING)
        w = tag.width + 2 * BADGE_PAD_X
        body.append(badge(x, mid, w, h, c["badge"]))
        body.append(f'<path d="{tag.d}" fill="{c["badge_text"]}"/>')
        right = x + w + slant() * h
        bottom = max(bottom, mid + h / 2)

    width, height = right + shift + PAD, bottom + PAD
    doc = Doc(round(width + 0.5), round(height + 0.5), title)
    inner = "".join(body)
    return doc.render(f'<g transform="translate({num(shift)} 0)">{inner}</g>' if shift else inner)


def _fallback(main: str, tag_text: str, title: str, theme: str, baseline: float) -> str:
    """System-font version for names the vendored font can't draw (e.g. non-Latin scripts)."""
    c = RACING[theme]
    head, last = parts(main)
    name_w = text_width(main, NAME_SIZE, 700) * 1.08
    spans = (f'<tspan fill="{c["name"]}">{esc(head)}</tspan>' if head else "") + \
        f'<tspan fill="{c["surname"]}">{esc(last)}</tspan>'
    body = [f'<text class="s" x="{PAD}" y="{num(baseline)}" font-size="{NAME_SIZE}" font-weight="800" '
            f'font-style="italic">{spans}</text>']
    width = PAD + name_w
    bottom = baseline + NAME_SIZE * 0.25
    if tag_text:
        x = width + GAP
        h = TAG_SIZE + 2 * BADGE_PAD_Y
        mid = baseline - NAME_SIZE * 0.35
        w = text_width(tag_text, TAG_SIZE, 700) * 1.1 + 2 * BADGE_PAD_X
        body.append(badge(x, mid, w, h, c["badge"]))
        body.append(f'<text class="s" x="{num(x + w / 2 + slant() * h / 2)}" y="{num(mid)}" text-anchor="middle" '
                    f'dominant-baseline="central" font-size="{TAG_SIZE}" font-weight="800" font-style="italic" '
                    f'fill="{c["badge_text"]}">{esc(tag_text)}</text>')
        width = x + w + slant() * h
        bottom = max(bottom, mid + h / 2)
    doc = Doc(round(width + PAD + 0.5), round(bottom + PAD + 0.5), title)
    return doc.render("".join(body))
