"""Assemble README.md and its static images from the config.

Static images (banner, headings, buttons, skill icons) live in assets/generated/ and are
committed; their file names end in a fingerprint of the content. Live images (GitHub stats cards, contribution game) are published
by the daily workflow to the orphan `output` branch and embedded via
raw.githubusercontent.com.
"""

from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass, field
from string import Template
from urllib.parse import quote

from . import ROOT, icons
from .config import STAT_KEYS, Config, link_parts
from .dynamic import BADGE_FILE
from .readme_text import attr, html, md_piece, md_text
from .sections import banner, buttons, f1, skills
from .sections.stats import W as CARD_WIDTH

THEMES = ("light", "dark")
GENERATED = "assets/generated"
RAW = "https://raw.githubusercontent.com/{u}/{u}/output/{name}"
BADGE_COLORS = {"purple": "8250DF", "blue": "0969DA", "amber": "9A6700", "green": "1A7F37",
                "red": "E4002B", "redbull": "3671C6"}  # white text on it
# Bottom-row badges: label, and the page it opens ({u} = username; "" = no link).
BADGES = {"views": ("Profile views", ""),
          "followers": ("Followers", "https://github.com/{u}?tab=followers"),
          "stars": ("Stars", "https://github.com/{u}?tab=repositories&sort=stargazers"),
          "repositories": ("Repositories", "https://github.com/{u}?tab=repositories"),
          "contributions": ("Contributions", ""),
          "streak": ("Current streak", "")}
GAME_NAMES = {"pacman": "Pac-Man", "breakout": "Breakout", "galaga": "Galaga", "puzzle-bobble": "Puzzle Bobble",
              "bomberman": "Bomberman", "minesweeper": "Minesweeper", "snake": "Snake"}


@dataclass
class Build:
    readme: str
    static: dict[str, str] = field(default_factory=dict)   # file name → SVG
    dynamic: list[str] = field(default_factory=list)       # names expected on the output branch


def picture(light: str, dark: str, alt: str, width: str | int, title: str = "") -> str:
    hover = f' title="{attr(title)}"' if title else ""
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{attr(dark)}">'
            f'<source media="(prefers-color-scheme: light)" srcset="{attr(light)}">'
            f'<img alt="{attr(alt)}"{hover} src="{attr(light)}" width="{width}"></picture>')


def image(src: str, alt: str, width: str | int, title: str = "") -> str:
    hover = f' title="{attr(title)}"' if title else ""
    return f'<img alt="{attr(alt)}"{hover} src="{attr(src)}" width="{width}">'


def link(href: str, inner: str) -> str:
    return f'<a href="{attr(href)}">{inner}</a>'


def heading(text: str) -> str:
    return f"## {html(text)}"


def rows(items: list[str], most: int = 5) -> str:
    """Spread items over balanced rows (8 → 4 + 4, not 5 + 3)."""
    if not items:
        return ""
    count = math.ceil(len(items) / most)
    per_row = math.ceil(len(items) / count)
    lines = ["\n".join(items[i:i + per_row]) for i in range(0, len(items), per_row)]
    return "<p>\n" + "\n<br>\n".join(lines) + "\n</p>"


def svg_width(svg: str) -> str:
    start = svg.index('width="') + 7
    return svg[start:svg.index('"', start)]


class Assembler:
    def __init__(self, cfg: Config) -> None:
        self.cfg = cfg
        self.out = Build(readme="")
        self.f1 = cfg.design == "f1"
        self.sections = 0   # F1 headings are numbered in page order

    def heading(self, text: str) -> str:
        if not self.f1:
            return heading(text)
        self.sections += 1
        number, slug = self.sections, re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
        light, dark = self.static_pair(f"head-{slug}", lambda t: f1.heading(number, text, t))
        return f"<h3>{picture(light, dark, text, svg_width(self.out.static[light.rsplit('/', 1)[1]]))}</h3>"

    def group_title(self, title: str, width: int) -> str:
        """F1 skill row label, `width` wide so every row's icons start in the same column."""
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        light, dark = self.static_pair(f"group-{slug}", lambda t: f1.group_title(title, t, width))
        return picture(light, dark, title, width)

    def static_file(self, stem: str, svg: str) -> str:
        # The file name carries a fingerprint of the content: a changed image gets a new name,
        # so browsers, editor previews and GitHub never keep showing a stale cached copy.
        name = f"{stem}.{hashlib.sha256(svg.encode('utf-8')).hexdigest()[:8]}.svg"
        self.out.static[name] = svg
        return f"{GENERATED}/{name}"

    def static_pair(self, stem: str, render) -> tuple[str, str]:
        return tuple(self.static_file(f"{stem}-{theme}", render(theme)) for theme in THEMES)

    def dynamic_pair(self, stem: str) -> tuple[str, str]:
        names = [f"{stem}-{theme}.svg" for theme in THEMES]
        self.out.dynamic += names
        return tuple(RAW.format(u=self.cfg.github_username, name=n) for n in names)

    def button(self, stem: str, glyph: str, text: str, href: str, alt: str, site: str = "") -> str:
        if self.f1:
            render = lambda t: f1.button(glyph, text, t, alt, site=site)  # noqa: E731
        else:
            render = lambda t: buttons.render(glyph, text, t, self.cfg.accent, alt, site=site)  # noqa: E731
        light, dark = self.static_pair(f"btn-{stem}", render)
        return link(href, picture(light, dark, alt, buttons.WIDTH))

    # ── blocks ──
    def header(self) -> str:
        c = self.cfg
        light, dark = self.static_pair("banner", lambda t: banner.render(c.display_name, t))
        width = svg_width(self.out.static[light.rsplit("/", 1)[1]])
        lines = [f"<p>{picture(light, dark, c.display_name, width)}</p>"]
        if c.headline:
            lines.append(f"<samp>{html(' | '.join(c.headline))}</samp>")
        return "\n\n".join(lines)

    def contact(self) -> str:
        c = self.cfg
        items = []
        if c.email:
            items.append(self.button("email", "email", "Email", f"mailto:{c.email}", f"Email: {c.email}"))
        if c.linkedin:
            items.append(self.button("linkedin", "linkedin", "LinkedIn", c.linkedin, "LinkedIn profile"))
        if c.website:
            items.append(self.button("website", "website", c.website_label, c.website, c.website_label))
        return f"{self.heading('Contact')}\n\n{rows(items)}" if items else ""

    def about(self) -> str:
        """The paragraph, then (after a blank line) the bold link line, if either is set."""
        c = self.cfg
        blocks = [md_text(c.about)] if c.about else []
        if c.about_link:
            lead, words, tail = link_parts(c.about_link_text)
            blocks.append(f"**{md_piece(lead)}{link(c.about_link, md_text(words))}{md_piece(tail)}**")
        return "\n\n".join([self.heading("About me"), *blocks]) if blocks else ""

    def profiles(self) -> str:
        items = [self.button(p.key, "code", p.label, p.url, f"{p.label} profile ({p.handle})", site=p.key)
                 for p in self.cfg.profiles]
        return f"{self.heading('Competitive programming')}\n\n{rows(items)}" if items else ""

    def skills(self) -> str:
        """Icon-only tiles, one row per group; the name shows on hover and each icon links to its website."""
        if not self.cfg.skills:
            return ""
        groups = [(skills.title(group), items) for group, items in self.cfg.skills]
        rows = []
        for title, items in groups:
            tiles = []
            for slug, override in items:
                label = skills.name(slug, override)
                src = self.static_file(f"skill-{slug}", skills.tile(slug, label))
                tile = image(src, label, skills.TILE + skills.TILE_GAP, title=label)
                href = icons.link(slug, self.cfg.skill_links)
                tiles.append(link(href, tile) if href else tile)
            rows.append((title, tiles))
        if self.f1:
            # A label column on the left, as wide as the longest label: the icons line up like a table.
            column = max(f1.group_title_width(title) for title, _ in rows)
            lines = [self.group_title(title, column) + "\n" + "\n".join(tiles) for title, tiles in rows]
            return f"{self.heading('Skills')}\n\n<p>\n" + "\n<br>\n".join(lines) + "\n</p>"
        # <samp>: GitHub's monospace font, like the row labels of the first README.
        blocks = [f"<p><samp>&gt; {html(title.lower())}</samp><br>\n" + "\n".join(tiles) + "\n</p>"
                  for title, tiles in rows]
        return "\n\n".join([self.heading("Skills"), *blocks])

    def stats(self) -> str:
        c = self.cfg
        if not (c.stats and c.github_username):
            return ""
        cards = []
        if len(c.hide_stats) < len(STAT_KEYS):
            cards.append(("stats", "GitHub overview: commits, pull requests, issues, stars, repositories, "
                                   "followers (updated daily)"))
        cards += [("streak", "Contribution streak: total contributions, current and longest streak (updated daily)"),
                  ("languages", "Top languages across my repositories by code size (updated daily)"),
                  ("activity", "Contributions per month over the last 12 months (updated daily)")]
        pictures = [picture(*self.dynamic_pair(stem), alt, CARD_WIDTH) for stem, alt in cards]
        # One paragraph, two cards per line: the gap between rows then matches the gap between cards.
        pairs = ["\n".join(pictures[i:i + 2]) for i in range(0, len(pictures), 2)]
        return self.heading("GitHub stats") + "\n\n<p>\n" + "\n<br>\n".join(pairs) + "\n</p>"

    def arcade(self) -> str:
        c = self.cfg
        if not c.arcade or not c.github_username:
            return ""
        light, dark = self.dynamic_pair("arcade")
        alt = f"{GAME_NAMES[c.arcade]} game played on my GitHub contribution graph (updated daily)"
        return f"<p>{picture(light, dark, alt, '100%')}</p>"

    def counter(self) -> str:
        """The badge row at the very bottom: the views counter and live numbers, side by side."""
        c = self.cfg
        if not (c.badges and c.github_username):
            return ""
        color, user = BADGE_COLORS[c.accent], c.github_username
        data = quote(RAW.format(u=user, name=BADGE_FILE), safe="")
        if any(b != "views" for b in c.badges):
            self.out.dynamic.append(BADGE_FILE)
        items = []
        for key in c.badges:
            label, href = BADGES[key]
            if key == "views":
                src = f"https://komarev.com/ghpvc/?username={user}&style=flat-square&color={color}&label=Profile+views"
            else:
                src = (f"https://img.shields.io/badge/dynamic/json?url={data}&query=%24.{key}"
                       f"&label={quote(label)}&color={color}&style=flat-square")
            badge = f'<img src="{attr(src)}" alt="{attr(label)}">'
            items.append(link(href.format(u=user), badge) if href else badge)
        # non-breaking spaces between badges: a clear gap (README HTML allows no margin styles)
        return "<p>\n" + "\n&nbsp;&nbsp;&nbsp;\n".join(items) + "\n</p>"


def build(cfg: Config) -> Build:
    a = Assembler(cfg)
    template = Template((ROOT / "templates" / "readme.md.tmpl").read_text(encoding="utf-8"))
    makers = {"header": a.header, "contact": a.contact, "about": a.about, "profiles": a.profiles,
              "skills": a.skills, "stats": a.stats, "arcade": a.arcade, "counter": a.counter}
    # Build the blocks in the template's order, so numbered (F1) headings follow the page.
    order = [m.group("named") or m.group("braced") for m in template.pattern.finditer(template.template)
             if m.group("named") or m.group("braced")]
    blocks = {name: makers[name]() for name in order if name in makers}
    blocks.update({name: make() for name, make in makers.items() if name not in blocks})
    text = template.substitute(blocks)
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    a.out.readme = text.strip() + "\n"
    return a.out
