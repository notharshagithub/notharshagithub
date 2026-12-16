"""Build optional profile GIFs from the same artwork as the static cards."""

import argparse
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from profile_dashboard.config import load
from profile_dashboard.art import CONTACTS, banner, contact, showcase, section_art


def build(destination, draw, positions):
    with TemporaryDirectory() as scratch:
        folder = Path(scratch)
        frames = []
        for index, position in enumerate(positions):
            source = folder / f"{index:02}.svg"
            raster = source.with_suffix(".png")
            draw(position).write(source)
            subprocess.run(["gdk-pixbuf-thumbnailer", "-s", "880", source, raster], check=True)
            frames.append(raster)
        palette = folder / "palette.png"
        samples = (frames[0], frames[len(frames) // 2], frames[-1])
        subprocess.run(["convert", *samples, "+append", "+dither", "-colors", "255", palette], check=True)
        timeline = [
            arg for i, frame in enumerate(frames)
            for arg in ("-delay", "8", frame)
        ]
        subprocess.run([
            "convert", *timeline, "+dither", "-remap", palette, "-layers", "Optimize",
            "-loop", "0", destination,
        ], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cards", nargs="*", metavar="CARD",
                        help="Build only these cards. Defaults to all motion assets.")
    requested = parser.parse_args().cards
    settings = load()
    design, profile = settings["design"], settings["profile"]
    projects = {item["id"]: item for item in settings["projects"]}
    generated = ROOT / "generated"
    phases = [i / 48 for i in range(48)]
    animations = {"git-workflow": (lambda phase: banner(design, profile, phase), phases)}
    for key in CONTACTS:
        animations[key] = (lambda phase, key=key: contact(design, key, phase), phases)
    for section in ("systems", "tools"):
        animations[section] = (lambda phase, section=section: section_art(design, section, phase), phases)
    for name, item in projects.items():
        if "featured" in item["sections"]:
            animations[name] = (lambda phase, item=item: showcase(design, item, phase), phases)

    for card in requested or animations:
        name = "git-workflow" if card == "hero" else card
        if name not in animations:
            parser.error(f"Unknown motion card: {name}")
        draw, positions = animations[name]
        build(generated / f"{name}-motion.gif", draw, positions)


if __name__ == "__main__":
    main()
