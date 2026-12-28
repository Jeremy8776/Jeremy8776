"""Makes every picture on the profile again, or only the ones you name: `python tools/make_all.py veil craft`."""
import importlib
import sys

SCENES = ("opening", "craft", "veil", "aimodeldb", "groundjump", "reshell", "armoze", "tiles", "ending", "banners")


def main() -> None:
    wanted = sys.argv[1:] or SCENES
    unknown = set(wanted) - set(SCENES)
    if unknown:
        sys.exit(f"No such scene: {', '.join(sorted(unknown))}. Choose from {', '.join(SCENES)}.")
    for name in wanted:
        importlib.import_module(f"scene_{name}").main()


if __name__ == "__main__":
    main()
