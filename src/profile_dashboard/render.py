import math

from .activity import recent_repositories
from .design import FULL, TILE, Card, wrapped
from .snake import animation
from .art import CONTACTS, banner, contact, section_art
from .visuals import deployment_path, dock, lan_traffic, project_flow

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
    card.text("What I build", 44, 70, FULL["title"], weight=700)
    domains = (
        ("Systems", "violet"), ("Web", "blue"), ("AI", "rose"), ("Infrastructure", "mint"),
    )
    for i, (name, color) in enumerate(domains):
        x = 44 + i * 201
        card.rect(x, 95, 188, 78, "raised", 16, "border")
        card.rect(x + 15, 110, 23, 4, color, 2)
        card.text(name, x + 12, 149, FULL["label"], "ink", 700)
    return card


def project(design, item, phase=1):
    if item["id"] == "dock":
        return dock(design, item)
    accent, labels = PROJECT_STYLES.get(item["id"], ("violet", ()))
    animated_flow = ANIMATED_PROJECTS.get(item["id"])
    body = TILE["body"]
    summary_width = 40
    detail_width = 45
    summary = wrapped(item["summary"], summary_width)
    detail = wrapped(item["points"][0], detail_width)
    height = 279 + (body + 10) * len(summary) + (31 + 10) * len(detail)
    height += 83 if labels else 0
    height += 132 if animated_flow else 0
    height = max(height, 665 if animated_flow else 535)
    card = Card(design, item["name"], height, accent, compact=True)
    card.heading(item["category"], item["name"])
    y = card.paragraph(item["summary"], 44, 207, width=summary_width, tone="ink")
    if labels:
        project_flow(card, labels, y + 4)
        y += 83
    if animated_flow:
        animated_flow(card, y + 4, phase)
        y += 132
    card.paragraph(item["points"][0], 44, y + 11, width=detail_width, size=31)
    card.tag(" / ".join(item["stack"]), 44, card.height - 29)
    return card


def rows(design, tag, title, entries, accent="violet", compact=True):
    detail_size = 31 if compact else FULL["body"]
    detail_width = 43 if compact else 55
    heights = [91 + (detail_size + 10) * len(wrapped(detail, detail_width)) for _, detail in entries]
    card = Card(design, title, 183 + sum(heights), accent, compact=compact)
    y = 213
    card.heading(tag, title)
    for index, ((label, detail), height) in enumerate(zip(entries, heights)):
        card.rect(44, y - 24, 5, 35, accent, 2)
        card.text(label, 65, y, 40 if compact else 29, weight=700)
        card.paragraph(detail, 65, y + 45, width=detail_width, size=detail_size)
        if index < len(entries) - 1:
            card.line(44, y + height - 25, 836, y + height - 25)
        y += height
    return card


def skills(design, groups):
    entries = list(groups.items())
    group_width = 28
    values = [" · ".join(items) for _, items in entries]
    row_height = 77 + max((len(wrapped(value, group_width)) for value in values), default=1) * 32
    card = Card(design, "Tools and technologies", 172 + row_height * ((len(entries) + 1) // 2))
    card.heading("Technical capabilities", "Tools & technologies")
    accents = ("violet", "blue", "mint", "rose", "gold")
    for i, ((group, _), value) in enumerate(zip(entries, values)):
        x = 44 + i % 2 * 402
        y = 173 + i // 2 * row_height
        color = accents[i % len(accents)]
        card.rect(x, y, 388, row_height - 12, "raised", 15, "border")
        card.text(group, x + 15, y + 35, FULL["body"], color, 700)
        for index, line in enumerate(wrapped(value, group_width)):
            card.text(line.strip(" ·"), x + 15, y + 68 + index * 32, 22, "secondary")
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
                     [("Contribution data", "Calendar and statistics are unavailable.")], compact=False)
        snake = rows(design, "Contribution snake", "Contribution trail",
                     [("Calendar unavailable", "The trail appears when contribution data is available.")])
        return empty, recent, snake, []

    calendar = current["contributionCalendar"]
    weeks = calendar["weeks"][-53:]
    total = calendar["totalContributions"]
    parts = [
        ("Commits", current["totalCommitContributions"], "violet"),
        ("Pull requests", current["totalPullRequestContributions"], "mint"),
        ("Reviews", current["totalPullRequestReviewContributions"], "rose"),
        ("Issues", current["totalIssueContributions"], "gold"),
    ]
    counted = sum(n for _, n, _ in parts)
    if total > counted:
        parts.append(("Other contributions", total - counted, "blue"))
    card = Card(design, "Contributions by type over the past year", 380, panel=False)
    field = card.gradient("twilight", [("0%", "#221943", 1), ("100%", "#07192b", 1)])
    card.rect(1, 1, 878, 378, field, 26, "border")
    card.shape("circle", cx=189, cy=190, r=150, fill="none", stroke="border", stroke_dasharray="2 7")
    card.shape("circle", cx=189, cy=190, r=125, fill="background", stroke="raised", stroke_width=19)
    circumference = math.tau * 125
    offset = 0
    card.tag("Past year", 391, 58, "mint")
    for i, (label, number, color) in enumerate(parts):
        length = circumference * number / max(total, counted, 1)
        if number:
            card.shape("circle", cx=189, cy=190, r=125, fill="none", stroke=color,
                       stroke_width=19, stroke_dasharray=f"{length:.3f} {circumference:.3f}",
                       stroke_dashoffset=round(-offset, 3), transform="rotate(-90 189 190)")
        offset += length
        y = 111 + i * 52
        card.shape("circle", cx=401, cy=y-9, r=7, fill=color)
        card.text(label, 426, y, 26, "secondary")
        card.text(value(number), 826, y, 27, color, 700, anchor="end")
    card.text(value(total), 189, 196, 54 if total < 10000 else 36, weight=700, anchor="middle")
    card.text("contributions", 189, 233, 21, "secondary", anchor="middle")
    snake = Card(design, "Static contribution trail", 357, "mint", compact=True)
    snake.heading(freshness(snapshot), "Contribution trail")
    heatmap(snake, weeks, 190)
    snake.text("Past-year contribution calendar", 44, 319, TILE["body"], "secondary")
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
    card = Card(design, title, 565 if show_history else 420, "gold" if history else "rose", compact=True)
    card.heading(freshness(snapshot), title)
    for i, (key, label) in enumerate(fields):
        x, y = 44 + i % 3 * 265, 233 + i // 3 * 105
        display = value(data.get(key))
        metric_size = min(50, 390 // max(1, len(display)))
        card.text(display, x, y, metric_size, card.accent, 700)
        card.text(label, x, y + 37, TILE["label"], "muted")
    if show_history:
        card.line(44, 430, 836, 430)
        card.tag("Contest rating history", 44, 475)
        card.sparkline(score_history, 45, 493, 785, 39)
    return card


def render(root, config, snapshots):
    design, profile = config["design"], config["profile"]
    github, recent, snake, weeks = github_cards(design, snapshots["github"], profile["github"])
    cards = {
        "git-workflow": banner(design, profile), "engineering": engineering(design), "skills": skills(design, config["skills"]),
        "activity-mix": github, "recent": recent, "snake": snake,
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
    closing.text("Harsha Shetty", 44, 132, TILE["title"], weight=700)
    closing.line(44, 160, 836, 160)
    closing.paragraph("Build it, measure it, and make it easier to understand.", 44, 219, width=45, size=TILE["body"])
    cards["closing"] = closing

    for item in config["projects"]:
        cards["projects/" + item["id"]] = project(design, item)
    for key in CONTACTS:
        cards[key] = contact(design, key)
    for section in ("systems", "tools"):
        cards[section] = section_art(design, section)
    colors = ("mint", "blue", "rose", "gold", "violet")
    symbols = ("<>", "{}", "//", "DB", ">_", "AI", "#", "+")
    for index, group in enumerate(config["skills"]):
        icon = Card(design, group, 880, panel=False)
        icon.rect(0, 0, 880, 880, colors[index % len(colors)], 210)
        icon.text(symbols[index % len(symbols)], 440, 590, 460, "background", 700, mono=True, anchor="middle")
        cards[f"icons/{index}"] = icon
    generated = root / "generated"
    for name, card in cards.items():
        card.write(generated / (name + ".svg"))
    animation(generated / "snake.gif", weeks)
    return weeks
