import re
from pathlib import Path
from xml.etree import ElementTree

NS = "{http://www.w3.org/2000/svg}"
MAX_SVG_BYTES = 200_000
SECRET = re.compile(r"(?:gh[pousr]_[0-9a-zA-Z]{20,}|github_pat_[\w]{20,}|AKIA[A-Z0-9]{16})")
ALLOWED_ELEMENTS = {"svg", "title", "rect", "line", "text", "circle", "polyline"}


def check(root: Path, portfolio: str):
    readme_path = root / "README.md"
    document = readme_path.read_text()
    if readme_path.stat().st_size >= 500 * 1024 or portfolio not in document:
        raise ValueError("README size or portfolio check failed")
    for path in re.findall(r"\]\((generated/[^)]+)\)", document):
        asset = root / path
        if not asset.is_file() or not asset.resolve().is_relative_to(root.resolve() / "generated"):
            raise ValueError(f"Missing or invalid asset {path}")
    output = list((root / "generated").rglob("*.svg"))
    if not output:
        raise ValueError("No SVG output")
    for path in output:
        raw = path.read_text()
        if path.stat().st_size > MAX_SVG_BYTES or SECRET.search(raw):
            raise ValueError(f"Size or credential check failed in {path.name}")
        svg = ElementTree.fromstring(raw)
        dimensions = f'0 0 {svg.get("width")} {svg.get("height")}'
        if (svg.tag != NS + "svg" or svg.get("viewBox") != dimensions or svg.get("role") != "img"
                or not svg.get("aria-label") or not svg.findtext(NS + "title")
                or svg.get("width") != "880" or not svg.get("height", "").isdigit()):
            raise ValueError(f"Invalid SVG root in {path.name}")
        for node in svg.iter():
            if not node.tag.startswith(NS) or node.tag.removeprefix(NS) not in ALLOWED_ELEMENTS:
                raise ValueError(f"Disallowed element in {path.name}")
            for name, val in node.attrib.items():
                if (name.lower().startswith("on") or "href" in name.lower() or name == "style"
                        or re.search(r"https?://|javascript:|url\s*\(", val, re.I)):
                    raise ValueError(f"Disallowed attribute in {path.name}")
    if re.search(r"\bAWS\b", (root / "generated/skills.svg").read_text(), re.I):
        raise ValueError("Excluded skill in SVG")
    for path in [readme_path, *root.glob("data/live/*.json")]:
        if SECRET.search(path.read_text()):
            raise ValueError(f"Credential check failed in {path.name}")
