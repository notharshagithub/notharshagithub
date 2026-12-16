import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
REPO = re.compile(r"[\w.-]+(?:/[\w.-]+)?", re.ASCII)


def load(root=ROOT):
    config = {
        name: json.loads((root / "config" / f"{name}.json").read_text())
        for name in ("profile", "design", "projects", "skills", "contributions")
    }
    profile = config["profile"]
    for field in ("name", "role", "github", "email", "codeforces", "leetcode"):
        if not isinstance(profile[field], str) or not profile[field].strip():
            raise ValueError(f"Invalid profile field {field}")
    for field in ("portfolio", "linkedin"):
        url = urlsplit(profile[field])
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError(f"Invalid profile URL {field}")

    design = config["design"]
    if design["width"] != 880:
        raise ValueError("Cards require an 880-unit canvas")
    for key in ("background", "surface", "raised", "border", "ink", "secondary", "muted",
                "violet", "mint", "rose", "gold", "blue"):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", design[key]):
            raise ValueError(f"Invalid color {key}")

    projects = config["projects"]
    identifiers = [project["id"] for project in projects]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("Duplicate project ID")
    for project in projects:
        if not re.fullmatch(r"[a-z][a-z0-9-]*", project["id"]):
            raise ValueError("Invalid project ID")
        if "/" in project["repo"] or not REPO.fullmatch(project["repo"]):
            raise ValueError("Invalid repository")
        for field in ("name", "category", "summary"):
            if not isinstance(project[field], str) or not project[field].strip():
                raise ValueError(f"Invalid project {field}")
        if not set(project["sections"]) <= {"featured", "open-source", "systems"}:
            raise ValueError("Invalid project section")
        if not project["stack"] or not project["points"]:
            raise ValueError("Project requires a stack and evidence")

    skills = [skill.casefold() for group in config["skills"].values() for skill in group]
    if len(set(skills)) != len(skills) or any(re.search(r"\baws\b", skill) for skill in skills):
        raise ValueError("Duplicate or excluded skill")
    for contribution in config["contributions"]:
        if (not REPO.fullmatch(contribution["repo"]) or "/" not in contribution["repo"]
                or not isinstance(contribution["number"], int) or contribution["number"] < 1
                or contribution["status"] not in {"Merged", "Open", "Closed without merge"}):
            raise ValueError("Invalid external contribution")
    return config
