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


BANNER_BYTES = b"not a real picture: the script copies it as it is"


def with_banner(tmp_path):
    root = tmp_path / "showcase"
    root.mkdir()
    add_mod(root, "Walker")
    (root / "assets").mkdir()
    (root / "assets" / "banner.jpg").write_bytes(BANNER_BYTES)
    return root


class Images(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.found = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            self.found.append(dict(attrs))


def page_text(tmp_path):
    return (tmp_path / "site" / "index.html").read_text(encoding="utf-8")


def test_the_banner_takes_the_place_of_the_title(tmp_path):
    page = build(with_banner(tmp_path), tmp_path)
    html = page_text(tmp_path)
    assert Images(html).found == [{"src": "banner.jpg", "alt": "DCS Mods — FullGas"}]  # the title, for who sees no picture
    assert "<h1><img" in html
    assert page.text.count("DCS Mods — FullGas") == 1  # the browser's tab only
    assert "<title>DCS Mods — FullGas</title>" in html


def test_the_banner_lies_beside_the_page_as_it_is(tmp_path):
    build(with_banner(tmp_path), tmp_path)
    assert (tmp_path / "site" / "banner.jpg").read_bytes() == BANNER_BYTES
    assert sorted(path.name for path in (tmp_path / "site").iterdir()) == ["banner.jpg", "index.html"]


def test_the_banner_is_cropped_to_its_middle_on_a_narrow_screen(tmp_path):
    build(with_banner(tmp_path), tmp_path)
    narrow = page_text(tmp_path).split("@media (max-width: 40rem)", 1)[1]
    assert "object-fit: cover" in narrow and "object-position: center" in narrow


def test_with_the_banner_the_page_still_loads_nothing_from_elsewhere(tmp_path):
    build(with_banner(tmp_path), tmp_path)
    html = page_text(tmp_path)
    assert [image["src"] for image in Images(html).found] == ["banner.jpg"]  # a file beside the page, no address
    assert "<script" not in html and "<link" not in html and "url(" not in html


def test_without_the_banner_the_title_is_written_as_text(tmp_path):
    root = tmp_path / "showcase"
    root.mkdir()
    add_mod(root, "Walker")
    page = build(root, tmp_path)
    assert "<h1>DCS Mods — FullGas</h1>" in page_text(tmp_path)
    assert "img" not in page.tags
    assert [path.name for path in (tmp_path / "site").iterdir()] == ["index.html"]


def test_the_banner_changes_nothing_in_the_repository(tmp_path):
    root = with_banner(tmp_path)
    assert main(root) == 0
    readme = (root / "README.md").read_bytes()
    assert b"banner" not in readme and readme.startswith("# DCS Mods — FullGas".encode("utf-8"))
    assert main(root, site=tmp_path / "site") == 1  # nothing changed in the repository
    assert (root / "README.md").read_bytes() == readme
