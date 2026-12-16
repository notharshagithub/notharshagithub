# Profile maintenance

GitHub displays the README from the default branch. Build the README and its static artwork, then run the tests from the repository root.

```sh
PYTHONPATH=src python3 -m profile_dashboard
PYTHONPATH=src python3 -m unittest discover -s tests
```

The JSON files in `config/` control the profile links, featured projects, skills and colors. GitHub Actions refreshes the activity snapshot daily using the repository's Actions token. The local build reads the stored snapshot.

To rebuild animated artwork, install ImageMagick and the GDK Pixbuf SVG thumbnailer and run `python3 scripts/build_motion.py`. List card names to rebuild specific animations, for example `python3 scripts/build_motion.py git-workflow dock`.

The original profile is available on the `backup/pre-dashboard-20261216` branch.
