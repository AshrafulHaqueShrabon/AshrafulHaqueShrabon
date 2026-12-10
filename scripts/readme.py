"""Assemble README.md and its static images from the config.

Static images (banner, buttons, skill chips) live in assets/generated/ and are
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

from . import ROOT, icons
from .config import STAT_KEYS, Config
from .readme_text import attr, html, md_text
from .sections import banner, buttons, f1, skills
from .sections.stats import W as CARD_WIDTH

THEMES = ("light", "dark")
GENERATED = "assets/generated"
RAW = "https://raw.githubusercontent.com/{u}/{u}/output/{name}"
BADGE_COLORS = {"purple": "8250DF", "blue": "0969DA", "amber": "9A6700", "green": "1A7F37",
                "red": "E4002B"}  # white text on it
GAME_NAMES = {"pacman": "Pac-Man", "breakout": "Breakout", "galaga": "Galaga", "puzzle-bobble": "Puzzle Bobble",
              "bomberman": "Bomberman", "minesweeper": "Minesweeper", "snake": "Snake"}


@dataclass
class Build:
    readme: str
    static: dict[str, str] = field(default_factory=dict)   # file name → SVG
    dynamic: list[str] = field(default_factory=list)       # names expected on the output branch


def picture(light: str, dark: str, alt: str, width: str | int) -> str:
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{attr(dark)}">'
            f'<source media="(prefers-color-scheme: light)" srcset="{attr(light)}">'
            f'<img alt="{attr(alt)}" src="{attr(light)}" width="{width}"></picture>')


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

    def group_title(self, title: str) -> str:
        if not self.f1:
            return f"<b>&gt; {html(title)}</b>"
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        light, dark = self.static_pair(f"group-{slug}", lambda t: f1.group_title(title, t))
        return picture(light, dark, title, svg_width(self.out.static[light.rsplit("/", 1)[1]]))

    def static_pair(self, stem: str, render) -> tuple[str, str]:
        paths = []
        for theme in THEMES:
            svg = render(theme)
            # The file name carries a fingerprint of the content: a changed image gets a new name,
            # so browsers, editor previews and GitHub never keep showing a stale cached copy.
            name = f"{stem}-{theme}.{hashlib.sha256(svg.encode('utf-8')).hexdigest()[:8]}.svg"
            self.out.static[name] = svg
            paths.append(f"{GENERATED}/{name}")
        return tuple(paths)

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
        return f"{self.heading('About me')}\n\n{md_text(self.cfg.about)}" if self.cfg.about else ""

    def profiles(self) -> str:
        items = [self.button(p.key, "code", p.label, p.url, f"{p.label} profile ({p.handle})", site=p.key)
                 for p in self.cfg.profiles]
        return f"{self.heading('Competitive programming')}\n\n{rows(items)}" if items else ""

    def skills(self) -> str:
        if not self.cfg.skills:
            return ""
        blocks = [self.heading("Skills")]
        for group, items in self.cfg.skills:
            chips = []
            for slug, override in items:
                stem = f"skill-{slug}" + (f"-{re.sub(r'[^a-z0-9]+', '-', override.lower()).strip('-')}"
                                          if override else "")
                if self.f1:
                    light, dark = self.static_pair(stem, lambda t, s=slug, o=override: f1.chip(s, o, t))
                    width = f1.chip_width(slug, override)
                else:
                    light, dark = self.static_pair(stem, lambda t, s=slug, o=override: skills.render(s, o, t))
                    width = skills.width(slug, override)
                chip = picture(light, dark, skills.name(slug, override), width)
                href = icons.link(slug, self.cfg.skill_links)
                chips.append(link(href, chip) if href else chip)
            blocks.append(f"<p>{self.group_title(skills.title(group))}<br>\n" + "\n".join(chips) + "\n</p>")
        return "\n\n".join(blocks)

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
        c = self.cfg
        if not (c.visitor_counter and c.github_username):
            return ""
        src = (f"https://komarev.com/ghpvc/?username={c.github_username}&style=flat-square"
               f"&color={BADGE_COLORS[c.accent]}&label=Profile+views")
        return f'<p><img src="{attr(src)}" alt="Profile views"></p>'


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
