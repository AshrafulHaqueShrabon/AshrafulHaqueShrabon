"""Text as vector paths, from glyph outlines vendored in assets/fonts/.

An SVG shown through <img> (every README image) can't load web fonts, and
system fonts differ between viewers. The name banner therefore draws its text
from outlines extracted once by scripts/dev/vendor_font.py: it looks the same
everywhere, and the build stays standard-library only.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import cache

from . import ROOT
from .svg import num

FONT_DIR = ROOT / "assets" / "fonts"
_TOKENS = re.compile(r"[MLQCZ]|-?\d+")


@cache
def load(name: str) -> dict:
    return json.loads((FONT_DIR / f"{name}.json").read_text(encoding="utf-8"))


def missing(name: str, text: str) -> str:
    """Characters of `text` the vendored font doesn't cover ('' if none)."""
    glyphs = load(name)["glyphs"]
    return "".join(sorted({ch for ch in text if ch not in glyphs}))


@dataclass
class Run:
    d: str          # path data, already placed in the image's coordinates
    width: float    # advance width of the whole run
    top: float      # highest ink point (SVG y, smaller is higher)
    bottom: float   # lowest ink point
    left: float     # leftmost / rightmost ink (italics lean past the advance width)
    right: float


def shape(name: str, text: str, size: float, x: float, baseline: float, tracking: float = 0) -> Run:
    """Lay out `text` on one line: kerning from the font, `tracking` px between letters."""
    font = load(name)
    scale = size / font["upm"]
    glyphs, kern = font["glyphs"], font["kern"]
    parts: list[str] = []
    pen = x
    top, bottom = baseline, baseline
    left, right = x, x
    prev = None
    for ch in text:
        if ch not in glyphs:
            continue  # callers check missing() first and fall back to system text
        if prev is not None:
            pen += kern.get(prev + ch, 0) * scale + tracking
        advance, outline = glyphs[ch]
        coords: list[float] = []
        after_number = False
        for token in _TOKENS.findall(outline):
            if token.isalpha():
                parts.append(token)
                after_number = False
                continue
            coords.append(float(token))
            if len(coords) == 2:  # (x, y) in font units, y up → image coordinates, y down
                gx, gy = pen + coords[0] * scale, baseline - coords[1] * scale
                top, bottom = min(top, gy), max(bottom, gy)
                left, right = min(left, gx), max(right, gx)
                parts.append(f"{' ' if after_number else ''}{num(gx)} {num(gy)}")
                after_number = True
                coords.clear()
        pen += advance * scale
        prev = ch
    return Run("".join(parts), pen - x, top, bottom, left, right)


def cap_height(name: str, size: float) -> float:
    font = load(name)
    return font["cap_height"] * size / font["upm"]
