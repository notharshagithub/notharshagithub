"""Build optional profile GIFs from the same artwork as the static cards."""

import argparse
import math
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from profile_dashboard.config import load
from profile_dashboard.render import ANIMATED_PROJECTS, project
from profile_dashboard.visuals import dock, hero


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
            for arg in ("-delay", "150" if i + 1 == len(frames) else "10", frame)
        ]
        subprocess.run([
            "convert", *timeline, "+dither", "-remap", palette, "-layers", "Optimize",
            "-loop", "1", destination,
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
    animations = {
        "hero": (lambda phase: hero(design, profile, phase), [math.tau * i / 41 for i in range(42)]),
        "dock": (lambda phase: dock(design, projects["dock"], phase),
                 [3 * (1 - math.cos(math.tau * i / 36)) for i in range(37)]),
    }
    for name in ANIMATED_PROJECTS:
        positions = [i / 32 for i in range(33)]
        animations[name] = (lambda phase, name=name: project(design, projects[name], phase), positions)

    for name in requested or animations:
        if name not in animations:
            parser.error(f"Unknown motion card: {name}")
        draw, positions = animations[name]
        build(generated / f"{name}-motion.gif", draw, positions)


if __name__ == "__main__":
    main()
