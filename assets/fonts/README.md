# Fonts

Glyph outlines used to draw the name banner (`scripts/sections/banner.py`) and,
with the F1 design, every title, label and number in the images
(`scripts/sections/f1.py`). README images can't load web fonts, so the text is
drawn as vector paths from these files and looks the same for every visitor.

| File | Typeface | License |
|---|---|---|
| `title-sans-800-125.json` | Mona Sans, weight 800, width 125 (ExtraBold Expanded), GitHub's open-source typeface: printable ASCII plus – — ‘ ’ “ ” … · × | SIL Open Font License 1.1, [OFL-MonaSans.txt](OFL-MonaSans.txt) |

Extracted from the variable font in [google/fonts](https://github.com/google/fonts)
with `scripts/dev/vendor_font.py` (the JSON records its source and axis
settings). It is derived from the font, so it stays under the same license.
The license reserves the name "Mona" for the original font, so this derived
file has a neutral name.
