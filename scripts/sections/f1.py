"""F1 design (`display.design = "f1"`): racing-style headings, buttons, skill labels and stats cards.

Everything is lettered in the name banner's typeface, drawn from the vendored
outlines. Headings carry a quiet gray section number and link buttons stay
neutral; the stats cards look like F1 timing screens in the accent color
(`display.accent`): title tabs and bars in the accent, navy (light mode) or white
(dark mode) titles, and F1 timing purple for record values (longest streak,
busiest month). Boxes are straight rectangles with square corners. Sizes, data and alt text match the
clean design, so only the look changes.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date

from .. import fonts
from ..style import RACING, THEMES, Doc, accent, mono_width, text_width
from ..svg import esc, group, num, rect
from . import buttons, languages, skills, stats
from .banner import FONT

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
    """Body of a button: a plain rectangle with a hairline border."""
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

HEAD_H = 32
NUMBER_SIZE, NUMBER_GAP = 15, 12     # the section number: smaller than the title, in muted gray


def heading(number: int, title: str, theme: str) -> str:
    """Section title: a quiet gray section number, then the title in capitals."""
    number_svg, number_w = word(f"{number:02d}", NUMBER_SIZE, 0, HEAD_H / 2, THEMES[theme].muted)
    x = number_w + NUMBER_GAP
    title_svg, width = word(title.upper(), 21, x, HEAD_H / 2, ink(theme))
    return Doc(round(x + width + 3.5), HEAD_H, title).render(number_svg + title_svg)


GROUP_SIZE, GROUP_PAD = 12, 16   # skill row label: font size, space before the row's first icon


def _group_text(title: str) -> str:
    return f"> {title.lower()}"


def group_title_width(title: str) -> int:
    """Width of a skill row label, including the space before the row's first icon."""
    return round(mono_width(_group_text(title), GROUP_SIZE) + GROUP_PAD + 0.5)


def group_title(title: str, theme: str, width: int | None = None) -> str:
    """'> languages' in the system monospace font, lowercase and muted, like the skill rows
    of the first README; as tall as a skill icon so it lines up with the row.

    Give every row the same `width` and the icons start in one column, as in a table.
    """
    t = THEMES[theme]
    label = (f'<text class="m" x="0" y="{num(skills.TILE / 2)}" dominant-baseline="central" '
             f'font-size="{GROUP_SIZE}" fill="{t.muted}">{esc(_group_text(title))}</text>')
    return Doc(width or group_title_width(title), skills.TILE, title).render(label)


BTN_ICON_X, BTN_TEXT_X, BTN_SIZE = 12, 38, 11   # one label size for all: HACKERRANK, the longest, fits


def button(glyph: str, label: str, theme: str, alt: str, site: str = "") -> str:
    """Neutral link button: the site's logo (or a line icon), the label in capitals and a gray chevron."""
    t = THEMES[theme]
    w, h = buttons.WIDTH, buttons.HEIGHT
    mid = h / 2
    brand = buttons.logo(site, theme) if site else None
    if brand:
        view_box, inner = brand
        icon = (f'<svg x="{BTN_ICON_X}" y="{num(mid - 9)}" width="18" height="18" viewBox="{view_box}">'
                f'{inner}</svg>')
    else:
        icon = group(buttons.GLYPHS[glyph], transform=f"translate({BTN_ICON_X + 1} {num(mid - 8)})", fill="none",
                     stroke=t.text, stroke_width=1.6, stroke_linecap="round", stroke_linejoin="round")
    chevron_x = w - 17
    label_svg, _ = word(label.upper(), BTN_SIZE, BTN_TEXT_X, mid, t.text, max_w=chevron_x - 6 - BTN_TEXT_X)
    chevron = chevron_path(chevron_x, mid, 4.5, t.muted)
    return Doc(w, h, alt).render(outline(w, h, theme) + icon + label_svg + chevron)


# ── stats cards ────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Panel:
    """Colors of one stats card."""
    surface: str
    border: str
    text: str
    muted: str
    track: str       # empty bar background, unranked position boxes, grid lines
    tab: str         # title tab, white lettering on it
    bar: str         # bars and team-color marks
    lead: str        # the leader's position box
    lead_text: str
    best: str        # F1 timing purple: the overall best
    livery: tuple[tuple[str, float], ...] = ()   # stripe along the bottom edge: (color, share of the width)


# Red Bull Racing (`display.accent = "redbull"`): dark livery-navy panels in both color modes, like F1
# broadcast graphics; F1's Red Bull team blue for tabs and bars; the logo's red and yellow only as accents.
RBR_NAVY, RBR_BLUE, RBR_SKY = "#141E44", "#3671C6", "#4C8BE3"
RBR_RED, RBR_YELLOW = "#FF2E4D", "#FFD700"


def panel(theme: str, hue: str) -> Panel:
    if hue == "redbull":
        return Panel(surface=RBR_NAVY, border="#2B3A6E", text=WHITE, muted="#A6B3DA", track="#26346A",
                     tab=RBR_BLUE, bar=RBR_SKY, lead=RBR_YELLOW, lead_text=RACING["light"]["name"],
                     best="#B98CFF", livery=((RBR_BLUE, 0.84), (RBR_RED, 0.08), (RBR_YELLOW, 0.08)))
    t = THEMES[theme]
    return Panel(surface=t.surface, border=t.border, text=t.text, muted=t.muted, track=t.track,
                 tab=solid(hue), bar=accent(hue, theme), lead=solid(hue), lead_text=WHITE, best=PURPLE[theme])


TAB_H = 24
FLAG_COLS, FLAG_ROWS, FLAG_SQ = 8, 6, 4     # checkered flag in the top-right corner, fading to the left
TITLES = {"Overview": "Career stats", "Top languages": "Language standings"}   # F1 broadcast wording


def solid(hue: str) -> str:
    """Accent fill behind white lettering: the light-mode shade in both modes, which keeps white text
    above 4.5:1 for every accent (purple 5.1, blue 5.2, green 5.1, red 4.9, amber 4.9, redbull 4.9)."""
    return accent(hue, "light")


def checkered(p: Panel) -> str:
    """A small chequered flag in the card's top-right corner; its squares fade out to the left."""
    x0, parts = W - 0.5 - FLAG_COLS * FLAG_SQ, []
    for c in range(FLAG_COLS):
        squares = "".join(f"M{num(x0 + c * FLAG_SQ)} {num(0.5 + r * FLAG_SQ)}h{FLAG_SQ}v{FLAG_SQ}h-{FLAG_SQ}Z"
                          for r in range(FLAG_ROWS) if (r + c) % 2 == 0)
        parts.append(f'<path d="{squares}" fill="{p.text}" opacity="{num(0.08 + 0.5 * (c + 1) / FLAG_COLS)}"/>')
    return "".join(parts)


def frame(p: Panel, title: str, caption: str = "") -> list[str]:
    """Card like a timing-screen panel: title tab, caption, chequered flag, livery stripe."""
    card = rect(0.5, 0.5, W - 1, H - 1, fill=p.surface, stroke=p.border)
    label, width = word(TITLES.get(title, title).upper(), 11.5, 12, TAB_H / 2 + 0.5, WHITE)
    parts = [card, rect(0.5, 0.5, 12 + width + 12, TAB_H, fill=p.tab), label, checkered(p)]
    if caption:
        flag_left = W - 0.5 - FLAG_COLS * FLAG_SQ
        parts.append(word(caption.upper(), 9.5, flag_left - 10, TAB_H / 2 + 0.5, p.muted, "end")[0])
    x = 1.0
    for color, share in p.livery:
        w = (W - 2) * share
        parts.append(rect(round(x, 2), H - 4, round(w, 2), 3, fill=color))
        x += w
    return parts


def placeholder(theme: str, title: str, hue: str) -> str:
    p = panel(theme, hue)
    message, _ = word("APPEARS AFTER THE FIRST DAILY UPDATE", 10, W / 2, H / 2 + 8, p.muted, "middle")
    return Doc(W, H, f"{title}: available after the first daily update").render("".join(frame(p, title)) + message)


def overview(data: dict, hidden: list[str], theme: str, hue: str) -> str:
    """Career stats: each number with a team-color bar, like a driver's career card."""
    p = panel(theme, hue)
    keys = [k for k in stats.LABELS if k not in hidden]
    cols = 2 if len(keys) == 4 else min(3, len(keys))
    rows = math.ceil(len(keys) / cols)
    col_w = (W - 2 * PAD) / cols
    pitch = 70
    top = 48 if rows > 1 else 48 + pitch / 2
    body = frame(p, "Overview", "all time")
    for i, key in enumerate(keys):
        x, y = PAD + (i % cols) * col_w, top + (i // cols) * pitch
        body.append(word(stats.LABELS[key].upper(), 9.5, x, y + 7, p.muted, max_w=col_w - 12)[0])
        body.append(rect(x, y + 21, 4, 18, fill=p.bar))                     # team-color bar
        body.append(word(stats.fmt(int(data.get(key, 0))), 26, x + 12, y + 30, p.text, max_w=col_w - 20)[0])
    alt = "GitHub overview (all time): " + ", ".join(
        f"{stats.LABELS[k]} {stats.fmt(int(data.get(k, 0)))}" for k in keys)
    return Doc(W, H, alt).render("".join(body))


def streak(cal: stats.Calendar, created: str, theme: str, hue: str) -> str:
    """Three big numbers; the longest streak in timing purple, the overall best."""
    p = panel(theme, hue)
    today = cal.today
    since = date.fromisoformat(created) if created else cal.start
    cur, best = cal.current(), cal.longest()

    def days(n: int) -> str:
        return "day" if n == 1 else "days"

    columns = [
        (stats.fmt(cal.total()), "", "Total contributions", f"Since {stats.MONTHS[since.month - 1]} {since.year}",
         p.text),
        (stats.fmt(cur.length), days(cur.length), "Current streak",
         stats.span(cur.start, cur.end, today) if cur.length else "–", p.text),
        (stats.fmt(best.length), days(best.length), "Longest streak",
         stats.span(best.start, best.end, today) if best.length else "–", p.best),
    ]
    body = frame(p, "Contribution streak")
    col_w = (W - 2 * PAD) / 3
    value_y, value_size, unit_size = 94, 32, 12
    baseline = value_y + fonts.cap_height(FONT, value_size) / 2
    for i, (value, unit, label, when, color) in enumerate(columns):
        cx = PAD + col_w * (i + 0.5)
        if i:   # thin divider between the columns, like the panels of a timing screen
            body.append(rect(round(PAD + col_w * i, 2), 64, 1, 96, fill=p.track))
        _, vw = word(value, value_size, 0, 0, color)
        _, uw = word(unit.upper(), unit_size, 0, 0, color) if unit else ("", 0.0)
        gap = 5 if unit else 0
        x0 = cx - (vw + gap + uw) / 2
        body.append(word(value, value_size, x0, value_y, color)[0])
        if unit:
            unit_y = baseline - fonts.cap_height(FONT, unit_size) / 2
            body.append(word(unit.upper(), unit_size, x0 + vw + gap, unit_y, p.muted)[0])
        body.append(word(label.upper(), 10, cx, 130, p.text, "middle", max_w=col_w - 12)[0])
        body.append(word(when.upper(), 9, cx, 149, p.muted, "middle", max_w=col_w - 12)[0])
    alt = (f"Contribution streak: {stats.fmt(cal.total())} total contributions since {since.isoformat()}; "
           f"current streak {cur.length} days; longest streak {best.length} days"
           + (f" ({best.start.isoformat()} to {best.end.isoformat()})" if best.length else ""))
    return Doc(W, H, alt).render("".join(body))


STRIPE_X = PAD + 25                       # team-color stripe: the language's own GitHub color
NAME_X, NAME_W = PAD + 34, 92
BAR_X, BAR_R = NAME_X + NAME_W + 8, W - PAD - 50


def top_languages(items: list[tuple[str, float, str | None]], theme: str, hue: str) -> str:
    """Standings like an F1 timing tower: position, team stripe (the language's color), name, share."""
    if not items:
        return placeholder(theme, "Top languages", hue)
    p = panel(theme, hue)
    body = frame(p, "Top languages", "by code size")
    top, bottom = 34, H - 14
    pitch = min(22, (bottom - top) / len(items))
    start = top + ((bottom - top) - pitch * len(items)) / 2
    track = BAR_R - BAR_X
    for i, (name, share, color) in enumerate(items):
        cy = start + pitch * (i + 0.5)
        if not (name == "Other" and color is None and i == len(items) - 1):
            leader = i == 0
            body.append(rect(PAD, round(cy - 8, 2), 21, 16, fill=p.lead if leader else p.track))
            body.append(word(str(i + 1), 10, PAD + 10.5, cy, p.lead_text if leader else p.text, "middle")[0])
            body.append(rect(STRIPE_X, round(cy - 7, 2), 3, 14, fill=color or p.muted))
        body.append(word(name.upper(), 11, NAME_X, cy, p.text, max_w=NAME_W)[0])
        body.append(rect(BAR_X, round(cy - 3, 2), track, 6, fill=p.track))
        if share > 0:
            body.append(rect(BAR_X, round(cy - 3, 2), round(max(track * share, 2), 2), 6, fill=p.bar))
        body.append(word(f"{share * 100:.1f}%", 11, W - PAD, cy, p.text, "end")[0])
    return Doc(W, H, languages.alt_text(items)).render("".join(body))


def activity(cal: stats.Calendar, theme: str, hue: str) -> str:
    """Monthly contributions in the team color; the busiest month labeled, in timing purple."""
    p = panel(theme, hue)
    months = cal.months(12)
    peak = max(count for _, count in months)
    top_value = stats.nice_max(peak)
    left, right, top, base = 44, W - PAD, 52, 160
    slot = (right - left) / len(months)
    bar_w = min(16, slot * 0.6)
    body = frame(p, "Contributions per month", "last 12 months")
    for tick in (0, top_value // 2, top_value):
        y = base - (base - top) * tick / top_value
        body.append(rect(left, round(y - 0.5, 2), right - left, 1, fill=p.track))
        body.append(word(f"{tick:,}", 9, left - 8, y, p.muted, "end")[0])
    halo = f' stroke="{p.surface}" stroke-width="3" stroke-linejoin="round" paint-order="stroke"'
    peak_drawn = False
    for i, (first_day, count) in enumerate(months):
        cx = left + slot * (i + 0.5)
        if count:
            h = max((base - top) * count / top_value, 2)
            is_peak = count == peak and not peak_drawn
            body.append(rect(round(cx - bar_w / 2, 2), round(base - h, 2), round(bar_w, 2), round(h, 2),
                             fill=p.best if is_peak else p.bar))
            if is_peak:  # label the extreme only, never every bar
                body.append(word(f"{count:,}", 10.5, cx, base - h - 9, p.text, "middle", extra=halo)[0])
                peak_drawn = True
        body.append(word(stats.MONTHS[first_day.month - 1].upper(), 8.5, cx, base + 13, p.muted, "middle")[0])
    alt = ("Contributions per month, last 12 months: "
           + ", ".join(f"{stats.MONTHS[d.month - 1]} {d.year} {c}" for d, c in months)
           + f". Busiest month: {peak}.")
    return Doc(W, H, alt).render("".join(body))
