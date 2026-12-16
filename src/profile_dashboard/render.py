import textwrap

from .activity import contribution_stats, language_breakdown, recent_repositories
from .design import Card
from .snake import animation
from .visuals import deployment_path, dock, hero, lan_traffic, project_flow

ANIMATED_PROJECTS = {"aether": lan_traffic, "taskboard": deployment_path}

SHADES = ("#1e2b4d", "#3d467f", "#625cd3", "#a69aff", "#5be8d0")
PROJECT_STYLES = {
    "aether": ("blue", ("LAN client", "HTTP server", "SSE stream")),
    "taskboard": ("gold", ("API + React", "Build & scan", "Kubernetes")),
    "signal": ("rose", ("SEC filing", "Parse & extract", "Analysis")),
    "cache": ("violet", ("Cache request", "Modulo route", "LRU node")),
    "typeahead": ("mint", ("Search input", "Cache nodes", "SQLite")),
    "limiter": ("gold", ("API call", "Policy registry", "Rate window")),
    "rides": ("blue", ("Ride request", "Spring Boot", "Driver")),
}


def freshness(snapshot):
    stamp = snapshot["fetched_at"]
    if not stamp:
        return "No verified snapshot"
    return ("Cached " if snapshot["stale"] else "Snapshot ") + stamp[:10] + " UTC"


def value(metric):
    if metric is None:
        return "—"
    if isinstance(metric, float):
        return f"{metric:,.0f}"
    if isinstance(metric, int):
        return f"{metric:,}"
    return str(metric).title()


def engineering(design):
    card = Card(design, "Engineering snapshot", 204, "violet")
    card.text("What I build", 44, 70, 42, weight=700)
    domains = (
        ("Systems", "violet"), ("Web", "blue"), ("AI", "rose"), ("Infrastructure", "mint"),
    )
    for i, (name, color) in enumerate(domains):
        x = 44 + i * 201
        card.rect(x, 95, 188, 78, "raised", 16, "border")
        card.rect(x + 15, 110, 23, 4, color, 2)
        card.text(name, x + 15, 149, 26, "ink", 700)
    return card


def project(design, item, phase=1):
    if item["id"] == "dock":
        return dock(design, item)
    accent, labels = PROJECT_STYLES.get(item["id"], ("violet", ()))
    animated_flow = ANIMATED_PROJECTS.get(item["id"])
    summary_lines = textwrap.wrap(item["summary"], width=46, break_long_words=False, break_on_hyphens=False)
    detail_lines = textwrap.wrap(item["points"][0], width=49, break_long_words=False, break_on_hyphens=False)
    height = 280 + 39 * len(summary_lines) + 35 * len(detail_lines) + (73 if labels else 0)
    if animated_flow:
        height += 132
    card = Card(design, item["name"], max(height, 635 if animated_flow else 510), accent)
    card.heading(item["category"], item["name"])
    y = card.paragraph(item["summary"], 44, 207, width=46, size=29, tone="ink")
    if labels:
        project_flow(card, labels, y + 4)
        y += 83
    if animated_flow:
        animated_flow(card, y + 4, phase)
        y += 132
    card.paragraph(item["points"][0], 44, y + 11, width=49, size=25)
    card.tag(" / ".join(item["stack"]), 44, card.height - 29)
    return card


def rows(design, tag, title, entries, accent="violet"):
    card = Card(design, title, 185 + 145 * len(entries), accent)
    card.heading(tag, title)
    for index, (label, detail) in enumerate(entries):
        y = 208 + 145 * index
        card.rect(44, y - 24, 5, 35, accent, 2)
        card.text(label, 65, y, 35, weight=700)
        card.paragraph(detail, 65, y + 47, width=46, size=26)
        if index < len(entries) - 1:
            card.line(44, y + 110, 836, y + 110)
    return card


def skills(design, groups):
    entries = list(groups.items())
    card = Card(design, "Tools and technologies", 172 + 142 * ((len(entries) + 1) // 2))
    card.heading("Technical capabilities", "Tools & technologies")
    accents = ("violet", "blue", "mint", "rose", "gold")
    for i, (group, items) in enumerate(entries):
        x = 44 + i % 2 * 402
        y = 173 + i // 2 * 142
        color = accents[i % len(accents)]
        card.rect(x, y, 388, 130, "raised", 15, "border")
        card.text(group, x + 15, y + 32, 23, color, 700)
        card.paragraph(" · ".join(items), x + 15, y + 61, width=34, size=20)
    return card


def github_cards(design, snapshot, login):
    data = snapshot["data"]
    current = data.get("activity")
    repos = recent_repositories(data.get("repositories", []), login)
    feed = [(repo["name"][:35], "Last push " + repo["pushedAt"][:10]) for repo in repos[:4]]
    recent = rows(design, freshness(snapshot), "Recent engineering",
                  feed or [("Repositories", "Recent push data is unavailable.")])
    if not current:
        empty = rows(design, freshness(snapshot), "GitHub activity",
                     [("Contribution data", "Calendar and statistics are unavailable.")])
        snake = rows(design, "Contribution snake", "Contribution trail",
                     [("Calendar unavailable", "The trail appears when contribution data is available.")])
        return empty, recent, snake, []

    calendar = current["contributionCalendar"]
    weeks = calendar["weeks"][-53:]
    stats = contribution_stats(calendar)
    day, count = stats["busiest"]
    totals = language_breakdown(repos)
    card = Card(design, "GitHub activity and past-year contribution calendar", 765, "mint")
    card.heading(freshness(snapshot), "GitHub activity")
    metrics = [
        (calendar["totalContributions"], "Past-year total"), (data["public_repositories"], "Public repos"),
        (stats["current"], "Current streak"), (stats["longest"], "Longest streak"),
    ]
    for index, (metric, label) in enumerate(metrics):
        x = 44 + index * 200
        color = ("mint", "blue", "violet", "rose")[index]
        card.rect(x, 177, 193, 112, "raised", 14, "border")
        card.text(value(metric), x + 12, 235, 49, color, 700)
        card.text(label, x + 12, 269, 21, "secondary")
    card.rect(34, 309, 812, 130, "background", 15, "border")
    heatmap(card, weeks, 325)
    card.text("Fewer contributions", 44, 468, 25, "muted")
    card.text("More contributions", 836, 468, 25, "muted", anchor="end")
    card.line(44, 488, 836, 488)
    months = stats["months"]
    maximum = max((n for _, n in months), default=0)
    bars = card.gradient("activity-bars", [("0%", "violet", 1), ("100%", "mint", 1)])
    for index, (month, total) in enumerate(months):
        x = 44 + index * 60
        band = round(total / maximum * 59) if maximum else 0
        if band:
            card.rect(x, 584 - band, 40, band, bars, 4)
        card.text(month[5:], x + 20, 610, 23, "muted", mono=True, anchor="middle")
    busy = f"{day.isoformat()} · {count} contributions" if day and count else "—"
    card.text("Busiest day  " + busy, 44, 663, 29)
    card.text("Top languages  " + ", ".join(name for name, _ in totals.most_common(3)), 44, 708, 27)
    snake = Card(design, "Static contribution trail", 336, "mint")
    snake.heading(freshness(snapshot), "Contribution trail")
    heatmap(snake, weeks, 190)
    snake.text("Past-year contribution calendar", 44, 317, 26, "secondary")
    return card, recent, snake, weeks


def heatmap(card, weeks, y):
    for col, week in enumerate(weeks):
        for day in week["contributionDays"]:
            count = day["contributionCount"]
            shade = min(4, count.bit_length())
            card.rect(44 + col * 15, y + day["weekday"] * 15, 12, 12, SHADES[shade], 2)


def competitive(design, title, handle, snapshot, fields, history=False):
    data = snapshot["data"]
    if not data:
        return rows(design, freshness(snapshot), title, [(handle, "Stats unavailable")])
    score_history = [row["rating"] for row in data.get("history", [])]
    show_history = history and len(score_history) > 1
    card = Card(design, title, 565 if show_history else 420, "gold" if history else "rose")
    card.heading(freshness(snapshot), title)
    for i, (key, label) in enumerate(fields):
        x, y = 44 + i % 3 * 265, 233 + i // 3 * 105
        display = value(data.get(key))
        metric_size = min(42, 390 // max(1, len(display)))
        card.text(display, x, y, metric_size, card.accent, 700)
        card.text(label, x, y + 37, 27, "muted")
    if show_history:
        card.line(44, 430, 836, 430)
        card.tag("Contest rating history", 44, 475)
        card.sparkline(score_history, 45, 493, 785, 39)
    return card


def render(root, config, snapshots):
    design, profile = config["design"], config["profile"]
    github, recent, snake, weeks = github_cards(design, snapshots["github"], profile["github"])
    cards = {
        "hero": hero(design, profile), "engineering": engineering(design), "skills": skills(design, config["skills"]),
        "github-activity": github, "recent": recent, "snake": snake,
        "codeforces": competitive(design, "Codeforces", profile["codeforces"], snapshots["codeforces"], [
            ("rating", "Rating"), ("max_rating", "Peak rating"), ("contest_count", "Rated contests"),
            ("rank", "Rank"), ("max_rank", "Peak rank"),
        ], history=True),
        "leetcode": competitive(design, "LeetCode", profile["leetcode"], snapshots["leetcode"], [
            ("solved_total", "Solved"), ("easy", "Easy"), ("medium", "Medium"),
            ("hard", "Hard"), ("contest_rating", "Contest rating"), ("contest_count", "Contests"),
        ]),
        "open-source": rows(design, "Open-source engineering", "Desktop software", [
            ("COSMIC Glass Dock", "Per-user installation, a published checksum and a recovery guide."),
        ]),
        "contributions": rows(design, "External contributions", "Pull requests",
                              [(c["title"], c["status"] + " · " + c["summary"])
                               for c in config["contributions"]]),
        "roadmap": rows(design, "Current focus", "What I’m exploring", [
            ("Systems & backend", " · ".join(profile["focus"][:2])),
            ("Practice & collaboration", " · ".join(profile["focus"][2:])),
        ]),
    }
    closing = Card(design, "Contact Harsha Shetty", 277, "mint")
    closing.tag("Contact")
    closing.text("Harsha Shetty", 44, 132, 53, weight=700)
    closing.line(44, 160, 836, 160)
    closing.paragraph("Build it, measure it, and make it easier to understand.", 44, 219, width=44, size=31)
    cards["closing"] = closing

    for item in config["projects"]:
        cards["projects/" + item["id"]] = project(design, item)
    generated = root / "generated"
    for name, card in cards.items():
        card.write(generated / (name + ".svg"))
    animation(generated / "snake.gif", weeks)
    return weeks
