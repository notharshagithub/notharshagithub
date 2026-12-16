"""Build the optional hero and project GIFs from the same artwork as the SVGs."""

import math
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from profile_dashboard.config import load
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
        subprocess.run(["convert", frames[0], "+dither", "-colors", "255", palette], check=True)
        timeline = [
            arg for i, frame in enumerate(frames)
            for arg in ("-delay", "150" if i + 1 == len(frames) else "10", frame)
        ]
        subprocess.run([
            "convert", *timeline, "+dither", "-remap", palette, "-layers", "Optimize",
            "-loop", "1", destination,
        ], check=True)


def main():
    settings = load()
    design, profile = settings["design"], settings["profile"]
    project = next(item for item in settings["projects"] if item["id"] == "dock")
    generated = ROOT / "generated"
    build(generated / "hero-motion.gif", lambda phase: hero(design, profile, phase),
          [math.tau * i / 41 for i in range(42)])
    build(generated / "dock-motion.gif", lambda phase: dock(design, project, phase),
          [3 * (1 - math.cos(math.tau * i / 36)) for i in range(37)])


if __name__ == "__main__":
    main()
