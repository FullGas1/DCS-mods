"""Every mod's page starts with a link back to the catalogue's web page, added by the script and never twice."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from generate_catalog import main

DOWNLOAD = "https://github.com/FullGas1/DCS-mods/releases/download/Walker-v1.2.0/Walker-1.2.0.zip"
LINK = "[← All mods](https://fullgas1.github.io/DCS-mods/) <!-- catalogue-link -->"


def add_mod(root, name, page=b"# Walker\n\nWalks \xe2\x80\x94 with accents: \xc3\xa9.\n", category="Infantry"):
    (root / name).mkdir()
    (root / name / "release.json").write_text(json.dumps(
        {"name": name, "description": "Walks.", "category": category, "version": "1.2.0", "download": DOWNLOAD}),
        encoding="utf-8")
    if page is not None:
        (root / name / "README.md").write_bytes(page)


def page(root, name):
    return (root / name / "README.md").read_bytes()


def test_every_page_starts_with_the_same_link_and_is_otherwise_unchanged(tmp_path):
    original = b"# Walker\n\nWalks \xe2\x80\x94 with accents: \xc3\xa9.\n"
    add_mod(tmp_path, "Walker", original)
    add_mod(tmp_path, "Lifter", b"# Lifter\n\nLifts.\n", category="Cargo")
    assert main(tmp_path) == 0
    for name, rest in (("Walker", original), ("Lifter", b"# Lifter\n\nLifts.\n")):
        assert page(tmp_path, name) == LINK.encode("utf-8") + b"\n\n" + rest


def test_a_page_with_windows_line_endings_keeps_them(tmp_path):
    original = b"# Walker\r\n\r\nWalks.\r\n"
    add_mod(tmp_path, "Walker", original)
    assert main(tmp_path) == 0
    assert page(tmp_path, "Walker") == LINK.encode("utf-8") + b"\r\n\r\n" + original


def test_a_page_that_has_the_link_is_left_alone_and_the_run_says_unchanged(tmp_path):
    add_mod(tmp_path, "Walker")
    assert main(tmp_path) == 0
    once = page(tmp_path, "Walker")
    assert main(tmp_path) == 1
    assert page(tmp_path, "Walker") == once
    assert once.count(b"catalogue-link") == 1


def test_a_link_with_another_address_is_replaced_not_doubled(tmp_path):
    original = b"# Walker\n\nWalks.\n"
    add_mod(tmp_path, "Walker", b"[old](https://example.invalid/) <!-- catalogue-link -->\n\n" + original)
    assert main(tmp_path) == 0
    assert page(tmp_path, "Walker") == LINK.encode("utf-8") + b"\n\n" + original


def test_a_run_that_only_adds_a_link_to_a_page_is_a_change(tmp_path):
    add_mod(tmp_path, "Walker")
    assert main(tmp_path) == 0
    (tmp_path / "Walker" / "README.md").write_bytes(b"# Walker\n")
    assert main(tmp_path) == 0
    assert page(tmp_path, "Walker").startswith(LINK.encode("utf-8"))


def test_a_mod_without_a_page_is_skipped_and_gets_none(tmp_path):
    add_mod(tmp_path, "Walker")
    add_mod(tmp_path, "Bare", page=None)
    assert main(tmp_path) == 0
    assert not (tmp_path / "Bare" / "README.md").exists()
    assert page(tmp_path, "Walker").startswith(LINK.encode("utf-8"))


def test_the_link_leaves_the_front_readme_without_it(tmp_path):
    add_mod(tmp_path, "Walker")
    main(tmp_path)
    assert "catalogue-link" not in (tmp_path / "README.md").read_text(encoding="utf-8")
