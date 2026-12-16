from .activity import contribution_stats, recent_repositories


def write(root, config, snapshots, has_animation):
    profile = config["profile"]
    github = "https://github.com/" + profile["github"]
    portfolio = f'[Portfolio website]({profile["portfolio"]})'
    linkedin = f'[LinkedIn]({profile["linkedin"]})'
    email = f'[Email](mailto:{profile["email"]})'

    def visual(name, static):
        animation = f"generated/{name}-motion.gif"
        return animation if (root / animation).is_file() else static

    lines = [
        f'# {profile["name"]}', "",
        f"![Harsha Shetty, Software Engineer and builder]({visual('hero', 'generated/hero.svg')})", "",
        f"**{portfolio}** · {linkedin} · {email}", "",
        "[Featured work](#featured-projects) · [Systems](#systems-and-backend-engineering)"
        " · [GitHub activity](#github-engineering-activity) · [Static hero](generated/hero.svg)", "",
    ]

    def section(title, name, alt):
        lines.extend([f"## {title}", "", f"![{alt}](generated/{name}.svg)", ""])

    def projects(group):
        for item in config["projects"]:
            if group not in item["sections"]:
                continue
            path = f'generated/projects/{item["id"]}.svg'
            if item["id"] == "dock":
                path = visual("dock", path)
            lines.extend([
                f'### {item["name"]}', "",
                f'![{item["name"]} — {item["summary"]}]({path})', "",
                item["points"][0],
                f' [View repository]({github}/{item["repo"]})'
                + (" · [Static project card](generated/projects/dock.svg)" if item["id"] == "dock" else ""), "",
            ])

    section("Engineering snapshot", "engineering",
            "Systems, backend, web products, AI tools and delivery pipelines")
    lines.extend(["## Featured projects", ""])
    projects("featured")

    section("Open-source engineering", "open-source",
            "COSMIC Glass Dock includes per-user installation and stock dock recovery")
    lines.extend([f"[Source, installer and documentation]({github}/mac-dock) · "
                  f"[User guide]({github}/mac-dock/blob/main/docs/GUIDE.md)", ""])

    lines.extend(["## Systems and backend engineering", ""])
    projects("systems")

    section("Technical capabilities", "skills", "Tools and technologies by engineering discipline")
    lines.extend(["<details>", "<summary>Read technologies as text</summary>", ""])
    lines.extend(f"- **{group}** — " + ", ".join(items) for group, items in config["skills"].items())
    lines.extend(["", "</details>", ""])

    section("GitHub engineering activity", "github-activity",
            "Public repository metrics and the past-year contribution calendar")
    data = snapshots["github"]["data"]
    if data.get("activity"):
        activity = data["activity"]
        calendar = activity["contributionCalendar"]
        stats = contribution_stats(calendar)
        lines.extend([
            f'{calendar["totalContributions"]:,} contributions in the displayed year · '
            f'{stats["current"]} day current streak · {stats["longest"]} day longest streak',
            f'GitHub reported {activity["totalCommitContributions"]:,} commits, '
            f'{activity["totalPullRequestContributions"]:,} pull requests, '
            f'{activity["totalPullRequestReviewContributions"]:,} reviews and '
            f'{activity["totalIssueContributions"]:,} issues in the window.', "",
        ])
    lines.extend([f"[Explore GitHub repositories]({github}?tab=repositories)", ""])

    lines.extend(["## Competitive programming", "",
                  "![Codeforces rating and contest history](generated/codeforces.svg)", "",
                  f'[Codeforces profile](https://codeforces.com/profile/{profile["codeforces"]})', "",
                  "![LeetCode solved and contest snapshot](generated/leetcode.svg)", "",
                  f'[LeetCode profile](https://leetcode.com/u/{profile["leetcode"]}/) · Best-effort public snapshot', ""])

    section("Recent engineering activity", "recent", "Recently pushed public repositories")
    repos = recent_repositories(data.get("repositories", []), profile["github"])
    for repo in repos[:4]:
        slug = repo["nameWithOwner"]
        # Names come from GitHub GraphQL. Construct destination with a fixed host.
        lines.append(f'- [{slug}](https://github.com/{slug}) · {repo["pushedAt"][:10]}')
    if repos:
        lines.append("")

    section("External contributions", "contributions", "Verified pull requests in other repositories")
    for contribution in config["contributions"]:
        repo, number = contribution["repo"], contribution["number"]
        status = contribution["status"]
        lines.append(f"- [{repo} #{number}](https://github.com/{repo}/pull/{number}) · {status}")
    lines.append("")

    section("Current focus", "roadmap",
            "System design, distributed systems, programming, open source and AI-assisted tooling")
    section("Contribution snake", "snake", "Static contribution trail")
    if has_animation:
        lines.extend(["[Open the contribution snake animation](generated/snake.gif)", ""])

    section("Contact", "closing", "Harsha Shetty, software engineer")
    lines.extend([f"{portfolio} · {linkedin} · {email}", ""])
    (root / "README.md").write_text("\n".join(lines))
