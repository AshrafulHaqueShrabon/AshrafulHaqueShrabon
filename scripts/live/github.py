"""GitHub GraphQL: profile numbers, language bytes and the daily contribution calendar.

Needs a token: GITHUB_TOKEN in Actions (public data), or the optional
PROFILE_PAT secret to include private repositories. Two requests (more for
users with over 100 repositories):

1. profile: counts, stars and languages over the user's own non-fork repos;
2. calendar: one aliased contributionsCollection per year since the account
   was created (the API allows at most one year per collection), which gives
   all-time contributions and commits, and the days for streaks.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from .http import HTTP, FetchError

URL = "https://api.github.com/graphql"
PROFILE = """query profile($login: String!, $after: String) {
  user(login: $login) {
    login
    createdAt
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositories(first: 100, after: $after, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
  }
}"""
YEAR = ('y{year}: contributionsCollection(from: "{start}", to: "{end}") '
        '{{ totalCommitContributions contributionCalendar {{ weeks {{ contributionDays {{ date contributionCount }} }} }} }}')


def _user(payload: object) -> dict:
    if not isinstance(payload, dict) or payload.get("errors"):
        errors = payload.get("errors") if isinstance(payload, dict) else None
        raise FetchError(f"github: {errors[0].get('message') if errors else 'unexpected response'}")
    user = (payload.get("data") or {}).get("user")
    if not user:
        raise FetchError("github: user not found")
    return user


def calendar_query(first_year: int, now: datetime) -> str:
    parts = []
    for year in range(first_year, now.year + 1):
        end = f"{year}-12-31T23:59:59Z" if year < now.year else now.strftime("%Y-%m-%dT%H:%M:%SZ")
        parts.append(YEAR.format(year=year, start=f"{year}-01-01T00:00:00Z", end=end))
    return "query calendar($login: String!) { user(login: $login) { " + " ".join(parts) + " } }"


def parse(pages: list[object], calendar: object, today: date) -> dict:
    """Everything the stats cards need, in a compact cacheable form."""
    first = _user(pages[0])
    sizes: dict[str, int] = {}
    colors: dict[str, str | None] = {}
    stars = 0
    for page in pages:
        for repo in _user(page)["repositories"]["nodes"]:
            stars += repo.get("stargazerCount") or 0
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                sizes[name] = sizes.get(name, 0) + edge["size"]
                colors[name] = edge["node"].get("color")
    ordered = sorted(sizes.items(), key=lambda kv: (-kv[1], kv[0]))

    days: dict[str, int] = {}
    commits = 0
    for key, collection in sorted(_user(calendar).items()):
        if not key.startswith("y") or not collection:
            continue
        commits += collection.get("totalCommitContributions") or 0
        for week in collection["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                if day["date"] <= today.isoformat():
                    days[day["date"]] = day["contributionCount"]
    start = min(days) if days else today.isoformat()
    counts = []
    cursor = date.fromisoformat(start)
    while cursor <= today:
        counts.append(days.get(cursor.isoformat(), 0))
        cursor += timedelta(days=1)

    return {
        "handle": first["login"],
        "created": first["createdAt"][:10],
        "languages": [[n, s, colors[n]] for n, s in ordered],
        "stats": {
            "commits": commits,
            "pull_requests": first["pullRequests"]["totalCount"],
            "issues": first["issues"]["totalCount"],
            "stars": stars,
            "repositories": first["repositories"]["totalCount"],
            "followers": first["followers"]["totalCount"],
        },
        "calendar": {"start": start, "counts": counts},
    }


def fetch(login: str, token: str, http: HTTP, now: datetime | None = None) -> dict:
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    headers = {"Authorization": f"bearer {token}"}
    variables: dict = {"login": login, "after": None}
    pages = []
    for _ in range(10):  # up to 1000 repositories
        page = http.post_json(URL, {"query": PROFILE, "variables": variables}, headers)
        pages.append(page)
        info = _user(page)["repositories"]["pageInfo"]
        if not info["hasNextPage"]:
            break
        variables["after"] = info["endCursor"]
    first_year = int(_user(pages[0])["createdAt"][:4])
    calendar = http.post_json(URL, {"query": calendar_query(first_year, now), "variables": {"login": login}}, headers)
    return parse(pages, calendar, now.date())
