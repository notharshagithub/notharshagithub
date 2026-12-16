from .activity import contribution_stats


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
    systems = []
    for item in config["projects"]:
        slug = item["id"]
        url = github + "/" + item["repo"]
        static = f"generated/projects/{slug}.svg"
        if "systems" in item["sections"]:
            systems.append(
                f'<strong><a href="{url}">{item["name"]} ↗</a></strong>'
                f'<p>{item["summary"]}</p><p>{item["points"][0]}</p>'
                f'<a href="{static}">View architecture →</a>'
            )
        if "featured" not in item["sections"]:
            continue
        motion(slug, item["name"], static, url)
        lines.extend([item["summary"] + " " + " ".join(item["points"]), "",
                      " · ".join(item["stack"]) + f"　 [Source ↗]({url}) · [Details]({static})"
                      + (f" · [Install guide]({url}/blob/main/docs/GUIDE.md)" if slug == "dock" else ""), ""])

    motion("systems", "Systems and backend", "generated/systems.svg", github + "?tab=repositories")
    lines.append('<table width="100%">')
    for start in range(0, len(systems), 2):
        cells = [f'<td width="50%" valign="top">{cell}</td>' for cell in systems[start:start+2]]
        lines.append("<tr>" + "".join(cells) + "</tr>")
    lines.extend(["</table>", ""])
    motion("tools", "Skills and tools", "generated/tools.svg", "generated/skills.svg")
    for index, (group, tools) in enumerate(config["skills"].items()):
        icon = f'<img src="generated/icons/{index}.svg" width="22" align="absmiddle" alt="">'
        lines.extend([f'{icon} **{group}**<br>', " ".join(f"`{tool}`" for tool in tools), ""])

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
    lines.extend([f"[All repositories]({github}?tab=repositories)", "",
                  "## Current focus", "", " · ".join(profile["focus"]), "", "### Contribution trail", ""])
    if has_animation:
        lines.extend(['<picture><source media="(prefers-reduced-motion: reduce)" srcset="generated/snake.svg">'
                      '<img width="100%" src="generated/snake.gif" alt="Contribution snake"></picture>', ""])
    lines.extend(["[Static calendar](generated/snake.svg) · [Static hero](generated/hero.svg)", "",
                  "## Contact", "", "Build it, measure it, and make it easier to understand.", "", contacts, ""])
    (root / "README.md").write_text("\n".join(lines))
