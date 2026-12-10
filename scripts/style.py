"""Design tokens for the README images: GitHub's own fonts and colors plus
one accent color, and the Red Bull Racing colors of the name banner.

Cards and buttons of the clean design use the same system font stack as
GitHub's page text, so they match it. No fonts are embedded there; layouts are
sized from the averaged text metrics below. The name banner and the F1 design
draw their text from vendored outlines instead (see fonts.py).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .svg import esc, esc_attr, num

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


@dataclass(frozen=True)
class Theme:
    name: str
    surface: str   # card / button background
    border: str
    text: str
    muted: str
    track: str     # empty part of bars, hairlines


THEMES = {
    # Values follow GitHub's own light and dark UI colors (Primer).
    "light": Theme("light", "#F6F8FA", "#D1D9E0", "#1F2328", "#59636E", "#E6EAEF"),
    "dark": Theme("dark", "#151B23", "#3D444D", "#F0F6FC", "#9198A1", "#262C36"),
}

ACCENTS = {
    # Primer "done" purple and "accent" blue, plus the original amber and green.
    "purple": {"light": "#8250DF", "dark": "#AB7DF8"},
    "blue": {"light": "#0969DA", "dark": "#4493F8"},
    "amber": {"light": "#9A6700", "dark": "#FFB000"},
    "green": {"light": "#1A7F37", "dark": "#3FB950"},
    # Red Bull red (Pantone 192 C), lifted in dark mode like the name banner's surname.
    "red": {"light": "#E4002B", "dark": "#FF2E4D"},
    # Red Bull Racing: F1's team blue for the team, lifted in dark mode like the banner's name. The F1
    # design adds the livery's navy panels with red and yellow accents (sections/f1.py).
    "redbull": {"light": "#3671C6", "dark": "#4C8BE3"},
}

# Name banner in Red Bull Racing colors: the car's matte navy, the logo's red (Pantone 192 C) and
# yellow (Pantone Yellow 012 C). In dark mode the navy becomes Red Bull's lighter racing blue and
# the red is lifted, so both stay readable on GitHub's dark background (≥ 5:1).
RACING = {
    "light": {"name": "#1E2B57", "surname": "#E4002B", "badge": "#FFD700", "badge_text": "#1E2B57"},
    "dark": {"name": "#4C8BE3", "surname": "#FF2E4D", "badge": "#FFD700", "badge_text": "#1E2B57"},
}


def accent(name: str, theme: str) -> str:
    return ACCENTS[name][theme]


def blend(color: str, other: str, amount: float) -> str:
    """Mix two #RRGGBB colors; amount=1 gives `other`."""
    a = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * amount):02X}" for x, y in zip(a, b))


# ── text widths ────────────────────────────────────────────────────────────
# Advance widths in 1/1000 em for U+0020..U+007E, averaged over the fonts
# behind SANS on most systems (Segoe UI, Arial, Noto Sans). Real widths differ
# by about ±5%, which `textLength` or layout slack absorbs.
_W400 = [271, 277, 385, 598, 556, 846, 733, 215, 312, 312, 452, 613, 254, 352, 254, 346, 556, 556, 556, 556,
         556, 556, 556, 556, 556, 556, 254, 254, 613, 613, 613, 479, 956, 650, 630, 658, 718, 576, 539, 731,
         724, 294, 377, 622, 517, 879, 743, 771, 611, 771, 647, 582, 564, 713, 629, 936, 614, 595, 584, 303,
         343, 303, 575, 472, 294, 542, 586, 481, 587, 548, 312, 587, 580, 241, 241, 510, 241, 876, 580, 582,
         586, 587, 365, 468, 326, 580, 496, 744, 496, 498, 474, 339, 350, 339, 613]
_W600 = [271, 308, 461, 598, 561, 877, 729, 254, 335, 335, 456, 617, 268, 352, 268, 368, 561, 510, 561, 561,
         568, 561, 562, 555, 561, 562, 286, 286, 617, 617, 617, 511, 942, 695, 666, 660, 726, 582, 554, 733,
         741, 319, 428, 666, 555, 900, 767, 777, 626, 777, 668, 587, 581, 727, 653, 959, 651, 623, 592, 332,
         365, 332, 617, 461, 328, 561, 615, 513, 615, 559, 355, 615, 617, 281, 281, 567, 281, 919, 617, 609,
         615, 615, 404, 495, 376, 617, 544, 797, 545, 544, 484, 372, 370, 372, 617]
_EXTRA = {"·": 280, "–": 519, "—": 1000, "’": 230, "…": 865, "•": 380, "×": 615}


MONO_ADVANCE = 0.602   # em per character: SF Mono, Menlo, Liberation Mono, DejaVu Sans Mono (Consolas is narrower)


def mono_width(text: str, size: float) -> float:
    """Rendered width of `text` in MONO at `size` px: every character has the same advance."""
    return len(text) * MONO_ADVANCE * size


def text_width(text: str, size: float, weight: int = 400) -> float:
    """Estimated rendered width of `text` in SANS at `size` px."""
    table = _W600 if weight >= 600 else _W400
    units = 0
    for ch in text:
        code = ord(ch)
        units += table[code - 0x20] if 0x20 <= code < 0x7F else _EXTRA.get(ch, 640)
    return units * size / 1000


@dataclass
class Doc:
    width: float
    height: float
    title: str
    css: list[str] = field(default_factory=list)

    def render(self, body: str) -> str:
        style = f".s{{font-family:{SANS}}}.m{{font-family:{MONO}}}" + "".join(self.css)
        w, h = num(self.width), num(self.height)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                f'role="img" aria-label="{esc_attr(self.title)}"><title>{esc(self.title)}</title>'
                f"<style>{style}</style>{body}</svg>\n")
