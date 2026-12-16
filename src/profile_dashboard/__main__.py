import argparse

from . import collect, config, readme, render, validate


def main():
    parser = argparse.ArgumentParser(description="Build or verify the GitHub profile dashboard")
    parser.add_argument("--refresh", action="store_true", help="Fetch public data before generating")
    parser.add_argument("--validate-only", action="store_true", help="Verify committed assets")
    parser.add_argument("--root", type=config.Path, default=config.ROOT)
    args = parser.parse_args()
    settings = config.load(args.root)
    profile = settings["profile"]
    if not args.validate_only:
        sources = (
            ("github", collect.github, profile["github"]),
            ("codeforces", collect.codeforces, profile["codeforces"]),
            ("leetcode", collect.leetcode, profile["leetcode"]),
        )
        snapshots = {
            name: collect.snapshot(args.root / "data", name, lambda: collector(handle), args.refresh and name == "github")
            for name, collector, handle in sources
        }
        weeks = render.render(args.root, settings, snapshots)
        readme.write(args.root, settings, snapshots, bool(weeks))
    validate.check(args.root, profile["portfolio"])


if __name__ == "__main__":
    main()
