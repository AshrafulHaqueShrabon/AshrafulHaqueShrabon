"""F1 design (`display.design = "f1"`): racing-style headings, buttons, chips and stats cards.

Everything is lettered in the name banner's typeface, drawn from the vendored
outlines, in Red Bull Racing colors: red number tabs, stripes and bars; navy
(light mode) or white (dark mode) titles; and F1 timing purple for record values
(longest streak, busiest month), as on F1 timing screens. Boxes are straight
rectangles with square corners. Sizes, data and alt text match the clean
design, so only the look changes.
"""

from __future__ import annotations

import math
from datetime import date

from .. import fonts, icons
from ..style import RACING, THEMES, Doc, accent, text_width
from ..svg import esc, group, num, rect
from . import buttons, languages, skills, stats
from .banner import FONT

RED = "#E4002B"                                    # fills behind white lettering (4.9:1)
WHITE = "#FFFFFF"
PURPLE = {"light": "#8250DF", "dark": "#AB7DF8"}  # F1 timing purple: the overall best
W, H, PAD = stats.W, stats.H, stats.PAD


# ── lettering and shapes ───────────────────────────────────────────────────

def word(text: str, size: float, x: float, y: float, fill: str, anchor: str = "start", *,
         tracking: float = 0.4, max_w: float | None = None, extra: str = "") -> tuple[str, float]:
    """`text` in the banner's typeface, capitals centered on y. Returns (svg, ink width).

    `max_w` shrinks the text until it fits. Characters the font lacks fall back to
    bold system text.
    """
    if not text:
        return "", 0.0
    if fonts.missing(FONT, text):
        width = text_width(text, size, 700) * 1.08
        if max_w and width > max_w:
            size, width = size * max_w / width, max_w
        anchor_attr = "" if anchor == "start" else f' text-anchor="{anchor}"'
        return (f'<text class="s" x="{num(x)}" y="{num(y)}" dominant-baseline="central" font-size="{num(size)}" '
                f'font-weight="800" fill="{fill}"{anchor_attr}{extra}>{esc(text)}</text>',
                width)
    probe = fonts.shape(FONT, text, size, 0, 0, tracking)
    ink = probe.right - probe.left
    if max_w and ink > max_w:
        size, tracking = size * max_w / ink, tracking * max_w / ink
        probe = fonts.shape(FONT, text, size, 0, 0, tracking)
        ink = probe.right - probe.left
    shift = {"start": -probe.left, "middle": -(probe.left + probe.right) / 2, "end": -probe.right}[anchor]
    run = fonts.shape(FONT, text, size, x + shift, y + fonts.cap_height(FONT, size) / 2, tracking)
    return f'<path d="{run.d}" fill="{fill}"{extra}/>', ink


def outline(w: float, h: float, theme: str) -> str:
    """Body of a button or chip: a plain rectangle with a hairline border."""
    t = THEMES[theme]
    return rect(0.5, 0.5, w - 1, h - 1, fill=t.surface, stroke=t.border)


def chevron_path(x: float, mid: float, half: float, color: str, stroke: float = 2) -> str:
    """'>' with its tip at x + half, vertically centered on mid."""
    return (f'<path d="M{num(x)} {num(mid - half)}l{num(half)} {num(half)}-{num(half)} {num(half)}" fill="none" '
            f'stroke="{color}" stroke-width="{num(stroke)}" stroke-linecap="round" stroke-linejoin="round"/>')


def ink(theme: str) -> str:
    """Title color: the banner's navy in light mode, GitHub's text white in dark mode."""
    return RACING["light"]["name"] if theme == "light" else THEMES["dark"].text


# ── README pieces ──────────────────────────────────────────────────────────

HEAD_H, TAB_W = 32, 38


def heading(number: int, title: str, theme: str) -> str:
    """Section title like a broadcast graphic: a red tab with the section number, then the title."""
    tab_h = 26
    number_svg, _ = word(f"{number:02d}", 14, TAB_W / 2, HEAD_H / 2, WHITE, "middle")
    x = TAB_W + 10
    title_svg, width = word(title.upper(), 21, x, HEAD_H / 2, ink(theme))
    doc = Doc(round(x + width + 3.5), HEAD_H, title)
    return doc.render(rect(0, (HEAD_H - tab_h) / 2, TAB_W, tab_h, fill=RED) + number_svg + title_svg)


GROUP_H = 22


def group_title(title: str, theme: str) -> str:
    """'> LANGUAGES': a red chevron, then the skill group's name."""
    mid = GROUP_H / 2
    chevron = chevron_path(3, mid, 5, accent("red", theme), 2.5)
    text_svg, tw = word(title.upper(), 15, 16, mid, ink(theme))
    return Doc(round(16 + tw + 3.5), GROUP_H, title).render(chevron + text_svg)


BTN_ICON_X, BTN_TEXT_X, BTN_SIZE = 13, 38, 11   # one label size for all: HACKERRANK, the longest, fits


def button(glyph: str, label: str, theme: str, alt: str, site: str = "") -> str:
    """Link button with a red team stripe, the site's logo (or a line icon) and a chevron."""
    t, red = THEMES[theme], accent("red", theme)
    w, h = buttons.WIDTH, buttons.HEIGHT
    mid = h / 2
    brand = buttons.logo(site, theme) if site else None
    if brand:
        view_box, inner = brand
        icon = (f'<svg x="{BTN_ICON_X}" y="{num(mid - 9)}" width="18" height="18" viewBox="{view_box}">'
                f'{inner}</svg>')
    else:
        icon = group(buttons.GLYPHS[glyph], transform=f"translate({BTN_ICON_X + 1} {num(mid - 8)})", fill="none",
                     stroke=red, stroke_width=1.6, stroke_linecap="round", stroke_linejoin="round")
    chevron_x = w - 17
    label_svg, _ = word(label.upper(), BTN_SIZE, BTN_TEXT_X, mid, t.text, max_w=chevron_x - 6 - BTN_TEXT_X)
    chevron = chevron_path(chevron_x, mid, 4.5, red)
    body = outline(w, h, theme) + rect(0.5, 0.5, 4, h - 1, fill=RED) + icon + label_svg + chevron
    return Doc(w, h, alt).render(body)


CHIP_H, CHIP_ICON = skills.HEIGHT, skills.ICON
CHIP_SIZE = 11.5
ICON_X = (CHIP_H - CHIP_ICON) / 2      # icon inset, same on all sides
TEXT_X = ICON_X + CHIP_ICON + 7
CHIP_RIGHT = 10                        # text → right edge


def _chip_label(slug: str, override: str | None) -> str:
    return skills.name(slug, override).upper()


def chip_width(slug: str, override: str | None) -> int:
    _, text_w = word(_chip_label(slug, override), CHIP_SIZE, 0, 0, "#000")
    return round(TEXT_X + text_w + CHIP_RIGHT + 0.5)


def chip(slug: str, override: str | None, theme: str) -> str:
    """Skill chip: the skill's icon tile and its name in capitals."""
    w = chip_width(slug, override)
    label_svg, _ = word(_chip_label(slug, override), CHIP_SIZE, TEXT_X, CHIP_H / 2, THEMES[theme].text)
    body = (outline(w, CHIP_H, theme) + icons.embed(slug, ICON_X, (CHIP_H - CHIP_ICON) / 2, CHIP_ICON, theme)
            + label_svg)
    return Doc(w, CHIP_H, skills.name(slug, override)).render(body)


# ── stats cards ────────────────────────────────────────────────────────────

TAB_H = 24


def frame(theme: str, title: str, caption: str = "") -> list[str]:
    """Card with a red title tab in its corner, like a timing-screen panel."""
    t = THEMES[theme]
    card = rect(0.5, 0.5, W - 1, H - 1, fill=t.surface, stroke=t.border)
    label, width = word(title.upper(), 11.5, 12, TAB_H / 2 + 0.5, WHITE)
    tab = rect(0.5, 0.5, 12 + width + 12, TAB_H, fill=RED)
    parts = [card, tab, label]
    if caption:
        parts.append(word(caption.upper(), 9.5, W - PAD - 6, TAB_H / 2 + 0.5, t.muted, "end")[0])
    return parts


def placeholder(theme: str, title: str) -> str:
    message, _ = word("APPEARS AFTER THE FIRST DAILY UPDATE", 10, W / 2, H / 2 + 8, THEMES[theme].muted, "middle")
    return Doc(W, H, f"{title}: available after the first daily update").render(
        "".join(frame(theme, title)) + message)


def overview(data: dict, hidden: list[str], theme: str) -> str:
    t = THEMES[theme]
    keys = [k for k in stats.LABELS if k not in hidden]
    cols = 2 if len(keys) == 4 else min(3, len(keys))
    rows = math.ceil(len(keys) / cols)
    col_w = (W - 2 * PAD) / cols
    pitch = 70
    top = 50 if rows > 1 else 50 + pitch / 2
    body = frame(theme, "Overview", "all time")
    for i, key in enumerate(keys):
        x, y = PAD + (i % cols) * col_w, top + (i // cols) * pitch
        body.append(word(stats.LABELS[key].upper(), 9.5, x, y + 7, t.muted, max_w=col_w - 12)[0])
        body.append(rect(x, y + 21, 4, 18, fill=RED))                        # team-color bar
        body.append(word(stats.fmt(int(data.get(key, 0))), 26, x + 12, y + 30, t.text, max_w=col_w - 20)[0])
    alt = "GitHub overview (all time): " + ", ".join(
        f"{stats.LABELS[k]} {stats.fmt(int(data.get(k, 0)))}" for k in keys)
    return Doc(W, H, alt).render("".join(body))


def streak(cal: stats.Calendar, created: str, theme: str) -> str:
    t = THEMES[theme]
    today = cal.today
    since = date.fromisoformat(created) if created else cal.start
    cur, best = cal.current(), cal.longest()

    def days(n: int) -> str:
        return "day" if n == 1 else "days"

    columns = [
        (stats.fmt(cal.total()), "", "Total contributions", f"Since {stats.MONTHS[since.month - 1]} {since.year}",
         t.text),
        (stats.fmt(cur.length), days(cur.length), "Current streak",
         stats.span(cur.start, cur.end, today) if cur.length else "–", t.text),
        (stats.fmt(best.length), days(best.length), "Longest streak",
         stats.span(best.start, best.end, today) if best.length else "–", PURPLE[theme]),
    ]
    body = frame(theme, "Contribution streak")
    col_w = (W - 2 * PAD) / 3
    value_y, value_size, unit_size = 96, 32, 12
    baseline = value_y + fonts.cap_height(FONT, value_size) / 2
    for i, (value, unit, label, when, color) in enumerate(columns):
        cx = PAD + col_w * (i + 0.5)
        _, vw = word(value, value_size, 0, 0, color)
        _, uw = word(unit.upper(), unit_size, 0, 0, color) if unit else ("", 0.0)
        gap = 5 if unit else 0
        x0 = cx - (vw + gap + uw) / 2
        body.append(word(value, value_size, x0, value_y, color)[0])
        if unit:
            unit_y = baseline - fonts.cap_height(FONT, unit_size) / 2
            body.append(word(unit.upper(), unit_size, x0 + vw + gap, unit_y, t.muted)[0])
        body.append(word(label.upper(), 10, cx, 132, t.text, "middle", max_w=col_w - 10)[0])
        body.append(word(when.upper(), 9, cx, 151, t.muted, "middle", max_w=col_w - 10)[0])
    alt = (f"Contribution streak: {stats.fmt(cal.total())} total contributions since {since.isoformat()}; "
           f"current streak {cur.length} days; longest streak {best.length} days"
           + (f" ({best.start.isoformat()} to {best.end.isoformat()})" if best.length else ""))
    return Doc(W, H, alt).render("".join(body))


NAME_X, NAME_W = PAD + 30, 96
BAR_X, BAR_R = NAME_X + NAME_W + 8, W - PAD - 50


def top_languages(items: list[tuple[str, float, str | None]], theme: str) -> str:
    """Timing tower: position, language, share bar and percentage; the leader's position in red."""
    if not items:
        return placeholder(theme, "Top languages")
    t, tone = THEMES[theme], accent("red", theme)
    body = frame(theme, "Top languages", "by code size")
    top, bottom = 36, H - 12
    pitch = min(22, (bottom - top) / len(items))
    start = top + ((bottom - top) - pitch * len(items)) / 2
    track = BAR_R - BAR_X
    for i, (name, share, color) in enumerate(items):
        cy = start + pitch * (i + 0.5)
        if not (name == "Other" and color is None and i == len(items) - 1):
            leader = i == 0
            body.append(rect(PAD, round(cy - 8, 2), 21, 16, fill=RED if leader else t.track))
            body.append(word(str(i + 1), 10, PAD + 10.5, cy, WHITE if leader else t.text, "middle")[0])
        body.append(word(name.upper(), 11, NAME_X, cy, t.text, max_w=NAME_W)[0])
        body.append(rect(BAR_X, round(cy - 3, 2), track, 6, fill=t.track))
        if share > 0:
            body.append(rect(BAR_X, round(cy - 3, 2), round(max(track * share, 2), 2), 6, fill=tone))
        body.append(word(f"{share * 100:.1f}%", 11, W - PAD, cy, t.text, "end")[0])
    return Doc(W, H, languages.alt_text(items)).render("".join(body))


def activity(cal: stats.Calendar, theme: str) -> str:
    """Monthly contributions as red columns; the busiest month in timing purple, labeled."""
    t, tone = THEMES[theme], accent("red", theme)
    months = cal.months(12)
    peak = max(count for _, count in months)
    top_value = stats.nice_max(peak)
    left, right, top, base = 44, W - PAD, 54, 162
    slot = (right - left) / len(months)
    bar_w = min(16, slot * 0.6)
    body = frame(theme, "Contributions per month", "last 12 months")
    for tick in (0, top_value // 2, top_value):
        y = base - (base - top) * tick / top_value
        body.append(rect(left, round(y - 0.5, 2), right - left, 1, fill=t.track))
        body.append(word(f"{tick:,}", 9, left - 8, y, t.muted, "end")[0])
    halo = f' stroke="{t.surface}" stroke-width="3" stroke-linejoin="round" paint-order="stroke"'
    peak_drawn = False
    for i, (first_day, count) in enumerate(months):
        cx = left + slot * (i + 0.5)
        if count:
            h = max((base - top) * count / top_value, 2)
            is_peak = count == peak and not peak_drawn
            body.append(rect(round(cx - bar_w / 2, 2), round(base - h, 2), round(bar_w, 2), round(h, 2),
                             fill=PURPLE[theme] if is_peak else tone))
            if is_peak:  # label the extreme only, never every bar
                body.append(word(f"{count:,}", 10.5, cx, base - h - 9, t.text, "middle", extra=halo)[0])
                peak_drawn = True
        body.append(word(stats.MONTHS[first_day.month - 1].upper(), 8.5, cx, base + 13, t.muted, "middle")[0])
    alt = ("Contributions per month, last 12 months: "
           + ", ".join(f"{stats.MONTHS[d.month - 1]} {d.year} {c}" for d, c in months)
           + f". Busiest month: {peak}.")
    return Doc(W, H, alt).render("".join(body))
