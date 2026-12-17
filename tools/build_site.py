"""Stage only public-facing Explorer files for static hosting."""
import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ("index.html", "directory.html", "style.css", "app.js", "catalog.json", "indexes.json", ".nojekyll")
ASSETS = ("mark.svg", "discovery.svg", "banner.svg", "social-preview.png",
          *(f"category-{i}.svg" for i in range(13)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output.resolve()
    if output.exists():
        parser.error("choose a fresh output directory")
    (output / "assets").mkdir(parents=True)
    for path in [*map(Path, FILES), *(Path("assets") / name for name in ASSETS)]:
        source = ROOT / "site" / path
        if not source.is_file() or source.is_symlink():
            parser.error(f"missing or invalid site input: {path}")
        shutil.copyfile(source, output / path)
    print(f"Built {output}")


if __name__ == "__main__":
    main()
