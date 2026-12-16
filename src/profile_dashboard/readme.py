from .activity import contribution_stats, language_breakdown, recent_repositories


def write(root, config, snapshots, has_animation):
    profile = config["profile"]
    github = "https://github.com/" + profile["github"]
    contacts = (f'**[Portfolio]({profile["portfolio"]})**　 ·　 [LinkedIn]({profile["linkedin"]})'
                f'　 ·　 [Email](mailto:{profile["email"]})')
    lines = []

    def motion(name, title, static, target):
        gif = f"generated/{name}-motion.gif"
        if (root / gif).is_file():
            lines.extend([f'<a href="{target}"><picture>'
                          f'  <source media="(prefers-reduced-motion: reduce)" srcset="{static}">'
                          f'  <img width="100%" src="{gif}" alt="{title}">'
                          '</picture></a>', ''])
        else:
            lines.extend([f"[![{title}]({static})]({target})", ""])

    motion("hero", profile["name"] + " · Software Engineer", "generated/hero.svg", profile["portfolio"])
    lines.extend([contacts, "", "I build software for Linux desktops, local networks and the web. "
                  "My projects also explore AI tools, distributed systems and infrastructure.", "",
                  "## Featured projects", ""])
    for item in config["projects"]:
        slug = item["id"]
        url = github + "/" + item["repo"]
        static = f"generated/projects/{slug}.svg"
        if "featured" not in item["sections"]:
            continue
        motion(slug, item["name"], static, url)
        lines.extend([item["summary"] + " " + " ".join(item["points"]), "",
                      " · ".join(item["stack"]) + f"　 [Source ↗]({url}) · [Details]({static})"
                      + (f" · [Install guide]({url}/blob/main/docs/GUIDE.md)" if slug == "dock" else ""), ""])

    motion("tools", "Skills and tools", "generated/tools.svg", "generated/skills.svg")
    for index, (group, tools) in enumerate(config["skills"].items()):
        icon = f'<img src="generated/icons/{index}.svg" width="22" align="absmiddle" alt="">'
        lines.extend([f'{icon} **{group}**<br>', " ".join(f"`{tool}`" for tool in tools), ""])

    lines.extend(["![GitHub activity and weekly contributions over the past year](generated/github-activity.svg)", ""])
    data = snapshots["github"]["data"]
    if data.get("activity"):
        activity = data["activity"]
        calendar = activity["contributionCalendar"]
        stats = contribution_stats(calendar)
        day, count = stats["busiest"]
        languages = language_breakdown(recent_repositories(data.get("repositories", []), profile["github"]))
        lines.extend(["<details>", "<summary>Activity breakdown</summary>", "",
                      f'{calendar["totalContributions"]:,} contributions · '
                      f'{stats["current"]} day current streak · {stats["longest"]} day longest streak', "",
                      f'{activity["totalCommitContributions"]:,} commits · '
                      f'{activity["totalPullRequestContributions"]:,} pull requests · '
                      f'{activity["totalPullRequestReviewContributions"]:,} reviews · '
                      f'{activity["totalIssueContributions"]:,} issues', ""])
        if day and count:
            lines.extend([f"Busiest day · {day.isoformat()} · {count} contributions", ""])
        if languages:
            lines.extend(["Top languages · " + ", ".join(name for name, _ in languages.most_common(3)), ""])
        lines.extend(["</details>", ""])
    lines.extend([f"[All repositories]({github}?tab=repositories) · [Static hero](generated/hero.svg)", "",
                  "## Current focus", "", " · ".join(profile["focus"]), "",
                  "## Contact", "", "Build it, measure it, and make it easier to understand.", "", contacts, ""])
    (root / "README.md").write_text("\n".join(lines))
