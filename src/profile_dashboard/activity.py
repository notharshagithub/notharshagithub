from collections import Counter, defaultdict
from datetime import date, timedelta


def contribution_stats(calendar):
    days = sorted(
        ((date.fromisoformat(day["date"]), day["contributionCount"])
         for week in calendar["weeks"] for day in week["contributionDays"]),
        key=lambda entry: entry[0],
    )
    months = defaultdict(int)
    streak = longest = 0
    previous = None
    for day, count in days:
        months[day.strftime("%Y-%m")] += count
        if count:
            streak = streak + 1 if previous and day - previous == timedelta(days=1) else 1
            longest = max(longest, streak)
        else:
            streak = 0
        previous = day
    busiest = max(days, key=lambda pair: pair[1], default=(None, 0))
    return {
        "days": days, "months": list(months.items()), "current": streak,
        "longest": longest, "busiest": busiest,
    }


def recent_repositories(repositories, login):
    eligible = (
        repo for repo in repositories
        if not repo.get("isFork") and not repo.get("isArchived") and repo.get("pushedAt")
        and repo.get("nameWithOwner", "").casefold() != f"{login}/{login}".casefold()
    )
    return sorted(eligible, key=lambda repo: repo["pushedAt"], reverse=True)


def language_breakdown(repositories):
    totals = Counter()
    for repo in repositories:
        for language in repo.get("languages", {}).get("edges", []):
            totals[language["node"]["name"]] += language["size"]
    return totals
