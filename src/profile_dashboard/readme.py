from html import escape

from .activity import contribution_stats, recent_repositories


def link(label, url):
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'


def tile(title, path, alt, body="", width=390, motion=None):
    href = escape(path, quote=True)
    image = f'<img src="{href}" width="{width}" alt="{escape(alt, quote=True)}">'
    if motion:
        gif = escape(motion, quote=True)
        image = f'<picture><source media="(min-width: 950px)" srcset="{gif}">{image}</picture>'
    return f'<h3>{escape(title)}</h3><a href="{href}">{image}</a>{body}'


def pair(left, right):
    return (
        '<table width="100%">\n'
        '  <tr>\n'
        f'    <td width="50%" valign="top">{left}</td>\n'
        f'    <td width="50%" valign="top">{right}</td>\n'
        '  </tr>\n'
        '</table>'
    )


def write(root, config, snapshots, has_animation):
    profile = config["profile"]
    github = "https://github.com/" + profile["github"]
    portfolio = f'[Portfolio website]({profile["portfolio"]})'
    linkedin = f'[LinkedIn]({profile["linkedin"]})'
    email = f'[Email](mailto:{profile["email"]})'

    def visual(name, static):
        animation = f"generated/{name}-motion.gif"
        return animation if (root / animation).is_file() else static

    def section(title, name, alt):
        lines.extend([f"## {title}", "", f"![{alt}](generated/{name}.svg)", ""])

    def centered(title, name, alt, width):
        path = f"generated/{name}.svg"
        lines.extend([
            f"## {title}", "",
            f'<p align="center"><a href="{path}"><img src="{path}" width="{width}" alt="{escape(alt)}"></a></p>',
            "",
        ])

    def project(item, featured=False, width=390):
        static = f'generated/projects/{item["id"]}.svg'
        path = visual(item["id"], static) if featured else static
        alt = f'{item["name"]} — {item["summary"]}'
        links = link("View repository", f'{github}/{item["repo"]}')
        motion = None
        if path != static:
            if width < 880:
                motion, path = path, static
                links += " · " + link("Play animation", motion)
            links += " · " + link("Static project card", static)
        return tile(item["name"], path, alt, f'<p>{escape(item["points"][0])}</p><p>{links}</p>',
                    width, motion)

    def project_rows(items, featured=False):
        for i in range(0, len(items), 2):
            left = project(items[i], featured)
            if i + 1 < len(items):
                lines.extend([pair(left, project(items[i + 1], featured)), ""])
            else:
                lines.extend([f'<table align="center"><tr><td>{left}</td></tr></table>', ""])

    def bullets(values):
        return "<ul>" + "".join(f"<li>{value}</li>" for value in values) + "</ul>"

    lines = [
        f'# {profile["name"]}', "",
        f"![Harsha Shetty, Software Engineer and builder]({visual('hero', 'generated/hero.svg')})", "",
        f"**{portfolio}** · {linkedin} · {email}", "",
        "[Featured work](#featured-projects) · [Systems](#systems-and-backend-engineering)"
        " · [GitHub activity](#github-engineering-activity) · [Static hero](generated/hero.svg)", "",
    ]
    section("Engineering snapshot", "engineering",
            "Systems, backend, web products, AI tools and delivery pipelines")
    lines.extend(["## Featured projects", ""])
    featured = [item for item in config["projects"] if "featured" in item["sections"]]
    dock = next((item for item in featured if item["id"] == "dock"), None)
    if dock:
        lines.extend([project(dock, featured=True, width=880), ""])
    featured = [item for item in featured if item is not dock]
    open_source = tile(
        "Open-source engineering", "generated/open-source.svg",
        "COSMIC Glass Dock includes per-user installation and stock dock recovery",
        "<p>" + link("Source, installer and documentation", f"{github}/mac-dock") + " · "
        + link("User guide", f"{github}/mac-dock/blob/main/docs/GUIDE.md") + "</p>",
    )
    if len(featured) % 2:
        project_rows(featured[:-1], featured=True)
        lines.extend([pair(project(featured[-1], featured=True), open_source), ""])
    else:
        project_rows(featured, featured=True)
        lines.extend([open_source, ""])

    lines.extend(["## Systems and backend engineering", ""])
    project_rows([item for item in config["projects"] if "systems" in item["sections"]])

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

    codeforces = tile(
        "Codeforces", "generated/codeforces.svg", "Codeforces rating and contest history",
        '<p>' + link("Codeforces profile", f'https://codeforces.com/profile/{profile["codeforces"]}') + "</p>",
    )
    leetcode = tile(
        "LeetCode", "generated/leetcode.svg", "LeetCode solved and contest snapshot",
        '<p>' + link("LeetCode profile", f'https://leetcode.com/u/{profile["leetcode"]}/')
        + " · Best-effort public snapshot</p>",
    )
    lines.extend(["## Competitive programming", "", pair(codeforces, leetcode), ""])

    repos = recent_repositories(data.get("repositories", []), profile["github"])
    recent = [
        link(repo["name"], f'https://github.com/{repo["nameWithOwner"]}')
        + f' · {escape(repo["pushedAt"][:10])}'
        for repo in repos[:4]
    ]
    contributions = [
        link(f'{c["title"]} #{c["number"]}', f'https://github.com/{c["repo"]}/pull/{c["number"]}')
        + f' · {escape(c["status"])}'
        for c in config["contributions"]
    ]
    lines.extend([
        "## Recent activity and contributions", "",
        pair(
            tile("Recent engineering activity", "generated/recent.svg",
                 "Recently pushed public repositories", bullets(recent) if recent else ""),
            tile("External contributions", "generated/contributions.svg",
                 "Verified pull requests in other repositories", bullets(contributions)),
        ), "",
    ])

    snake_link = "<p>" + link("Open the contribution snake animation", "generated/snake.gif") + "</p>"
    lines.extend([
        "## Current focus and contribution snake", "",
        pair(
            tile("Current focus", "generated/roadmap.svg",
                 "System design, distributed systems, programming, open source and AI-assisted tooling"),
            tile("Contribution snake", "generated/snake.svg", "Static contribution trail",
                 snake_link if has_animation else ""),
        ), "",
    ])
    centered("Contact", "closing", "Harsha Shetty, software engineer", 520)
    lines.extend([f"{portfolio} · {linkedin} · {email}", ""])
    (root / "README.md").write_text("\n".join(lines))
