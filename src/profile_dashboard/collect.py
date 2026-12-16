import json
import os
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

GITHUB = "https://api.github.com/graphql"
LEETCODE = "https://leetcode.com/graphql/"
CODEFORCES = "https://codeforces.com/api/"
GITHUB_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 50, after: $cursor, privacy: PUBLIC, ownerAffiliations: OWNER,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        nameWithOwner name description url pushedAt updatedAt homepageUrl isFork isArchived
        stargazerCount forkCount licenseInfo { spdxId }
        repositoryTopics(first: 6) { nodes { topic { name } } }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
      }
    }
    contributionsCollection {
      totalCommitContributions totalPullRequestContributions
      totalPullRequestReviewContributions totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
  }
}
"""
LEETCODE_QUERY = """
query($username: String!) {
  matchedUser(username: $username) { submitStatsGlobal { acSubmissionNum { difficulty count } } }
  userContestRanking(username: $username) { rating attendedContestsCount }
}
"""


def request(url, payload=None, headers=None, minimum_delay=0):
    data = json.dumps(payload).encode() if payload else None
    req = Request(url, data=data, headers={
        "Accept": "application/json", "Content-Type": "application/json",
        "User-Agent": "profile-dashboard/1.0", **(headers or {}),
    })
    for attempt in range(2):
        try:
            with urlopen(req, timeout=15) as response:
                return json.load(response)
        except HTTPError as error:
            retry_after = error.headers.get("Retry-After")
            reset = error.headers.get("X-RateLimit-Reset")
            rate_limited = error.code in {403, 429} and (
                error.code == 429 or retry_after or error.headers.get("X-RateLimit-Remaining") == "0")
            if attempt or not (rate_limited or error.code in {502, 503, 504}):
                raise
            delay = max(2, minimum_delay)
            if retry_after:
                try:
                    delay = max(delay, int(retry_after))
                except ValueError:
                    raise error from None
            elif rate_limited and reset and reset.isdigit():
                delay = max(delay, int(reset) - time.time() + 1)
            elif rate_limited:
                raise
            if delay > 30:
                raise
            time.sleep(delay)
        except URLError:
            if attempt:
                raise
            time.sleep(max(2, minimum_delay))


def graph(url, query, variables, headers=None):
    reply = request(url, {"query": query, "variables": variables}, headers)
    if reply.get("errors") or not isinstance(reply.get("data"), dict):
        raise ValueError("GraphQL data unavailable")
    return reply["data"]


def github(login):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise ValueError("GitHub credentials unavailable")
    repos = []
    cursor = None
    while True:
        query = GITHUB_QUERY if cursor is None else GITHUB_QUERY.split("    contributionsCollection")[0] + "  }\n}"
        user = graph(GITHUB, query, {"login": login, "cursor": cursor},
                     {"Authorization": f"Bearer {token}"})["user"]
        page = user["repositories"]
        if cursor is None:
            activity = user["contributionsCollection"]
            count = page["totalCount"]
            if not activity["contributionCalendar"]["weeks"]:
                raise ValueError("GitHub calendar unavailable")
        repos.extend(repo for repo in page["nodes"] if repo)
        if not page["pageInfo"]["hasNextPage"]:
            break
        next_cursor = page["pageInfo"]["endCursor"]
        if not next_cursor or next_cursor == cursor:
            raise ValueError("Invalid GitHub cursor")
        cursor = next_cursor
    return {"public_repositories": count, "repositories": repos, "activity": activity}


def codeforces(handle):
    def call(method, parameter):
        result = request(CODEFORCES + method + "?" + urlencode({parameter: handle}), minimum_delay=2)
        if result["status"] != "OK":
            raise ValueError("Codeforces data unavailable")
        return result["result"]

    info = call("user.info", "handles")[0]
    time.sleep(2)
    ratings = sorted(call("user.rating", "handle"), key=lambda item: item["ratingUpdateTimeSeconds"])
    return {
        "rating": info.get("rating"), "max_rating": info.get("maxRating"),
        "rank": info.get("rank"), "max_rank": info.get("maxRank"),
        "contest_count": len(ratings),
        "history": [{"timestamp": item["ratingUpdateTimeSeconds"], "rating": item["newRating"]}
                    for item in ratings],
    }


def leetcode(username):
    data = graph(LEETCODE, LEETCODE_QUERY, {"username": username},
                 {"Referer": "https://leetcode.com/", "Origin": "https://leetcode.com"})
    rows = data["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]
    counts = {item["difficulty"]: item["count"] for item in rows}
    if not isinstance(counts.get("All"), int):
        raise ValueError("LeetCode solved total unavailable")
    rank = data.get("userContestRanking") or {}
    return {
        "solved_total": counts["All"], "easy": counts.get("Easy"), "medium": counts.get("Medium"),
        "hard": counts.get("Hard"), "contest_rating": rank.get("rating"),
        "contest_count": rank.get("attendedContestsCount"),
    }


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
    temporary.replace(path)


def cached(directory, name):
    for location in ("live", "fallback"):
        path = directory / location / f"{name}.json"
        if path.exists():
            snapshot = json.loads(path.read_text())
            if snapshot.get("source") == name and snapshot.get("data") and snapshot.get("fetched_at"):
                return snapshot
    return {"source": name, "fetched_at": None, "stale": True,
            "error": "No verified snapshot", "data": {}}


def snapshot(directory: Path, name, callback, refresh):
    last = cached(directory, name)
    if not refresh:
        return last
    try:
        data = callback()
    except (ValueError, OSError, KeyError, TypeError, IndexError) as error:
        # Persist a safe category only. Upstream response bodies can contain sensitive data.
        last = {**last, "stale": True, "error": type(error).__name__}
        if last["fetched_at"]:
            write_json(directory / "live" / f"{name}.json", last)
        print(f"{name}: {type(error).__name__}; using cached data when available")
        return last
    result = {"source": name, "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
              "stale": False, "error": None, "data": data}
    write_json(directory / "live" / f"{name}.json", result)
    return result
