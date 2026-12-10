"""GitHub stats cards: overview numbers, contribution streak, contributions per month.

All cards share one frame (400×200, GitHub's surface and border) so two sit
side by side in the README column and stack on phones. Numbers are stat
tiles (label, then value); the monthly chart is one series in the accent, so
it needs no legend. README images can't show tooltips, so every value is also
in each image's alt text.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta

from ..style import THEMES, Doc, accent
from ..svg import esc, group, num, rect

W, H = 400, 200
PAD = 20

GLYPHS = {  # 16×16 line icons, drawn for this project
    "commits": '<circle cx="8" cy="8" r="2.75"/><path d="M1 8h4.25M10.75 8H15"/>',
    "pull_requests": ('<circle cx="4" cy="3.5" r="1.75"/><circle cx="4" cy="12.5" r="1.75"/>'
                      '<circle cx="12" cy="12.5" r="1.75"/><path d="M4 5.25v5.5M12 10.75V6.25a2 2 0 0 0-2-2H7.25"/>'
                      '<path d="M8.75 2.5L7 4.25 8.75 6"/>'),
    "issues": '<circle cx="8" cy="8" r="6.25"/><circle cx="8" cy="8" r="1.1" fill="currentColor"/>',
    "stars": '<path d="M8 1.6l1.95 3.95 4.35.63-3.15 3.07.74 4.33L8 11.53l-3.89 2.05.74-4.33L1.7 6.18l4.35-.63z"/>',
    "repositories": ('<path d="M3 13V3.25C3 2.56 3.56 2 4.25 2H13v9.5H4.5A1.5 1.5 0 0 0 3 13zm0 0a1.5 1.5 0 0 0 '
                     '1.5 1.5H13"/><path d="M6 5h4"/>'),
    "followers": ('<circle cx="6" cy="5" r="2.5"/><path d="M1.5 14c0-2.5 2-4.25 4.5-4.25s4.5 1.75 4.5 4.25"/>'
                  '<path d="M11 2.75a2.25 2.25 0 0 1 0 4.5M12.5 9.9c1.25.55 2 1.95 2 4.1"/>'),
    "contributions": '<path d="M1 8.5h3l2-5.5 4 10 2-4.5h3"/>',
    "current": ('<path d="M8 15c-2.9 0-5-1.95-5-4.7C3 7.1 6.1 6.1 6.1 2c2.2 1.1 3.4 3.1 3.4 5 .8-.45 1.3-1.4 '
                '1.35-2.45C12.3 5.9 13 7.9 13 10.3 13 13.05 10.9 15 8 15z"/>'),
    "longest": ('<path d="M4.75 2h6.5v3.75a3.25 3.25 0 0 1-6.5 0zM4.75 3.25H2.5c0 1.9 1 3 2.6 3.2M11.25 3.25h2.25'
                'c0 1.9-1 3-2.6 3.2M8 9v3M5.5 14.25h5M6.5 12h3"/>'),
}
LABELS = {"commits": "Commits", "pull_requests": "Pull requests", "issues": "Issues", "stars": "Stars earned",
          "repositories": "Repositories", "followers": "Followers"}
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


# ── shared pieces ──────────────────────────────────────────────────────────

def fmt(n: int) -> str:
    """1,284 in full; 12.9K / 3.4M from ten thousand up (stat-tile convention)."""
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}".rstrip("0").rstrip(".") + "M"
    if n >= 10_000:
        return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "K"
    return f"{n:,}"


def text(x: float, y: float, content: str, size: float, fill: str, weight: int = 400, anchor: str = "start",
         extra: str = "") -> str:
    """One line of (already escaped) text, vertically centered on y."""
    anchor_attr = "" if anchor == "start" else f' text-anchor="{anchor}"'
    return (f'<text class="s" x="{num(x)}" y="{num(y)}" dominant-baseline="central" font-size="{num(size)}" '
            f'font-weight="{weight}" fill="{fill}"{anchor_attr}{extra}>{content}</text>')


def glyph(name: str, x: float, y: float, color: str) -> str:
    return group(GLYPHS[name], transform=f"translate({num(x)} {num(y)})", fill="none", stroke=color,
                 color=color, stroke_width=1.5, stroke_linecap="round", stroke_linejoin="round")


def frame(theme: str, title: str, caption: str = "") -> list[str]:
    t = THEMES[theme]
    parts = [rect(0.5, 0.5, W - 1, H - 1, rx=6, fill=t.surface, stroke=t.border),
             text(PAD, 28, esc(title), 14, t.text, 600)]
    if caption:
        parts.append(text(W - PAD, 28, esc(caption), 12, t.muted, anchor="end"))
    return parts


def placeholder(theme: str, title: str) -> str:
    t = THEMES[theme]
    body = frame(theme, title) + [text(W / 2, H / 2 + 8, "appears after the first daily update", 12.5, t.muted,
                                       anchor="middle")]
    return Doc(W, H, f"{title}: available after the first daily update").render("".join(body))


# ── calendar maths ─────────────────────────────────────────────────────────

@dataclass
class Streak:
    length: int = 0
    start: date | None = None
    end: date | None = None


@dataclass
class Calendar:
    start: date
    counts: list[int]

    @classmethod
    def from_data(cls, data: dict) -> "Calendar":
        cal = data.get("calendar") or {}
        return cls(date.fromisoformat(cal.get("start", "1970-01-01")), list(cal.get("counts", [])))

    @property
    def today(self) -> date:
        return self.start + timedelta(days=max(len(self.counts) - 1, 0))

    def day(self, i: int) -> date:
        return self.start + timedelta(days=i)

    def total(self) -> int:
        return sum(self.counts)

    def longest(self) -> Streak:
        best, run_start = Streak(), None
        for i, n in enumerate(self.counts):
            if n > 0:
                run_start = i if run_start is None else run_start
                if i - run_start + 1 > best.length:
                    best = Streak(i - run_start + 1, self.day(run_start), self.day(i))
            else:
                run_start = None
        return best

    def current(self) -> Streak:
        """Days in a row up to today, or up to yesterday while today is still empty."""
        i = len(self.counts) - 1
        if i >= 0 and self.counts[i] == 0:
            i -= 1
        end = i
        while i >= 0 and self.counts[i] > 0:
            i -= 1
        length = end - i
        return Streak(length, self.day(i + 1), self.day(end)) if length > 0 else Streak()

    def months(self, n: int = 12) -> list[tuple[date, int]]:
        """(first day of month, contributions) for the last n months, oldest first."""
        out: dict[tuple[int, int], int] = {}
        year, month = self.today.year, self.today.month
        keys = []
        for _ in range(n):
            keys.append((year, month))
            year, month = (year, month - 1) if month > 1 else (year - 1, 12)
        for key in keys:
            out[key] = 0
        for i, count in enumerate(self.counts):
            d = self.day(i)
            if (d.year, d.month) in out:
                out[(d.year, d.month)] += count
        return [(date(y, m, 1), out[(y, m)]) for y, m in reversed(keys)]


def span(start: date, end: date, today: date) -> str:
    """Compact date range: 'Jun 1 – Aug 3, 2026', 'Dec 1 – today', 'Dec 2025 – Jan 2026'."""
    def short(d: date) -> str:
        return f"{MONTHS[d.month - 1]} {d.day}"
    if start == end:
        return "today" if end == today else f"{short(end)}, {end.year}"
    if end == today:
        return f"{short(start)} – today" if start.year == end.year else f"{short(start)}, {start.year} – today"
    if start.year == end.year:
        return f"{short(start)} – {short(end)}, {end.year}"
    return f"{MONTHS[start.month - 1]} {start.year} – {MONTHS[end.month - 1]} {end.year}"


# ── cards ──────────────────────────────────────────────────────────────────

def overview(stats: dict, hidden: list[str], theme: str, accent_name: str) -> str:
    t, tone = THEMES[theme], accent(accent_name, theme)
    keys = [k for k in LABELS if k not in hidden]
    cols = 2 if len(keys) == 4 else min(3, len(keys))
    rows = math.ceil(len(keys) / cols)
    col_w = (W - 2 * PAD) / cols
    pitch = 70
    top = 56 if rows > 1 else 56 + pitch / 2
    body = frame(theme, "Overview", "all time")
    for i, key in enumerate(keys):
        x, y = PAD + (i % cols) * col_w, top + (i // cols) * pitch
        body.append(glyph(key, x, y, tone))
        body.append(text(x + 23, y + 8, LABELS[key], 12.5, t.muted))
        body.append(text(x, y + 37, fmt(int(stats.get(key, 0))), 26, t.text, 600))
    alt = "GitHub overview (all time): " + ", ".join(f"{LABELS[k]} {fmt(int(stats.get(k, 0)))}" for k in keys)
    return Doc(W, H, alt).render("".join(body))


def streak(cal: Calendar, created: str, theme: str, accent_name: str) -> str:
    t, tone = THEMES[theme], accent(accent_name, theme)
    today = cal.today
    since = date.fromisoformat(created) if created else cal.start
    cur, best = cal.current(), cal.longest()
    columns = [
        ("contributions", fmt(cal.total()), "", "Total contributions", f"Since {MONTHS[since.month - 1]} {since.year}"),
        ("current", fmt(cur.length), " day" if cur.length == 1 else " days", "Current streak",
         span(cur.start, cur.end, today) if cur.length else "–"),
        ("longest", fmt(best.length), " day" if best.length == 1 else " days", "Longest streak",
         span(best.start, best.end, today) if best.length else "–"),
    ]
    body = frame(theme, "Contribution streak")
    col_w = (W - 2 * PAD) / 3
    for i, (icon, value, unit, label, when) in enumerate(columns):
        cx = PAD + col_w * (i + 0.5)
        body.append(glyph(icon, cx - 8, 58, tone))
        unit_svg = f'<tspan font-size="14" font-weight="400" fill="{t.muted}">{esc(unit)}</tspan>' if unit else ""
        body.append(text(cx, 106, esc(value) + unit_svg, 28, t.text, 600, "middle"))
        body.append(text(cx, 140, esc(label), 12.5, t.text, anchor="middle"))
        body.append(text(cx, 160, esc(when), 11.5, t.muted, anchor="middle"))
    alt = (f"Contribution streak: {fmt(cal.total())} total contributions since {since.isoformat()}; "
           f"current streak {cur.length} days; longest streak {best.length} days"
           + (f" ({best.start.isoformat()} to {best.end.isoformat()})" if best.length else ""))
    return Doc(W, H, alt).render("".join(body))


def nice_max(value: int) -> int:
    """Smallest even, round axis maximum ≥ value (so the midline tick is a whole number)."""
    for k in range(0, 9):
        for m in (2, 4, 6, 8, 10, 12, 16, 20, 24, 30, 40, 50, 60, 80):
            if m * 10 ** k >= value and m * 10 ** k >= 4:
                return m * 10 ** k
    return value


def activity(cal: Calendar, theme: str, accent_name: str) -> str:
    t, tone = THEMES[theme], accent(accent_name, theme)
    months = cal.months(12)
    peak = max(count for _, count in months)
    top_value = nice_max(peak)
    left, right, top, base = 48, W - PAD, 60, 160
    slot = (right - left) / len(months)
    bar_w = min(16, slot * 0.6)
    body = frame(theme, "Contributions per month", "last 12 months")
    for tick in (0, top_value // 2, top_value):
        y = base - (base - top) * tick / top_value
        body.append(rect(left, round(y - 0.5, 2), right - left, 1, fill=t.track))
        body.append(text(left - 8, y, f"{tick:,}", 10.5, t.muted, anchor="end",
                         extra=' style="font-variant-numeric:tabular-nums"'))
    peak_drawn = False
    for i, (first_day, count) in enumerate(months):
        cx = left + slot * (i + 0.5)
        if count:
            h = max((base - top) * count / top_value, 2)
            x0, y0, r = cx - bar_w / 2, base - h, min(4, h, bar_w / 2)
            body.append(f'<path d="M{num(x0)} {num(base)}V{num(y0 + r)}Q{num(x0)} {num(y0)} {num(x0 + r)} {num(y0)}'
                        f'H{num(x0 + bar_w - r)}Q{num(x0 + bar_w)} {num(y0)} {num(x0 + bar_w)} {num(y0 + r)}'
                        f'V{num(base)}Z" fill="{tone}"/>')
            if count == peak and not peak_drawn:  # label the extreme only, never every bar
                halo = f' stroke="{t.surface}" stroke-width="4" stroke-linejoin="round" paint-order="stroke"'
                body.append(text(cx, y0 - 9, f"{count:,}", 11, t.text, 600, "middle", extra=halo))
                peak_drawn = True
        body.append(text(cx, base + 16, MONTHS[first_day.month - 1], 10.5, t.muted, anchor="middle"))
    alt = ("Contributions per month, last 12 months: "
           + ", ".join(f"{MONTHS[d.month - 1]} {d.year} {c}" for d, c in months))
    return Doc(W, H, alt).render("".join(body))
