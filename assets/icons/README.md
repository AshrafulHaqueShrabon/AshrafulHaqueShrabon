# Icons

Every icon exists twice: `<name>.svg` on the dark tile and `<name>-light.svg` on
the light tile, matching GitHub's dark and light themes.

| Folder | What | Source / license |
|---|---|---|
| `vendor/` | Skill icons, fetched once per icon ID and committed | [skillicons.dev](https://skillicons.dev) (MIT, [LICENSE-skill-icons.txt](LICENSE-skill-icons.txt)); NumPy and pandas glyphs from [devicon](https://devicon.dev) v2.17.0 (MIT, [LICENSE-devicon.txt](LICENSE-devicon.txt)); Claude, Google Gemini, Jupyter and Duolingo glyphs from [Simple Icons](https://simpleicons.org) v16.40.0 (CC0 1.0); each placed on the same tile |
| `custom/` | `ml` (neural network), `ai` (microchip), `cp` (trophy), `robotics` (robot), `sql` (database) and `codex` (terminal prompt) tiles | Original art for this project |
| `judges/` | Coding-site logos on the profile buttons, `<site>.svg` (dark) and `<site>-light.svg` | Codeforces, LeetCode, CodeChef, HackerRank: [Simple Icons](https://simpleicons.org) v16.40.0 glyphs (CC0 1.0) in brand colors (Codeforces' three bar colors from its favicon). AtCoder (crest, without the wordmark), beecrowd and vjudge: each site's own favicon, embedded as a small PNG; AtCoder is drawn white in dark mode. CSES has no icon: the "C" of its wordmark, a little deeper on light backgrounds |
| `registry.json` | Valid skillicons IDs and short aliases (`py` → `python`) | skillicons.dev API + its source; used by `build.py --check` |

Brand logos remain trademarks of their owners and are shown only to name the
skills and sites. `python build.py --fetch-icons` downloads icons added to `[skills]` in
profile.toml (the build workflow runs it on every push); until then a "?" tile
is shown.
