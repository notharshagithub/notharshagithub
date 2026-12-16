import math

from .design import FULL, TILE, Card, wrapped
from .art import CONTACTS, banner, contact, tools_banner
from .visuals import dock, lan_traffic, project_flow

PROJECT_STYLES = {
    "aether": ("blue", ("LAN client", "HTTP server", "SSE stream")),
    "signal": ("rose", ("SEC filing", "Parse & extract", "Analysis")),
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


def project(design, item):
    if item["id"] == "dock":
        return dock(design, item)
    accent, labels = PROJECT_STYLES.get(item["id"], ("violet", ()))
    has_traffic_diagram = item["id"] == "aether"
    body = TILE["body"]
    summary_width = 40
    detail_width = 45
    summary = wrapped(item["summary"], summary_width)
    detail = wrapped(item["points"][0], detail_width)
    height = 279 + (body + 10) * len(summary) + (31 + 10) * len(detail)
    height += 83 if labels else 0
    height += 132 if has_traffic_diagram else 0
    height = max(height, 665 if has_traffic_diagram else 535)
    card = Card(design, item["name"], height, accent, compact=True)
    card.heading(item["category"], item["name"])
    y = card.paragraph(item["summary"], 44, 207, width=summary_width, tone="ink")
    if labels:
        project_flow(card, labels, y + 4)
        y += 83
    if has_traffic_diagram:
        lan_traffic(card, y + 4, phase=1)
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


def activity_card(design, snapshot):
    current = snapshot["data"].get("activity")
    if not current:
        return rows(design, freshness(snapshot), "GitHub activity",
                    [("Contribution data", "Calendar and statistics are unavailable.")], compact=False)

    calendar = current["contributionCalendar"]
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
    return card


def render(root, config, snapshots):
    design, profile = config["design"], config["profile"]
    cards = {
        "git-workflow": banner(design, profile),
        "skills": skills(design, config["skills"]),
        "activity-mix": activity_card(design, snapshots["github"]),
        "tools": tools_banner(design),
    }

    for item in config["projects"]:
        cards["projects/" + item["id"]] = project(design, item)
    for key in CONTACTS:
        cards[key] = contact(design, key)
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
