"""Skill icons: slug validation, vendoring and embedding, in a dark and a light variant.

Brand icons come from skillicons.dev (MIT), devicon (MIT; NumPy, pandas) and
Simple Icons (CC0; Claude, Gemini, Jupyter, Duolingo), each placed on the same
rounded tile. Every icon is fetched once into assets/icons/vendor/ and
committed, so the README never depends on those services at view time:
<name>.svg is the dark-theme tile, <name>-light.svg the light one. Builds are
offline: a missing icon renders as a placeholder until
`python build.py --fetch-icons` (or the build workflow) downloads it.

Our own tiles live in assets/icons/custom/: ml (Machine Learning), ai
(Artificial Intelligence), cp (Competitive Programming), robotics, sql and
codex (a terminal prompt; Simple Icons no longer carries OpenAI's mark).
On skillicons "ai" means Adobe Illustrator; use "illustrator" for that.
"""

from __future__ import annotations

import json
import re
import urllib.request
from functools import cache
from pathlib import Path

from . import ROOT

ICON_DIR = ROOT / "assets" / "icons"
VENDOR = ICON_DIR / "vendor"
CUSTOM = ICON_DIR / "custom"
REGISTRY = ICON_DIR / "registry.json"
THEMES = ("dark", "light")

SKILLICONS_API = "https://skillicons.dev/api/icons"
SKILLICONS_SRC = "https://raw.githubusercontent.com/tandpfun/skill-icons/main/index.js"
SKILLICONS_ICON = "https://skillicons.dev/icons?i={name}&theme={theme}"
DEVICON = "https://cdn.jsdelivr.net/gh/devicons/devicon@v2.17.0/icons/{name}/{name}-original.svg"
SIMPLE_ICONS = "https://cdn.jsdelivr.net/npm/simple-icons@16.40.0/icons/{name}.svg"

CUSTOM_ICONS = ("ml", "ai", "cp", "robotics", "sql", "codex")
DEVICON_ICONS = ("numpy", "pandas")
# our id → (Simple Icons slug, brand color)
SIMPLE = {"claudecode": ("claude", "#D97757"), "geminicli": ("googlegemini", "#8E75B2"),
          "jupyter": ("jupyter", "#F37626"), "duolingo": ("duolingo", "#58CC02")}
LOCAL_ALIASES = {
    "claude": "claudecode", "claude-code": "claudecode", "gemini": "geminicli", "gemini-cli": "geminicli",
    "jupyter-notebook": "jupyter", "jupyternotebook": "jupyter", "competitive-programming": "cp",
    "machine-learning": "ml", "artificial-intelligence": "ai",
}
TILE = {"dark": "#242938", "light": "#F4F2ED"}  # skillicons tile colors

LABELS = {
    "c": "C", "cpp": "C++", "cs": "C#", "python": "Python", "html": "HTML", "css": "CSS",
    "javascript": "JavaScript", "typescript": "TypeScript", "git": "Git", "github": "GitHub",
    "vscode": "VS Code", "blender": "Blender", "pytorch": "PyTorch", "tensorflow": "TensorFlow",
    "scikitlearn": "scikit-learn", "numpy": "NumPy", "pandas": "pandas", "opencv": "OpenCV",
    "ml": "Machine Learning", "ai": "Artificial Intelligence", "cp": "Competitive Programming",
    "robotics": "Robotics", "sql": "SQL", "codex": "Codex", "claudecode": "Claude Code",
    "geminicli": "Gemini CLI", "jupyter": "Jupyter Notebook", "duolingo": "Duolingo",
    "linux": "Linux", "java": "Java", "golang": "Go", "rust": "Rust", "mysql": "MySQL",
    "postgresql": "PostgreSQL", "sqlite": "SQLite", "mongodb": "MongoDB", "vercel": "Vercel", "figma": "Figma",
    "react": "React", "nodejs": "Node.js", "docker": "Docker", "anaconda": "Anaconda",
    "illustrator": "Illustrator", "photoshop": "Photoshop", "githubactions": "GitHub Actions",
    "markdown": "Markdown", "kotlin": "Kotlin", "matlab": "MATLAB", "r": "R", "unity": "Unity",
    "unrealengine": "Unreal Engine", "godot": "Godot", "bash": "Bash", "vim": "Vim", "idea": "IntelliJ IDEA",
    "latex": "LaTeX", "php": "PHP", "flask": "Flask", "django": "Django", "fastapi": "FastAPI",
    "arduino": "Arduino", "raspberrypi": "Raspberry Pi", "ros": "ROS", "ubuntu": "Ubuntu",
}

# Where a click on a skill chip goes: the skill's official site, its reference docs, or (for fields
# without one) its Wikipedia article. profile.toml's [skill_links] adds or overrides entries.
WIKI = "https://en.wikipedia.org/wiki/"
LINKS = {
    "c": "https://en.cppreference.com/c", "cpp": "https://isocpp.org/", "python": "https://www.python.org/",
    "java": "https://dev.java/", "sql": WIKI + "SQL",
    "html": "https://developer.mozilla.org/en-US/docs/Web/HTML",
    "css": "https://developer.mozilla.org/en-US/docs/Web/CSS",
    "javascript": "https://developer.mozilla.org/en-US/docs/Web/JavaScript",
    "git": "https://git-scm.com/", "github": "https://github.com/", "vscode": "https://code.visualstudio.com/",
    "blender": "https://www.blender.org/", "claudecode": "https://claude.com/product/claude-code",
    "codex": "https://openai.com/codex/", "geminicli": "https://github.com/google-gemini/gemini-cli",
    "linux": "https://www.kernel.org/", "mysql": "https://www.mysql.com/", "docker": "https://www.docker.com/",
    "vercel": "https://vercel.com/", "jupyter": "https://jupyter.org/", "figma": "https://www.figma.com/",
    "duolingo": "https://www.duolingo.com/",
    "ml": WIKI + "Machine_learning", "ai": WIKI + "Artificial_intelligence",
    "cp": WIKI + "Competitive_programming", "robotics": WIKI + "Robotics",
    "numpy": "https://numpy.org/", "pandas": "https://pandas.pydata.org/", "opencv": "https://opencv.org/",
    "pytorch": "https://pytorch.org/", "scikitlearn": "https://scikit-learn.org/",
    "tensorflow": "https://www.tensorflow.org/", "cs": "https://learn.microsoft.com/en-us/dotnet/csharp/",
    "typescript": "https://www.typescriptlang.org/", "golang": "https://go.dev/", "rust": "https://www.rust-lang.org/",
    "postgresql": "https://www.postgresql.org/", "sqlite": "https://sqlite.org/", "mongodb": "https://www.mongodb.com/",
    "react": "https://react.dev/", "nodejs": "https://nodejs.org/", "anaconda": "https://www.anaconda.com/",
    "illustrator": "https://www.adobe.com/products/illustrator.html",
    "photoshop": "https://www.adobe.com/products/photoshop.html",
    "githubactions": "https://github.com/features/actions", "markdown": "https://www.markdownguide.org/",
    "kotlin": "https://kotlinlang.org/", "matlab": "https://www.mathworks.com/products/matlab.html",
    "r": "https://www.r-project.org/", "unity": "https://unity.com/", "unrealengine": "https://www.unrealengine.com/",
    "godot": "https://godotengine.org/", "bash": "https://www.gnu.org/software/bash/", "vim": "https://www.vim.org/",
    "idea": "https://www.jetbrains.com/idea/", "latex": "https://www.latex-project.org/", "php": "https://www.php.net/",
    "flask": "https://flask.palletsprojects.com/", "django": "https://www.djangoproject.com/",
    "fastapi": "https://fastapi.tiangolo.com/", "arduino": "https://www.arduino.cc/",
    "raspberrypi": "https://www.raspberrypi.com/", "ros": "https://www.ros.org/", "ubuntu": "https://ubuntu.com/",
}


def link(slug: str, extra: dict[str, str] | None = None) -> str:
    """URL a skill chip links to ('' if none is known): profile.toml's [skill_links] first."""
    extra = extra or {}
    for key in (slug, canonical(slug)):
        if key in extra:          # "" in [skill_links] removes a default link
            return extra[key]
    return LINKS.get(canonical(slug), "")


@cache
def registry() -> dict:
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def canonical(slug: str) -> str:
    """Map aliases (py, js, sklearn, claude…) to the name the icon is stored under."""
    slug = LOCAL_ALIASES.get(slug.lower(), slug.lower())
    if slug in CUSTOM_ICONS or slug in DEVICON_ICONS or slug in SIMPLE:
        return slug
    return registry()["aliases"].get(slug, slug)


def check_slug(slug: str) -> str | None:
    """User-facing problem with an inventory slug, or None if it is valid."""
    if not slug:
        return "empty item"
    if not re.fullmatch(r"[a-z0-9\-]+", slug):
        return "icon IDs use lowercase letters, digits and dashes"
    name = canonical(slug)
    if name in CUSTOM_ICONS or name in DEVICON_ICONS or name in SIMPLE or name in registry()["names"]:
        return None
    return "not a skillicons.dev icon ID (see the Icons List on https://skillicons.dev) or one of this project's"


def label(slug: str, override: str | None = None) -> str:
    if override:
        return override
    name = canonical(slug)
    return LABELS.get(name, name.replace("-", " ").title())


def path_for(slug: str, theme: str = "dark") -> Path:
    name = canonical(slug)
    suffix = "" if theme == "dark" else "-light"
    return (CUSTOM if name in CUSTOM_ICONS else VENDOR) / f"{name}{suffix}.svg"


def available(slug: str) -> bool:
    return all(path_for(slug, theme).exists() for theme in THEMES)


# ── embedding ──────────────────────────────────────────────────────────────

_ROOT_RE = re.compile(r"<svg\b[^>]*>", re.S)


def namespace_ids(svg: str, prefix: str) -> str:
    """Prefix every id and #reference so icons can share one document."""
    svg = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{prefix}-{m.group(1)}"', svg)
    svg = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{prefix}-{m.group(1)})", svg)
    return re.sub(r'((?:xlink:)?href)="#([^"]+)"', lambda m: f'{m.group(1)}="#{prefix}-{m.group(2)}"', svg)


def inner_svg(markup: str) -> tuple[str, str]:
    """(viewBox, children) of the first <svg> element."""
    root = _ROOT_RE.search(markup)
    if not root:
        raise ValueError("no <svg> element")
    view = re.search(r'viewBox="([^"]+)"', root.group(0))
    width = re.search(r'\bwidth="([\d.]+)', root.group(0))
    height = re.search(r'\bheight="([\d.]+)', root.group(0))
    view_box = view.group(1) if view else f"0 0 {width.group(1) if width else 256} {height.group(1) if height else 256}"
    end = markup.rfind("</svg>")
    return view_box, markup[root.end():end]


def embed(slug: str, x: float, y: float, size: float, theme: str = "dark") -> str:
    """Icon as a nested <svg> at (x, y), or a placeholder tile if not vendored."""
    from .svg import num
    path = path_for(slug, theme)
    if not path.exists():
        return placeholder(x, y, size, theme)
    view_box, children = inner_svg(path.read_text(encoding="utf-8"))
    return (f'<svg x="{num(x)}" y="{num(y)}" width="{num(size)}" height="{num(size)}" '
            f'viewBox="{view_box}">{children}</svg>')


def placeholder(x: float, y: float, size: float, theme: str = "dark") -> str:
    from .svg import num
    r = size * 60 / 256
    return (f'<g><rect x="{num(x)}" y="{num(y)}" width="{num(size)}" height="{num(size)}" rx="{num(r)}" '
            f'fill="{TILE[theme]}"/><text x="{num(x + size / 2)}" y="{num(y + size * 0.62)}" '
            f'font-size="{num(size * 0.42)}" text-anchor="middle" fill="#8a93a6" font-family="monospace">?</text></g>')


# ── vendoring (network; used by --fetch-icons) ──────────────────────────────

UA = {"User-Agent": "profile-readme (+icon vendoring)"}


def _get(url: str) -> str:
    request = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(request, timeout=30) as resp:
        return resp.read().decode("utf-8")


def _safe(markup: str) -> None:
    lowered = markup.lower()
    if "<script" in lowered or "<foreignobject" in lowered:
        raise ValueError("icon contains scripts or foreignObject")
    refs = re.findall(r'(?:href|src)="([^"]+)"', markup)
    if any(not r.startswith("#") and not r.startswith("data:") for r in refs):
        raise ValueError("icon references external resources")


def update_registry() -> dict:
    names = json.loads(_get(SKILLICONS_API))
    source = _get(SKILLICONS_SRC)
    block = re.search(r"shortNames\s*=\s*\{(.*?)\};", source, re.S)
    aliases = dict(re.findall(r"([\w-]+)\s*:\s*'([\w-]+)'", block.group(1))) if block else {}
    data = {
        "source": "skillicons.dev/api/icons + shortNames in tandpfun/skill-icons index.js",
        "names": sorted(names),
        "aliases": dict(sorted(aliases.items())),
    }
    REGISTRY.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    registry.cache_clear()
    return data


def _on_tile(theme: str, view_box: str, children: str, inset: int) -> str:
    size = 256 - 2 * inset
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256" fill="none">'
            f'<rect width="256" height="256" rx="60" fill="{TILE[theme]}"/>'
            f'<svg x="{inset}" y="{inset}" width="{size}" height="{size}" viewBox="{view_box}">{children}</svg></svg>')


def fetch(slug: str, theme: str = "dark") -> Path:
    """Download one icon variant into assets/icons/vendor/ (ids namespaced)."""
    name = canonical(slug)
    out = path_for(slug, theme)
    if name in CUSTOM_ICONS:
        return out
    VENDOR.mkdir(parents=True, exist_ok=True)
    if name in DEVICON_ICONS:
        glyph = _get(DEVICON.format(name=name))
        _safe(glyph)
        markup = _on_tile(theme, *inner_svg(glyph), inset=40)
    elif name in SIMPLE:
        source, color = SIMPLE[name]
        glyph = _get(SIMPLE_ICONS.format(name=source))
        _safe(glyph)
        path = re.search(r'<path[^>]*\bd="([^"]+)"', glyph)
        if not path:
            raise ValueError(f"no path in Simple Icons '{source}'")
        markup = _on_tile(theme, "0 0 24 24", f'<path d="{path.group(1)}" fill="{color}"/>', inset=40)
    else:
        wrapper = _get(SKILLICONS_ICON.format(name=name, theme=theme))
        if "undefined" in wrapper:
            raise ValueError(f"skillicons.dev has no icon '{name}'")
        _, inner = inner_svg(wrapper)
        start = inner.find("<svg")
        markup = inner[start: inner.rfind("</svg>") + 6]
    _safe(markup)
    markup = namespace_ids(markup, out.stem)
    if 'xmlns="http://www.w3.org/2000/svg"' not in markup[:300]:
        markup = markup.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1)
    out.write_text(markup.strip() + "\n", encoding="utf-8")
    return out
