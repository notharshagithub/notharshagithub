# Profile dashboard maintenance

The GitHub profile uses the README on the repository’s default branch. Review the new design on `feature/profile-dashboard-v2`. The original files are preserved on `backup/pre-dashboard-20261216`. The feature branch also includes an exact copy of the original README source in `legacy/README.md`.

Run from the repository root with Python 3.11 or newer.

```bash
PYTHONPATH=src python3 -m profile_dashboard
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The hero, dock, AETHER and TaskBoard use pre-rendered, single-play GIFs with static SVG links underneath. To rebuild motion artwork, install ImageMagick and the GDK Pixbuf SVG thumbnailer and run `python3 scripts/build_motion.py` before rebuilding the README. Pass card names to rebuild only those GIFs, for example `python3 scripts/build_motion.py aether taskboard`. The daily refresh reuses these committed GIFs.

Edit the JSON files under `config/` to change profile copy, projects, capabilities, contribution links and design tokens. The generator writes the README and assets. It uses the standard library and has no third-party Python dependencies.

The refresh workflow uses GitHub’s GraphQL API, the Codeforces public API and a best-effort LeetCode public GraphQL endpoint. Each snapshot records source, timestamp, stale status and a safe error category. Provider failures preserve the last verified values. Missing fields render as unavailable. The contribution animation is opt-in through a text link, with a static contribution trail shown by default.

Validation runs on the feature branch and pull requests. A feature-branch push that changes the generator, its configuration or refresh workflow can refresh the feature preview. The daily schedule uses the default branch after authorized rollout. A profile repository’s own Actions token is sufficient for the intended public data collection. Use the same restricted scope for any manual `--refresh` whose results may be committed. Keep token values out of the repository and terminal output.

The existing legacy updater only changes Markdown between its activity markers. The new README omits those markers. Both legacy workflows remain tracked. After an authorized merge, a revert of the merge or squash commit restores the prior default-branch tree while preserving subsequent history. The backup branch also retains the pre-dashboard tree and all legacy files.
