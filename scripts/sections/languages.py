"""Top languages card: a ranked list of shares, one bar per language.

Data comes from the daily workflow (owned, non-fork repositories, by bytes of
code). Every bar uses the accent on a 0–100 % track: the names say which
language is which, so no colors need telling apart (GitHub's own language
colors put Python and TypeScript, for instance, in nearly the same blue).
"""

from __future__ import annotations

from ..style import THEMES, Doc, accent, text_width
from ..svg import esc, rect
from .stats import H, PAD, W, frame, placeholder, text

NAME_W = 104                     # room for the language name
BAR_X, BAR_R = PAD + NAME_W + 8, W - PAD - 52
BAR_H = 6


def shares(languages: list[list], top: int, exclude: list[str]) -> list[tuple[str, float, str | None]]:
    """[(name, share, color)] for the top languages, plus "Other" for the rest."""
    skip = {e.lower() for e in exclude}
    langs = []
    for entry in languages:  # [name, bytes, color] as cached by the live job
        name, size = entry[0], entry[1]
        color = entry[2] if len(entry) > 2 else None
        if name.lower() not in skip and size > 0:
            langs.append((name, size, color))
    total = sum(size for _, size, _ in langs)
    if not total:
        return []
    out = [(name, size / total, color) for name, size, color in langs[:top]]
    rest = 1 - sum(share for _, share, _ in out)
    if rest >= 0.005:
        out.append(("Other", rest, None))
    return out


def alt_text(items: list[tuple[str, float, str | None]]) -> str:
    return "Top languages by code size: " + ", ".join(f"{name} {share * 100:.1f}%" for name, share, _ in items)


def _fit(name: str, size: float) -> str:
    if text_width(name, size) <= NAME_W:
        return name
    while name and text_width(name + "…", size) > NAME_W:
        name = name[:-1]
    return name + "…"


def render(items: list[tuple[str, float, str | None]], theme: str, accent_name: str = "purple") -> str:
    if not items:
        return placeholder(theme, "Top languages")
    t, tone = THEMES[theme], accent(accent_name, theme)
    body = frame(theme, "Top languages", "by code size")
    top, bottom = 54, H - 18
    pitch = min(24, (bottom - top) / len(items))
    start = top + ((bottom - top) - pitch * len(items)) / 2   # center the list in the card
    track = BAR_R - BAR_X
    for i, (name, share, _) in enumerate(items):
        cy = start + pitch * (i + 0.5)
        body.append(text(PAD, cy, esc(_fit(name, 13)), 13, t.text))
        body.append(rect(BAR_X, cy - BAR_H / 2, track, BAR_H, rx=BAR_H / 2, fill=t.track))
        if share > 0:
            body.append(rect(BAR_X, cy - BAR_H / 2, round(max(track * share, BAR_H), 2), BAR_H, rx=BAR_H / 2, fill=tone))
        body.append(text(W - PAD, cy, f"{share * 100:.1f}%", 12.5, t.text, anchor="end",
                         extra=' style="font-variant-numeric:tabular-nums"'))
    return Doc(W, H, alt_text(items)).render("".join(body))
