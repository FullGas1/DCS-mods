"""The catalogue of a showcase holding both kinds of mods: published as a release, or with their ZIP here."""
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from generate_catalog import main

DOWNLOAD = "https://github.com/FullGas1/DCS-mods/releases/download/Walker-v1.2.0/Walker-1.2.0.zip"
HEADER_ROW = "| Category | Mod | Description | Version | Download |"


def add_zipped(root, name, inside="Mods/tech/"):
    (root / name).mkdir()
    with zipfile.ZipFile(root / name / f"{name}.zip", "w") as archive:
        archive.writestr(f"{inside}{name}/entry.lua",
                         'declare_plugin("%s", { version = "2.0", description = "A pad.", category = "Helipad" })' % name)


def add_released(root, name, category="Infantry", description="Walks."):
    (root / name).mkdir()
    (root / name / "release.json").write_text(json.dumps(
        {"name": name, "description": description, "category": category, "version": "1.2.0", "download": DOWNLOAD}),
        encoding="utf-8")


def catalogue(root):
    assert main(root) == 0
    return (root / "README.md").read_text(encoding="utf-8")


def cells(line):
    """The cells of a table row, the escaped pipes of a cell kept as they are."""
    parts = line.strip().strip("|").replace("\\|", "\0").split("|")
    return [part.strip().replace("\0", "\\|") for part in parts]


def table(root):
    """The table's rows, mod name -> cells."""
    return {cells(line)[1].split("]")[0].lstrip("["): cells(line)
            for line in catalogue(root).splitlines() if line.startswith("| ") and "](" in line.split("|")[2]}


def test_lists_the_mods_in_one_table_with_the_category_as_a_column(tmp_path):
    add_released(tmp_path, "Walker")
    add_released(tmp_path, "Lifter", category="Cargo")
    text = catalogue(tmp_path)
    assert text.count(HEADER_ROW) == 1
    assert len([line for line in text.splitlines() if line.startswith("|-") and set(line) <= set("|- ")]) == 1
    assert not [line for line in text.splitlines() if line.startswith("## ")]


def test_gives_a_direct_download_of_the_release(tmp_path):
    add_released(tmp_path, "Walker")
    assert table(tmp_path)["Walker"] == ["Infantry", "[Walker](./Walker)", "Walks.", "1.2.0", f"[ZIP]({DOWNLOAD})"]


def test_still_lists_the_mods_whose_zip_is_in_the_repository(tmp_path):
    add_released(tmp_path, "Walker")
    add_zipped(tmp_path, "Pad")
    found = table(tmp_path)
    assert set(found) == {"Walker", "Pad"}
    assert found["Pad"] == ["Helipad", "[Pad](./Pad)", "A pad.", "2.0", "[ZIP](./Pad/Pad.zip?raw=true)"]


def test_does_not_list_a_zip_that_cannot_be_extracted_into_saved_games(tmp_path, capsys):
    add_released(tmp_path, "Walker")
    add_zipped(tmp_path, "Loose", inside="")
    assert set(table(tmp_path)) == {"Walker"}
    assert "Loose" in capsys.readouterr().err


def test_groups_the_mods_by_category_then_by_name(tmp_path):
    add_released(tmp_path, "Zulu", category="Infantry")
    add_released(tmp_path, "Alpha", category="Infantry")
    add_released(tmp_path, "Truck", category="Cargo")
    add_released(tmp_path, "Boat", category="Naval")
    add_released(tmp_path, "Crane", category="Cargo")
    rows = [cells(line) for line in catalogue(tmp_path).splitlines() if line.startswith("| ") and "](" in line.split("|")[2]]
    assert [(row[0], row[1].split("]")[0].lstrip("[")) for row in rows] == [
        ("Cargo", "Crane"), ("Cargo", "Truck"), ("Infantry", "Alpha"), ("Infantry", "Zulu"), ("Naval", "Boat")]


def test_a_mod_without_a_category_is_listed_under_misc(tmp_path):
    (tmp_path / "Odd").mkdir()
    (tmp_path / "Odd" / "release.json").write_text(json.dumps(
        {"name": "Odd", "description": "?", "version": "1.0.0", "download": DOWNLOAD}), encoding="utf-8")
    assert table(tmp_path)["Odd"][0] == "Misc"


def test_puts_only_the_title_and_one_sentence_above_the_table(tmp_path):
    add_released(tmp_path, "Walker")
    lines = catalogue(tmp_path).splitlines()
    above = [line for line in lines[:lines.index(HEADER_ROW)] if line.strip()]
    assert len(above) == 2
    assert above[0].startswith("# ")
    assert "Saved Games" in above[1] and not above[1].startswith(">")


def test_a_pipe_in_a_description_does_not_break_the_row(tmp_path):
    add_released(tmp_path, "Walker", description="Walks | runs.")
    row = table(tmp_path)["Walker"]
    assert len(row) == 5 and row[2] == "Walks \\| runs."


def test_a_second_run_changes_nothing_and_says_so(tmp_path):
    add_released(tmp_path, "Walker")
    assert main(tmp_path) == 0
    assert main(tmp_path) == 1
