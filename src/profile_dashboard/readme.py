from .activity import contribution_stats, recent_repositories


def write(root, config, snapshots, has_animation):
    profile = config["profile"]
    github = "https://github.com/" + profile["github"]
    contacts = (f'**[Portfolio]({profile["portfolio"]})**　 ·　 [LinkedIn]({profile["linkedin"]})'
                f'　 ·　 [Email](mailto:{profile["email"]})')
    lines = []

    def motion(name, title, static, target):
        gif = f"generated/{name}-motion.gif"
        if (root / gif).is_file():
            lines.extend([f'<a href="{target}"><picture>',
                          f'  <source media="(prefers-reduced-motion: reduce)" srcset="{static}">',
                          f'  <img width="100%" src="{gif}" alt="{title}">',
                          '</picture></a>', ''])
        else:
            lines.extend([f"[![{title}]({static})]({target})", ""])

    motion("hero", profile["name"] + " · Software Engineer", "generated/hero.svg", profile["portfolio"])
    lines.extend([contacts, "", "I build software for Linux desktops, local networks and the web. "
                  "My projects also explore AI tools, distributed systems and infrastructure.", "",
                  "## Featured projects", ""])
    systems = []
    for item in config["projects"]:
        slug = item["id"]
        url = github + "/" + item["repo"]
        static = f"generated/projects/{slug}.svg"
        if "systems" in item["sections"]:
            systems.append(f'| [{item["name"]}]({url}) | {item["points"][0]} '
                           f'[Diagram]({static}) |')
        if "featured" not in item["sections"]:
            continue
        motion(slug, item["name"], static, url)
        lines.extend([item["summary"] + " " + " ".join(item["points"]), "",
                      " · ".join(item["stack"]) + f"　 [Source ↗]({url}) · [Details]({static})"
                      + (f" · [Install guide]({url}/blob/main/docs/GUIDE.md)" if slug == "dock" else ""), ""])

    lines.extend(["## Systems and backend engineering", "", "| Project | Design |", "|---|---|", *systems, "",
                  "## Technical capabilities", "", "| Area | Tools and technologies |", "|---|---|"])
    for group, items in config["skills"].items():
        lines.append(f'| **{group}** | {", ".join(items)} |')

    lines.extend(["", "## GitHub activity", "", "![Contribution calendar and monthly totals](generated/github-activity.svg)", ""])
    data = snapshots["github"]["data"]
    if data.get("activity"):
        activity = data["activity"]
        calendar = activity["contributionCalendar"]
        stats = contribution_stats(calendar)
        lines.extend([f'{calendar["totalContributions"]:,} contributions · '
                      f'{stats["current"]} day current streak · {stats["longest"]} day longest streak', "",
                      f'{activity["totalCommitContributions"]:,} commits · '
                      f'{activity["totalPullRequestContributions"]:,} pull requests · '
                      f'{activity["totalPullRequestReviewContributions"]:,} reviews · '
                      f'{activity["totalIssueContributions"]:,} issues', ""])
    lines.extend(["### Recent pushes", ""])
    for repo in recent_repositories(data.get("repositories", []), profile["github"])[:4]:
        lines.append(f'- [{repo["name"]}](https://github.com/{repo["nameWithOwner"]}) · {repo["pushedAt"][:10]}')
    lines.extend(["", f"[All repositories]({github}?tab=repositories)", "", "### External contributions", ""])
    for entry in config["contributions"]:
        url = f'https://github.com/{entry["repo"]}/pull/{entry["number"]}'
        lines.append(f'- **{entry["status"]}** · [{entry["title"]} #{entry["number"]}]({url}) — {entry["summary"]}')

    lines.extend(["", "## Competitive programming", "", "| Codeforces | LeetCode |", "|---|---|",
                  f'| [@{profile["codeforces"]}](https://codeforces.com/profile/{profile["codeforces"]}) '
                  f'| [@{profile["leetcode"]}](https://leetcode.com/u/{profile["leetcode"]}/) |'])
    cf, lc = snapshots["codeforces"], snapshots["leetcode"]

    def metric(snapshot, key, label):
        number = snapshot["data"].get(key)
        return f"**{number}** {label}" if number is not None else f"{label} unavailable"

    for left, right in [(("rating", "rating"), ("solved_total", "solved")),
                        (("max_rating", "peak rating"), ("easy", "easy")),
                        (("contest_count", "rated contests"), ("medium", "medium")),
                        (("rank", "rank"), ("hard", "hard"))]:
        lines.append(f"| {metric(cf, *left)} | {metric(lc, *right)} |")
    stamps = [("Cached " if s["stale"] else "") + (s["fetched_at"] or "Unavailable")[:10] for s in (cf, lc)]
    lines.extend([f'| {stamps[0]} | {stamps[1]} |', "",
                  "[Rating history](generated/codeforces.svg) · [LeetCode contest snapshot](generated/leetcode.svg)", "",
                  "## Current focus", "", " · ".join(profile["focus"]), "", "### Contribution trail", ""])
    if has_animation:
        lines.extend(['<picture><source media="(prefers-reduced-motion: reduce)" srcset="generated/snake.svg">'
                      '<img width="100%" src="generated/snake.gif" alt="Contribution snake"></picture>', ""])
    lines.extend(["[Static calendar](generated/snake.svg) · [Static hero](generated/hero.svg)", "",
                  "## Contact", "", "Build it, measure it, and make it easier to understand.", "", contacts, ""])
    (root / "README.md").write_text("\n".join(lines))
