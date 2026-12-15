"""`python build.py --check`: a short checklist of profile.toml."""

from __future__ import annotations

from . import icons
from .config import STAT_KEYS, Config, link_parts

TAG = {"ok": "[ OK ]", "info": "[INFO]", "warn": "[WARN]", "error": "[FAIL]"}


def _line(level: str, label: str, text: str) -> str:
    dots = "." * max(2, 26 - len(label))
    return f" {TAG[level]} {label} {dots} {text}"


def report(cfg: Config) -> tuple[str, int]:
    unlinked = []
    for _, items in cfg.skills:
        for slug, _ in items:
            if not icons.available(slug):
                cfg.warn("skills", f"icon '{slug}' isn't downloaded yet (a '?' tile is shown): run "
                                   "`python build.py --fetch-icons`, or just push — the workflow fetches it")
            if not icons.link(slug, cfg.skill_links):
                unlinked.append(slug)
    if unlinked:
        cfg.info("skill_links", f"no link for {', '.join(unlinked)}: add one under [skill_links], e.g. "
                                f'{unlinked[0]} = "https://…" (the icon works without one)')
    flagged = [i.field for i in cfg.issues if i.level in ("warn", "error")]
    lines = [f"README CHECK ({cfg.path.name})", "─" * 64]

    def ok(label: str, text: str, key: str) -> None:
        if not any(f == key or f.startswith((key + ".", key + "[")) for f in flagged):
            lines.append(_line("ok", label, text))

    ok("name", cfg.name, "profile.name")
    ok("github_username", cfg.github_username, "profile.github_username")
    if cfg.headline:
        ok("headline", " | ".join(cfg.headline), "profile.headline")
    ok("about", f"{len(cfg.about.split())} words" if cfg.about else "none (hidden)", "profile.about")
    if cfg.about_link:
        ok("about link", f'"{link_parts(cfg.about_link_text)[1]}" → {cfg.about_link}', "profile.about_link")
    contact = [k for k in ("email", "linkedin", "website") if getattr(cfg, k)]
    ok("contact buttons", ", ".join(contact) or "none (hidden)", "contact")
    ok("profile buttons", ", ".join(p.label for p in cfg.profiles) or "none (hidden)", "profiles")
    count = sum(len(i) for _, i in cfg.skills)
    ok("skills", f"{count} in {len(cfg.skills)} group(s), {count - len(unlinked)} linked" if cfg.skills
       else "none (hidden)", "skills")
    if cfg.stats:
        shown = len(STAT_KEYS) - len(cfg.hide_stats)
        ok("github stats", f"on: {shown} overview numbers, streak, top {cfg.top_languages} languages, "
                           f"monthly activity", "github")
    else:
        ok("github stats", "off (hidden)", "github")
    ok("display", f"{cfg.design} design, {cfg.accent} accent, game: {cfg.arcade or 'hidden'}, "
                  f"badges: {', '.join(cfg.badges) or 'none'}", "display")
    order = {"error": 0, "warn": 1, "info": 2}
    if cfg.issues:
        lines.append("─" * 64)
        for issue in sorted(cfg.issues, key=lambda i: order[i.level]):
            lines.append(_line(issue.level, issue.field, issue.message))
    errors = sum(i.level == "error" for i in cfg.issues)
    warns = sum(i.level == "warn" for i in cfg.issues)
    lines.append("─" * 64)
    lines.append(f" {errors} error(s), {warns} warning(s). Fix the [FAIL] lines; affected elements stay hidden."
                 if errors else f" No errors, {warns} warning(s). Next: python build.py")
    return "\n".join(lines), errors
