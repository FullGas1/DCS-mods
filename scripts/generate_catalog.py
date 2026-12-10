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

import argparse
import html
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path
from urllib.parse import quote, urljoin

sys.path.insert(0, str(Path(__file__).parent))
from parse_mod import parse_mod_zip

AUTHOR = "FullGas"
TITLE = f"DCS Mods — {AUTHOR}"
INSTALL = "To install a mod: quit DCS, extract its ZIP into your DCS folder in Saved Games (`Saved Games\\DCS...`), then start DCS."

HEADER = f"""\
# {TITLE}

{INSTALL}

"""

COLUMNS = ("Category", "Mod", "Description", "Version", "Download")
TABLE_HEADER = "| " + " | ".join(COLUMNS) + " |\n|" + "|".join("-" * (len(c) + 2) for c in COLUMNS) + "|\n"

# the page lives at another address than the README, so its links to the repository are absolute
REPOSITORY_URL = "https://github.com/FullGas1/DCS-mods/"
# the picture that heads the web page in place of its title; without it the page is headed by the title as text
BANNER = Path("assets") / "banner.jpg"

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


def category_of(mod: dict) -> str:
    return mod.get("category", "Misc")


def ordered(mods: list[dict]) -> list[dict]:
    """The mods of a category following each other, categories and names in alphabetical order: the one order
    of the README and of the web page."""
    return sorted(mods, key=lambda m: (category_of(m).casefold(), m["name"].casefold(), m["name"]))


def build_catalog(mods: list[dict]) -> str:
    """Build the full README.md content from a list of mod metadata dicts: one table, one row per mod."""
    lines = [HEADER, TABLE_HEADER]
    for mod in ordered(mods):
        description = mod.get("description", "").replace("|", "\\|")  # a pipe would end the cell
        lines.append(f"| {category_of(mod)} | [{mod['name']}](./{mod['folder']}) | {description} "
                     f"| {mod.get('version', '—')} | [ZIP]({mod['download']}) |\n")
    return "".join(lines)


PAGE_STYLE = """\
:root { color-scheme: light dark; --bg: #fff; --fg: #1f2328; --muted: #59636e; --line: #d1d9e0; --head: #f6f8fa; --link: #0969da; }
@media (prefers-color-scheme: dark) {
  :root { --bg: #0d1117; --fg: #e6edf3; --muted: #9198a1; --line: #3d444d; --head: #151b23; --link: #4493f8; }
}
body { margin: 0; background: var(--bg); color: var(--fg); font: 16px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width: 72rem; margin: 0 auto; padding: 1.5rem 1rem; }
h1 { font-size: 1.5rem; margin: 0 0 .5rem; }
h1 img { display: block; width: 100%; height: auto; }
p { margin: 0 0 1rem; color: var(--muted); }
.scroll { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; }
th, td { text-align: left; padding: .4rem .75rem; border-bottom: 1px solid var(--line); vertical-align: top; }
th { background: var(--head); white-space: nowrap; }
td:nth-child(1), td:nth-child(4), td:nth-child(5) { white-space: nowrap; }
a { color: var(--link); }
/* a narrow screen: each mod becomes a block (name, description, then category, version, download) in place of a table to scroll sideways */
@media (max-width: 40rem) {
  .scroll { overflow-x: visible; }
  thead { display: none; }
  table, tbody { display: block; }
  tr { display: flex; flex-wrap: wrap; gap: 0 .75rem; padding: .5rem 0; border-bottom: 1px solid var(--line); }
  td { padding: 0; border: 0; }
  td:nth-child(2) { order: 1; flex: 1 0 100%; font-weight: 600; }
  td:nth-child(3) { order: 2; flex: 1 0 100%; }
  td:nth-child(1) { order: 3; color: var(--muted); }
  td:nth-child(4) { order: 4; color: var(--muted); }
  td:nth-child(5) { order: 5; }
  /* the banner is very wide: cropped to its middle, where its lettering is, so that it stays readable */
  h1 img { height: 6.9rem; object-fit: cover; object-position: center; }
}
"""


def build_page(mods: list[dict], banner: str | None = None) -> str:
    """The catalogue as one self-contained web page: the README's table, in the same order, with nothing to load
    and nothing to run. Text from the mods' cards is escaped. `banner` is the name of a picture lying beside the
    page, shown in place of the title, which then is its replacement text."""
    def text(value: str) -> str:
        return html.escape(value, quote=True)

    install = re.sub(r"`([^`]+)`", r"<code>\1</code>", text(INSTALL))
    rows = []
    for mod in ordered(mods):
        page = urljoin(REPOSITORY_URL + "tree/main/", "./" + quote(mod["folder"]))
        download = urljoin(REPOSITORY_URL + "blob/main/", mod["download"])
        rows.append(
            f"<tr><td>{text(category_of(mod))}</td><td><a href=\"{text(page)}\">{text(mod['name'])}</a></td>"
            f"<td>{text(mod.get('description', ''))}</td><td>{text(str(mod.get('version', '—')))}</td>"
            f"<td><a href=\"{text(download)}\">ZIP</a></td></tr>")
    head = "".join(f"<th>{column}</th>" for column in COLUMNS)
    body = "\n".join(rows)
    heading = f"<img src=\"{text(banner)}\" alt=\"{text(TITLE)}\">" if banner else text(TITLE)
    return f"""\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{text(TITLE)}</title>
<style>
{PAGE_STYLE}</style>
</head>
<body>
<main>
<h1>{heading}</h1>
<p>{install}</p>
<div class="scroll">
<table>
<thead><tr>{head}</tr></thead>
<tbody>
{body}
</tbody>
</table>
</div>
</main>
</body>
</html>
"""


def main(repo_root: Path, site: Path | None = None) -> int:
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

    if site is not None:  # an output folder for the web page: built every time, never part of the repository
        site.mkdir(parents=True, exist_ok=True)
        banner = repo_root / BANNER
        if banner.is_file():
            shutil.copyfile(banner, site / banner.name)
        (site / "index.html").write_text(build_page(mods, banner.name if banner.is_file() else None), encoding="utf-8")
        print(f"Web page written: {site / 'index.html'}")

    new_content = build_catalog(mods)

    if readme_path.exists() and readme_path.read_text(encoding="utf-8") == new_content:
        print("Catalog unchanged.")
        return 0 if pages_changed else 1

    readme_path.write_text(new_content, encoding="utf-8")
    print(f"Catalog written: {readme_path} ({len(mods)} mod(s))")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rebuild the catalogue (README.md) and the mod pages' link back to it.")
    parser.add_argument("repo_root", nargs="?", type=Path, default=Path(__file__).parent.parent)
    parser.add_argument("--site", type=Path, help="folder where the catalogue's web page, index.html, is written")
    options = parser.parse_args()
    sys.exit(main(options.repo_root, site=options.site))
