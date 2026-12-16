from .art import CONTACTS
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

    motion("git-workflow", profile["name"] + " · Software Engineer — Git workflow from feature branch to merge", "generated/git-workflow.svg", profile["portfolio"])
    lines.extend([contacts, "", "> *“Good software makes the next step obvious.”*", "", "I build software for Linux desktops, local networks and the web. "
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

    lines.extend(["## Year in code", "", "![GitHub contributions by type](generated/activity-mix.svg)", ""])
    data = snapshots["github"]["data"]
    if data.get("activity"):
        activity = data["activity"]
        calendar = activity["contributionCalendar"]
        stats = contribution_stats(calendar)
        day, count = stats["busiest"]
        languages = language_breakdown(recent_repositories(data.get("repositories", []), profile["github"]))
        stamp = snapshots["github"]
        date = (stamp["fetched_at"] or "unknown")[:10]
        source = "Cached" if stamp["stale"] else "Updated"
        lines.extend([f'**{data["public_repositories"]} public repositories** · '
                      f'{stats["current"]} day current streak · {stats["longest"]} day longest streak', ""])
        if day and count:
            lines.extend([f'Peak day · **{count} contributions** on {day:%d %b %Y}', ""])
        if languages:
            lines.extend(["Top languages · " + " ".join(f"`{name}`" for name, _ in languages.most_common(3)), ""])
        lines.extend([f"{source} {date} UTC", ""])
    lines.extend([f"[All repositories]({github}?tab=repositories) · [Static hero](generated/git-workflow.svg)", "",
                  "## Contact", "", "Build it, measure it, and make it easier to understand.", ""])
    buttons = []
    for key, (label, _) in CONTACTS.items():
        target = ("mailto:" if key == "email" else "") + profile[key]
        static = f"generated/{key}.svg"
        gif = f"generated/{key}-motion.gif"
        if (root / gif).is_file():
            buttons.append(
                f'<a href="{target}"><picture>'
                f'<source media="(prefers-reduced-motion: reduce)" srcset="{static}">'
                f'<img width="32%" src="{gif}" alt="{label}"></picture></a>'
            )
        else:
            buttons.append(f"[{label}]({target})")
    lines.extend(['<p align="center">' + " ".join(buttons) + "</p>", ""])
    (root / "README.md").write_text("\n".join(lines))
