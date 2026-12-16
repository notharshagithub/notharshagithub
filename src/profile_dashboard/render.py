import textwrap

from .activity import contribution_stats, language_breakdown, recent_repositories
from .design import Card
from .snake import animation

SHADES = ("#222223", "#525254", "#858588", "#b6b6b8", "#f4f4f2")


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


def hero(design, profile):
    card = Card(design, f'{profile["name"]} · {profile["role"]}', 406)
    card.tag("Software engineering portfolio", 48, 67)
    card.line(48, 94, 832, 94)
    card.text(profile["name"], 44, 186, 76, weight=700)
    card.text(profile["role"], 47, 245, 43, "secondary")
    card.text("Builder · Problem solver", 48, 303, 32)
    card.tag("@" + profile["github"], 48, 366)
    for x in range(640, 829, 26):
        for y in range(122, 367, 26):
            card.shape("circle", cx=x, cy=y, r=1.5, fill="border")
    for index, (x, y) in enumerate(((658, 286), (722, 228), (773, 262), (815, 168), (810, 326))):
        if index:
            card.line(px, py, x, y, "muted")
        card.shape("circle", cx=x, cy=y, r=6, fill="ink")
        px, py = x, y
    return card


def engineering(design):
    card = Card(design, "Engineering snapshot", 305)
    card.heading("Engineering snapshot", "What I build")
    card.paragraph("Systems and backend services, web products, AI tools and delivery pipelines.", 44, 213)
    card.tag("Design  /  Build  /  Operate", 44, 275)
    return card


def project(design, item):
    flagship = item["id"] == "dock"
    summary_lines = textwrap.wrap(item["summary"], width=48, break_long_words=False, break_on_hyphens=False)
    detail_lines = textwrap.wrap(item["points"][0], width=48, break_long_words=False, break_on_hyphens=False)
    height = 270 + 40 * len(summary_lines) + 36 * len(detail_lines)
    card = Card(design, item["name"], 472 if flagship else height)
    card.heading(item["category"], item["name"])
    y = card.paragraph(item["summary"], 44, 210)
    if flagship:
        card.diagram(("Install per user", "Preview dock", "Restore stock"), 285)
        card.tag("Python / GTK / Cairo / Wayland", 44, 399)
        card.text("Pop!_OS 24.04 LTS", 44, 440, 29, "secondary")
    else:
        card.paragraph(item["points"][0], 44, y + 14, size=26)
        card.tag(" / ".join(item["stack"]), 44, height - 32)
    return card


def rows(design, tag, title, entries):
    card = Card(design, title, 185 + 145 * len(entries))
    card.heading(tag, title)
    for index, (label, detail) in enumerate(entries):
        y = 208 + 145 * index
        card.text(label, 44, y, 35, weight=700)
        card.paragraph(detail, 44, y + 47, size=27)
        if index < len(entries) - 1:
            card.line(44, y + 110, 836, y + 110)
    return card


def skills(design, groups):
    return rows(design, "Technical capabilities", "Tools & technologies",
                [(group, " · ".join(items)) for group, items in groups.items()])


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
    card = Card(design, "GitHub activity and past-year contribution calendar", 740)
    card.heading(freshness(snapshot), "GitHub activity")
    metrics = [
        (calendar["totalContributions"], "Past-year total"), (data["public_repositories"], "Public repos"),
        (stats["current"], "Current streak"), (stats["longest"], "Longest streak"),
    ]
    for index, (metric, label) in enumerate(metrics):
        x = 44 + index * 202
        card.text(value(metric), x, 228, 53, weight=700)
        card.text(label, x, 270, 26, "secondary")
    heatmap(card, weeks, 320)
    card.text("Fewer contributions", 44, 452, 25, "muted")
    card.text("More contributions", 836, 452, 25, "muted", anchor="end")
    card.line(44, 475, 836, 475)
    months = stats["months"]
    maximum = max((n for _, n in months), default=0)
    for index, (month, total) in enumerate(months):
        x = 44 + index * 60
        band = round(total / maximum * 59) if maximum else 0
        if band:
            card.rect(x, 574 - band, 40, band, "secondary", 4)
        card.text(month[5:], x + 20, 610, 23, "muted", mono=True, anchor="middle")
    busy = f"{day.isoformat()} · {count} contributions" if day and count else "—"
    card.text("Busiest day  " + busy, 44, 663, 29)
    card.text("Top languages  " + ", ".join(name for name, _ in totals.most_common(3)), 44, 708, 27)
    snake = Card(design, "Static contribution trail", 336)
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
    card = Card(design, title, 565 if show_history else 420)
    card.heading(freshness(snapshot), title)
    for i, (key, label) in enumerate(fields):
        x, y = 44 + i % 3 * 265, 233 + i // 3 * 105
        display = value(data.get(key))
        metric_size = min(42, 390 // max(1, len(display)))
        card.text(display, x, y, metric_size, weight=700)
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
    closing = Card(design, "Contact Harsha Shetty", 277)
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
