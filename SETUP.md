# Setup guide

This folder generates a CV-style GitHub profile README, in an F1 racing design
or a clean GitHub-style one: your name as a racing-style title banner in Red
Bull Racing colors, an About me paragraph, a Contact section with buttons,
coding-profile buttons with each site's logo, skills that link to their
websites, a GitHub stats section and a small contribution game. Everything
comes from one file, **`profile.toml`**. `build.py` turns it into `README.md`
plus a few small images, and two GitHub workflows keep the live parts (GitHub
stats, game) fresh every day.

> **Everything in your README is public**, including your email address.
> Spam bots read GitHub profiles. Consider an address you don't mind sharing.

## 1. Prerequisites

- **A public GitHub repository named exactly like your username**, with
  `README.md` at its root. For user `octocat` that is `octocat/octocat`.
  That's all for the website method below. (Working on your own computer
  instead also needs Python 3.11+ and Git.)

## 2. First-time setup

The repository must contain `README.md`, `profile.toml`, `build.py`, `SETUP.md`
and the folders `assets`, `scripts`, `templates` and **`.github`**.

> **Don't lose `.github`.** It holds the two workflows that create the live
> images. Its name starts with a dot, so file managers hide it and drag-and-drop
> uploads often skip it. Without it the GitHub stats and the game stay blank.
> Pushing with Git includes it automatically.

1. Push (or upload) the files to your profile repository.
2. Open the **Actions** tab. **build** and **live** run on their own after the
   push; wait until both show a green check (a few minutes).
3. Open your profile page. The GitHub stats and the game come from **live**;
   until it has finished once, those images are missing.

**What the two workflows do.** They are small automated jobs (GitHub
Actions, free for public repositories) that run on GitHub's computers:
- **build** runs whenever you change `profile.toml`, and rebuilds `README.md`
  and its pictures.
- **live** runs once a day (and after changes to `profile.toml`), and redraws
  the GitHub stats cards and the game. It stores them in a separate branch
  named `output`, so your main files don't change daily.

Both workflow files contain `permissions: contents: write`. That lets them save
files in this repository only; they can't touch your other repositories or your
account. You don't need to change any GitHub setting for this.

## 3. Changing things later

- On github.com, open `profile.toml`, click the pencil icon, edit, and click
  **Commit changes**. **build** rebuilds `README.md` within about a minute.
- Never edit `README.md` directly; it is regenerated from `profile.toml`.

**Working on your computer instead (optional).** Run `python build.py --check`
for a checklist (`[FAIL]` lines name what's wrong), then `python build.py` to
rebuild, and commit and push as usual. Pull first: **build** sometimes
commits a rebuilt README.

## 4. Fields in `profile.toml`

Text goes in `"quotes"`; numbers and `true`/`false` don't. An empty value hides
whatever uses it.

| Field | What to enter | Example | Where it appears |
|---|---|---|---|
| `profile.name` | Your name; the last word is drawn in red, and an alias in `[brackets]` at the end becomes a yellow badge | `"ADA LOVELACE [ADA]"` | Title banner |
| `profile.github_username` | Your GitHub username | `"octocat"` | Needed for GitHub stats, the game and the badges |
| `profile.headline` | Optional short parts, joined with ` \| ` | `["ML research", "C++"]` | Line under the banner (`[]` hides it) |
| `profile.about` | A paragraph about you, plain text | `"""I'm a CS student…"""` | *About me* section |
| `profile.about_link` | Optional: the URL for a bold line at the end of *About me* (`""` hides the line) | `"https://github.com/you/your-repo"` | *About me*, after a blank line |
| `profile.about_link_text` | That line; the part in `[brackets]` becomes the link (no brackets: the whole line) | `"Curious what I've built? [See all my projects →]"` | *About me* |
| `contact.email` | Email address | `"you@example.com"` | Email button in *Contact* (public!) |
| `contact.linkedin` | LinkedIn profile URL | `"https://www.linkedin.com/in/you"` | LinkedIn button |
| `contact.website` | Website URL | `"https://your-site.com"` | Website button |
| `contact.website_label` | Text on that button, ≤ 11 characters | `"Portfolio"` | Website button |
| `profiles.<site>` | Full profile URL (Codeforces, AtCoder, LeetCode, CodeChef, HackerRank, beecrowd, CSES, vjudge) | `"https://codeforces.com/profile/you"` | One button each under *Competitive programming*, in file order |
| `skills.<group>` | Icon IDs, one row per group | `languages = ["c", "cpp", "py"]` | *Skills*; the group name is the row title, shown as "> languages" in a monospace font |
| `skill_links.<id>` | Optional: the website a skill icon opens (`""` removes the link) | `rust = "https://www.rust-lang.org/"` | *Skills* |
| `github.stats` | `true` / `false` | `true` | The whole *GitHub stats* section |
| `github.hide_stats` | Overview numbers to leave out: `commits`, `pull_requests`, `issues`, `stars`, `repositories`, `followers` | `["issues"]` | *Overview* card |
| `github.top_languages` | 1–6 | `5` | *Top languages* card; the rest is grouped as "Other" |
| `github.exclude_languages` | Languages to leave out | `["Jupyter Notebook"]` | *Top languages* card |
| `display.design` | `"clean"` or `"f1"` | `"f1"` | The whole look: GitHub-style, or F1 racing (see below) |
| `display.accent` | `"purple"`, `"blue"`, `"amber"`, `"green"`, `"red"` or `"redbull"` | `"redbull"` | The GitHub stats, the game and the badges (and the clean design's button icons) |
| `display.arcade` | `"pacman"`, `"breakout"`, `"galaga"`, `"puzzle-bobble"`, `"bomberman"`, `"minesweeper"`, `"snake"`, or `""` to hide | `"pacman"` | Game strip under the stats |
| `display.badges` | Badges, in order: `"views"`, `"followers"`, `"stars"`, `"repositories"`, `"contributions"`, `"streak"` (`[]` hides the row) | `["views", "followers", "stars"]` | Badge row at the very bottom ("views" is the Profile views counter; the others show the same numbers as the stats cards, updated daily) |

Profile URLs are flexible: missing `https://`, `www.`, trailing slashes and
`?query` parts are fine. `leetcode.cn` isn't supported; use leetcode.com.

## 5. How to…

**Change your name or alias.** Edit `profile.name`. The banner draws Latin
letters, digits and punctuation in a bold, wide typeface (Mona Sans ExtraBold
Expanded, GitHub's open-source font), identical for every visitor: navy (light
blue in dark mode) with the last word in red, and the alias on a yellow badge.
A name with other characters is drawn in the system font instead. The colors
live in `RACING` in `scripts/style.py`.

**Switch between the F1 and clean designs.** Set `display.design` to `"f1"` or
`"clean"` and push. The F1 design numbers the section headings with a quiet
gray number, letters headings and buttons in capitals in the banner's typeface,
keeps the link buttons neutral, and styles the GitHub stats like F1 broadcast
graphics in your accent color: "Career stats", "Language standings" (a timing
tower with each language's color as its team stripe), a chequered flag on every
card, and your longest streak and busiest month in F1's "fastest" purple. The
clean design uses GitHub's own look. The About me text stays in GitHub's font
in both: README text can't be restyled.

**Change the accent color.** Set `display.accent` and push. It colors the
GitHub stats, the game and the badges in both designs. `"redbull"` is Red
Bull Racing's team blue; with the F1 design it also turns the stats cards into
navy broadcast panels with a small red and yellow livery stripe, the leader of
the language standings on a yellow box.

**Change or hide the game.** Set `display.arcade` to another game, or `""` to
hide it, and push. Games come from
[pacman-contribution-graph](https://github.com/abozanona/pacman-contribution-graph)
(`"snake"` from [Platane/snk](https://github.com/Platane/snk)); the grid is
recolored to your accent.

**Add or remove profile buttons.** Add or delete lines under `[profiles]`. The
buttons follow the order of the lines. Each shows its site's logo from
`assets/icons/judges/` (see the README there for sources).

**Add skills.** Each skill is shown as its icon, in the order you list them,
one row per group; its name appears on hover. Use icon IDs from the *Icons
List* on [skillicons.dev](https://skillicons.dev), e.g. `"rust"`, `"docker"`,
`"linux"`.
Short aliases work (`py`, `js`, `ts`, `sklearn`). Notes:
- This project adds its own IDs: `"ml"`, `"ai"`, `"cp"` (competitive
  programming), `"robotics"`, `"sql"`, `"codex"`, `"claudecode"`,
  `"geminicli"`, `"jupyter"`, `"duolingo"`, `"numpy"` and `"pandas"`.
- On skillicons, `ai` means Adobe Illustrator; write `"illustrator"` if you want that.
- New icons are downloaded once (`python build.py --fetch-icons`, or
  automatically by the build workflow); until then a "?" tile is shown.
- `--check` rejects unknown IDs. skillicons itself would silently show a blank tile.
- A custom name (shown on hover) looks like `"cpp:C++17"`. A new row is a new
  line, e.g. `databases = ["postgres"]`; quote names with spaces or `&`, e.g.
  `"tools & platforms" = [...]`.
- Each icon links to the skill's website: the official site or reference docs,
  or the Wikipedia article for fields like ML and robotics. Common skills have a
  link built in (`--check` lists any without one); add or change one under
  `[skill_links]`, e.g. `rust = "https://www.rust-lang.org/"`.

**Hide some GitHub stats.** List them in `github.hide_stats`, e.g.
`hide_stats = ["issues", "pull_requests"]`, or set `github.stats = false` to
hide the whole section.

**Include private repositories in GitHub stats (optional token).**
1. On GitHub: *Settings → Developer settings → Personal access tokens → Tokens
   (classic) → Generate new token*. Select the **`repo`** and **`read:user`**
   scopes and set an expiry date.
2. In your profile repository: *Settings → Secrets and variables → Actions →
   New repository secret*, named **`PROFILE_PAT`**, with the token as its value.
3. Renew the token before it expires. Until then the workflows quietly fall
   back to the built-in token, which only sees public data.

Private contributions count in the streak and monthly numbers only if
*Include private contributions on my profile* is on in your GitHub profile
settings.

**Change the layout.** The section order lives in `templates/readme.md.tmpl`;
colors live in `scripts/style.py`, each section's drawing in
`scripts/sections/`, and the F1 design's in `scripts/sections/f1.py`.

## 6. Troubleshooting

**GitHub stats or the game are blank.** They come from the `output` branch,
which the **live** workflow creates. Check that `.github/workflows/` exists in
your repository (see section 2), then open *Actions → live → Run workflow*.

**Images look out of date.** GitHub caches images (its camo proxy, and
raw.githubusercontent.com for 5 minutes). Wait a few minutes and hard-refresh
(`Ctrl+Shift+R`). Live images change once a day.

**The daily refresh stopped.** In public repositories, GitHub disables
scheduled workflows after **60 days without repository activity** (it usually
emails a warning first). Open *Actions → live → Enable workflow*. This project
deliberately doesn't use "keepalive" tricks: the popular keepalive action's
repository was blocked by GitHub in 2025.

**A workflow fails with "Permission denied" or a 403 on push.** This shouldn't
happen, because the workflow files ask for the permission they need. If it
does, open *Settings → Actions → General → Workflow permissions*, choose
*Read and write permissions*, and run the workflow again.

**GitHub's API or the game generator fails.** Nothing breaks: the last
successful images are kept, from `cache/live.json` and the previous files on
the `output` branch. Before the very first success, a quiet "appears after the
first daily update" placeholder is shown instead.

**A "?" tile in skills.** That icon isn't downloaded yet. Run
`python build.py --fetch-icons` or just push.

## 7. Optional: developer tools

Builds and workflows never need these.

`scripts/dev/vendor_font.py` extracts a font's glyph outlines into
`assets/fonts/*.json` (needs `pip install fonttools uharfbuzz`). The banner and
the F1 design draw their text from those outlines, because images in a README
can't load web fonts. Run it only to switch them to another typeface (then set
`FONT` in `scripts/sections/banner.py`); the script's docstring shows the
command, including variable-font settings like
`--axis wght=800 --axis wdth=125`.

## 8. What this depends on

| Dependency | Used for | If it goes down |
|---|---|---|
| GitHub Actions + `actions/checkout` (pinned SHA) | Running the workflows | Nothing updates; the README keeps its last images |
| raw.githubusercontent.com | Serving the live images from the `output` branch | GitHub stats and the game don't load; everything else does |
| GitHub GraphQL API | GitHub stats | Last-known-good images; placeholders before the first success |
| abozanona/pacman-contribution-graph v5.3.2 / Platane/snk v3.5.0 (pinned SHAs) | The contribution game | Previous game kept; a placeholder before the first success |
| skillicons.dev, devicon, Simple Icons (only when adding icons) | Downloading a new icon once | "?" tile for the new icon; existing icons are committed |
| komarev.com (only with `"views"` in `display.badges`) | "Profile views" badge | The badge doesn't load; remove `"views"` |
| shields.io (only with other `display.badges`) | Drawing the other badges from `badges.json` on the `output` branch | Those badges don't load; remove them from `display.badges` |

The typeface of the banner and the F1 design (Mona Sans) is vendored under the
SIL Open Font License; see `assets/fonts/`. Coding-site logos come from Simple
Icons (CC0) and the sites themselves; see `assets/icons/README.md`.
