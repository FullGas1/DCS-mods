"""The catalogue as a web page: the same table as the README, nothing external, written to a folder given to the script."""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from generate_catalog import main

DOWNLOAD = "https://github.com/FullGas1/DCS-mods/releases/download/Walker-v1.2.0/Walker-1.2.0.zip"


def add_mod(root, name, category="Infantry", description="Walks."):
    (root / name).mkdir()
    (root / name / "release.json").write_text(json.dumps(
        {"name": name, "description": description, "category": category, "version": "1.2.0", "download": DOWNLOAD}),
        encoding="utf-8")


class Page(HTMLParser):
    """What a browser would find in the page: its table rows, the tags it uses and the attributes that load things."""

    def __init__(self):
        super().__init__()
        self.rows, self.tags, self.attributes, self.text = [], [], [], ""
        self._row, self._cell = None, None

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        self.attributes += [(tag, name) for name, _ in attrs]
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = {"text": "", "href": None}
        elif tag == "a" and self._cell is not None:
            self._cell["href"] = dict(attrs).get("href")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None:
            self._row.append(self._cell)
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        self.text += data
        if self._cell is not None:
            self._cell["text"] += data


def build(root, tmp_path):
    site = tmp_path / "site"
    assert main(root, site=site) == 0
    page = Page()
    page.feed((site / "index.html").read_text(encoding="utf-8"))
    return page


def readme_rows(root):
    rows = []
    for line in (root / "README.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and "](" in line.split("|")[2]:
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def test_the_page_holds_the_same_rows_in_the_same_order_as_the_readme(tmp_path):
    root = tmp_path / "showcase"
    root.mkdir()
    add_mod(root, "Zulu")
    add_mod(root, "Alpha")
    add_mod(root, "Truck", category="Cargo")
    page = build(root, tmp_path)
    body = [[cell["text"] for cell in row] for row in page.rows[1:]]  # the first row is the header
    assert [row[:2] for row in body] == [["Cargo", "Truck"], ["Infantry", "Alpha"], ["Infantry", "Zulu"]]
    assert [[cell["text"] for cell in row] for row in page.rows[:1]] == [
        ["Category", "Mod", "Description", "Version", "Download"]]
    readme = readme_rows(root)
    assert [row[0] for row in readme] == [row[0] for row in body]
    assert [row[1].split("]")[0].lstrip("[") for row in readme] == [row[1] for row in body]  # the cell is "[name](./name)"
    assert [row[2:4] for row in readme] == [row[2:4] for row in body]


def test_the_names_lead_to_the_mod_pages_and_the_zip_to_the_release(tmp_path):
    root = tmp_path / "showcase"
    root.mkdir()
    add_mod(root, "Walker")
    row = build(root, tmp_path).rows[1]
    assert row[1]["href"] == "https://github.com/FullGas1/DCS-mods/tree/main/Walker"
    assert row[4]["href"] == DOWNLOAD
    assert row[3]["text"] == "1.2.0"


def test_the_page_loads_nothing_and_runs_nothing(tmp_path):
    root = tmp_path / "showcase"
    root.mkdir()
    add_mod(root, "Walker")
    page = build(root, tmp_path)
    html = (tmp_path / "site" / "index.html").read_text(encoding="utf-8").lower()
    assert not {"script", "link", "img", "iframe", "object", "embed", "source", "video", "audio"} & set(page.tags)
    assert not [pair for pair in page.attributes if pair[1] in ("src", "srcset", "onload", "onclick", "onerror")]
    assert "@import" not in html and "url(" not in html


def test_the_page_follows_the_browsers_theme_and_fits_a_phone(tmp_path):
    root = tmp_path / "showcase"
    root.mkdir()
    add_mod(root, "Walker")
    build(root, tmp_path)
    html = (tmp_path / "site" / "index.html").read_text(encoding="utf-8")
    assert 'name="viewport"' in html
    assert "prefers-color-scheme: dark" in html
    assert 'name="color-scheme"' in html


def test_text_from_a_mod_card_is_shown_as_text(tmp_path):
    root = tmp_path / "showcase"
    root.mkdir()
    add_mod(root, "Walker", description="Walks <b>fast</b> & far | runs.")
    page = build(root, tmp_path)
    assert "b" not in set(page.tags)
    assert page.rows[1][2]["text"] == "Walks <b>fast</b> & far | runs."


def test_the_page_has_the_title_and_the_install_sentence(tmp_path):
    root = tmp_path / "showcase"
    root.mkdir()
    add_mod(root, "Walker")
    page = build(root, tmp_path)
    html = (tmp_path / "site" / "index.html").read_text(encoding="utf-8")
    assert "<title>DCS Mods" in html and "<h1>DCS Mods" in html
    assert "Saved Games" in page.text


def test_nothing_is_written_without_an_output_folder_and_nothing_outside_it_with_one(tmp_path):
    root = tmp_path / "showcase"
    root.mkdir()
    add_mod(root, "Walker")
    assert main(root) == 0
    assert {path.name for path in root.iterdir()} == {"Walker", "README.md"}
    (root / "README.md").unlink()
    main(root, site=tmp_path / "site")
    assert {path.name for path in root.iterdir()} == {"Walker", "README.md"}
    assert [path.name for path in (tmp_path / "site").iterdir()] == ["index.html"]


def test_the_page_is_written_even_when_the_catalogue_is_unchanged(tmp_path):
    root = tmp_path / "showcase"
    root.mkdir()
    add_mod(root, "Walker")
    assert main(root) == 0
    assert main(root, site=tmp_path / "site") == 1  # nothing changed in the repository
    assert (tmp_path / "site" / "index.html").is_file()
