"""
generate_catalog.py — Rebuild the root README.md catalog from all mod folders.

Scans top-level directories for the two kinds of mods and produces a README.md with one table, the mods
sorted by category then by name:
- published as a release: a release.json, written at publication by the workshop;
- with its ZIP in the repository: [folder_name].zip, whose entry.lua is parsed.
Every ZIP extracts into the DCS folder of Saved Games: one laid out otherwise is not listed.

It also puts a link back to the catalogue's web page on the first line of each mod's page (README.md of its
folder), once: the line is recognised by its marker, replaced if its address changed, and the rest of the page
is left byte for byte.

Usage:
    python scripts/generate_catalog.py [repo_root]

    repo_root defaults to the parent of the scripts/ directory.

Exit codes:
    0 — catalog or a mod page written (content changed)
    1 — nothing changed (no write needed)
    2 — error
"""

import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from parse_mod import parse_mod_zip

AUTHOR = "FullGas"

HEADER = f"""\
# DCS Mods — {AUTHOR}

To install a mod: quit DCS, extract its ZIP into your DCS folder in Saved Games (`Saved Games\\DCS...`), then start DCS.

"""

TABLE_HEADER = """\
| Category | Mod | Description | Version | Download |
|----------|-----|-------------|---------|----------|
"""

CATALOGUE_URL = "https://fullgas1.github.io/DCS-mods/"
LINK_MARKER = b"<!-- catalogue-link -->"  # invisible once rendered; it is how the line is recognised
LINK_LINE = f"[← All mods]({CATALOGUE_URL}) ".encode("utf-8") + LINK_MARKER


def put_catalogue_link(page: Path) -> bool:
    """Make the first line of a mod's page the link back to the catalogue. Returns True when the page changed.

    Works on bytes: the rest of the page, its encoding and its line endings are left as they are."""
    data = page.read_bytes()
    first, newline, rest = data.partition(b"\n")
    carriage = b"\r" if first.endswith(b"\r") else b""
    if LINK_MARKER in first:
        updated = LINK_LINE + carriage + newline + rest
    else:
        ending = carriage + b"\n"
        updated = LINK_LINE + ending + ending + data
    if updated == data:
        return False
    page.write_bytes(updated)
    return True


def collect_mods(repo_root: Path) -> list[dict]:
    """Scan repo root for mod folders and return list of metadata dicts."""
    mods = []
    for folder in sorted(repo_root.iterdir()):
        if not folder.is_dir():
            continue
        if folder.name.startswith(".") or folder.name in ("scripts", ".github"):
            continue
        release_path = folder / "release.json"
        if release_path.exists():
            metadata = json.loads(release_path.read_text(encoding="utf-8"))
            metadata["folder"] = folder.name
            mods.append(metadata)
            continue
        zip_path = folder / f"{folder.name}.zip"
        if not zip_path.exists():
            continue
        try:
            metadata = parse_mod_zip(str(zip_path))
            metadata["folder"] = folder.name
            metadata["download"] = f"./{folder.name}/{folder.name}.zip?raw=true"
            with zipfile.ZipFile(zip_path) as archive:
                if not all(n.startswith(("Mods/", "Scripts/")) for n in archive.namelist()):
                    raise ValueError("its ZIP must start at Mods/, to be extracted into Saved Games")
            mods.append(metadata)
        except (FileNotFoundError, ValueError) as e:
            print(f"Warning: skipping {folder.name}: {e}", file=sys.stderr)
    return mods


def build_catalog(mods: list[dict]) -> str:
    """Build the full README.md content from a list of mod metadata dicts: one table, one row per mod, the mods
    of a category following each other (categories and names in alphabetical order)."""
    def category_of(mod: dict) -> str:
        return mod.get("category", "Misc")

    lines = [HEADER, TABLE_HEADER]
    for mod in sorted(mods, key=lambda m: (category_of(m).casefold(), m["name"].casefold(), m["name"])):
        description = mod.get("description", "").replace("|", "\\|")  # a pipe would end the cell
        lines.append(f"| {category_of(mod)} | [{mod['name']}](./{mod['folder']}) | {description} "
                     f"| {mod.get('version', '—')} | [ZIP]({mod['download']}) |\n")
    return "".join(lines)


def main(repo_root: Path) -> int:
    readme_path = repo_root / "README.md"
    mods = collect_mods(repo_root)

    if not mods:
        print("No mods found.", file=sys.stderr)
        return 2

    pages_changed = False
    for mod in mods:
        page = repo_root / mod["folder"] / "README.md"
        if page.is_file() and put_catalogue_link(page):
            print(f"Mod page updated: {page}")
            pages_changed = True

    new_content = build_catalog(mods)

    if readme_path.exists() and readme_path.read_text(encoding="utf-8") == new_content:
        print("Catalog unchanged.")
        return 0 if pages_changed else 1

    readme_path.write_text(new_content, encoding="utf-8")
    print(f"Catalog written: {readme_path} ({len(mods)} mod(s))")
    return 0


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent
    sys.exit(main(root))
