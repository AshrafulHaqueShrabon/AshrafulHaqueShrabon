#!/usr/bin/env python3
"""Vendor a font's glyph outlines as JSON so the name banner can draw text as paths.

Developer tool, run once per font: builds and workflows never need it, and
build.py stays standard-library only. Needs fontTools and uharfbuzz:

    pip install fonttools uharfbuzz
    python scripts/dev/vendor_font.py "MonaSans[wdth,wght].ttf" --axis wght=800 --axis wdth=125 \
        --out assets/fonts/title-sans-800-125.json

If the font's license reserves a font name (OFL "Reserved Font Name"), give the
JSON a neutral file name: it is a modified version of the font.

SVG images embedded in a README (<img>) can't load web fonts, and system fonts
differ between viewers, so the banner is drawn from these outlines instead:
identical everywhere. Output: printable ASCII and a few typographic characters, absolute integer path commands
(M/L/Q/C/Z, y up, font units), advance widths and pair kerning.
"""

from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path

try:
    import uharfbuzz as hb
    from fontTools.pens.basePen import BasePen
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
except ImportError:  # pragma: no cover - developer tool
    sys.exit("needs fontTools and uharfbuzz: pip install fonttools uharfbuzz")

# Printable ASCII plus the typographic characters the cards use (dashes, quotes, ellipsis, ·, ×).
CHARS = "".join(chr(c) for c in range(0x20, 0x7F)) + "–—‘’“”…·×"


class CommandPen(BasePen):
    """Absolute M/L/Q/C/Z commands with integer coordinates (no H/V shortcuts)."""

    def __init__(self, glyphset):
        super().__init__(glyphset)
        self.parts: list[str] = []

    def _pt(self, *points) -> str:
        return " ".join(f"{round(x)} {round(y)}" for x, y in points)

    def _moveTo(self, p):
        self.parts.append("M" + self._pt(p))

    def _lineTo(self, p):
        self.parts.append("L" + self._pt(p))

    def _qCurveToOne(self, p1, p2):
        self.parts.append("Q" + self._pt(p1, p2))

    def _curveToOne(self, p1, p2, p3):
        self.parts.append("C" + self._pt(p1, p2, p3))

    def _closePath(self):
        self.parts.append("Z")

    def _endPath(self):
        pass


def instance(path: Path, settings: dict[str, float]) -> TTFont:
    """Static instance of a variable font; unspecified axes keep their default."""
    font = TTFont(str(path))
    if "fvar" in font:
        axes = {a.axisTag: a for a in font["fvar"].axes}
        unknown = set(settings) - set(axes)
        if unknown:
            sys.exit(f"axes not in this font: {', '.join(sorted(unknown))} (has {', '.join(axes)})")
        location = {tag: settings.get(tag, axis.defaultValue) for tag, axis in axes.items()}
        font = instancer.instantiateVariableFont(font, location)
    return font


def axis_setting(text: str) -> tuple[str, float]:
    tag, _, value = text.partition("=")
    try:
        return tag.strip(), float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected TAG=VALUE, e.g. wght=800, got {text!r}") from None


def kerning(font: TTFont, chars: str) -> dict[str, int]:
    """Pair adjustments as HarfBuzz applies them (GPOS or kern), ligatures off."""
    buffer = io.BytesIO()
    font.save(buffer)
    hb_font = hb.Font(hb.Face(buffer.getvalue()))
    features = {"kern": True, "liga": False, "clig": False, "calt": False, "dlig": False}

    def advances(text: str) -> list[int]:
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(hb_font, buf, features)
        return [p.x_advance for p in buf.glyph_positions]

    single = {c: advances(c)[0] for c in chars}
    out = {}
    for a in chars:
        for b in chars:
            got = advances(a + b)
            if len(got) == 2:
                delta = got[0] - single[a]
                if abs(delta) >= 2:
                    out[a + b] = delta
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("font", type=Path, help="TTF/OTF file (variable fonts are instanced)")
    parser.add_argument("--axis", type=axis_setting, action="append", default=[], metavar="TAG=VALUE",
                        help="variable-font axis setting, repeatable, e.g. --axis wght=800 --axis wdth=118")
    parser.add_argument("--out", type=Path, required=True, help="JSON file to write")
    parser.add_argument("--source", default="", help="where the font came from (recorded in the JSON)")
    args = parser.parse_args()

    settings = dict(args.axis)
    font = instance(args.font, settings)
    cmap = font.getBestCmap()
    glyphset = font.getGlyphSet()
    glyphs = {}
    for char in CHARS:
        name = cmap.get(ord(char))
        if name is None:
            continue
        pen = CommandPen(glyphset)
        glyphset[name].draw(pen)
        glyphs[char] = [font["hmtx"][name][0], "".join(pen.parts)]

    os2, name_table = font["OS/2"], font["name"]
    family = name_table.getDebugName(16) or name_table.getDebugName(1)
    data = {
        "family": family,
        "axes": settings,
        "upm": font["head"].unitsPerEm,
        "ascender": os2.sTypoAscender,
        "descender": os2.sTypoDescender,
        "cap_height": getattr(os2, "sCapHeight", 0) or 0,
        "italic_angle": font["post"].italicAngle,   # degrees, negative leans right
        "license": "SIL Open Font License 1.1 (see the OFL-*.txt file next to this one)",
        "copyright": name_table.getDebugName(0),
        "source": args.source,
        "glyphs": glyphs,
        "kern": kerning(font, "".join(glyphs)),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {args.out}: {len(glyphs)} glyphs, {len(data['kern'])} kerning pairs, "
          f"{args.out.stat().st_size // 1024} KiB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
