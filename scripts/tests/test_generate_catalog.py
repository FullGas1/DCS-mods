"""The catalogue of a showcase holding both kinds of mods: published as a release, or with their ZIP here."""
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from generate_catalog import main

DOWNLOAD = "https://github.com/FullGas1/DCS-mods/releases/download/Walker-v1.2.0/Walker-1.2.0.zip"


def add_zipped(root, name, inside="Mods/tech/"):
    (root / name).mkdir()
    with zipfile.ZipFile(root / name / f"{name}.zip", "w") as archive:
        archive.writestr(f"{inside}{name}/entry.lua",
                         'declare_plugin("%s", { version = "2.0", description = "A pad.", category = "Helipad" })' % name)


def add_released(root, name):
    (root / name).mkdir()
    (root / name / "release.json").write_text(json.dumps(
        {"name": name, "description": "Walks.", "category": "Infantry", "version": "1.2.0", "download": DOWNLOAD}),
        encoding="utf-8")


def rows(root):
    assert main(root) == 0
    return {line.split("]")[0].lstrip("| ["): line
            for line in (root / "README.md").read_text(encoding="utf-8").splitlines() if line.startswith("| [")}


def test_gives_a_direct_download_of_the_release(tmp_path):
    add_released(tmp_path, "Walker")
    assert rows(tmp_path)["Walker"] == (
        f"| [Walker](./Walker) | Walks. | 1.2.0 | [ZIP]({DOWNLOAD}) |")


def test_still_lists_the_mods_whose_zip_is_in_the_repository(tmp_path):
    add_released(tmp_path, "Walker")
    add_zipped(tmp_path, "Pad")
    found = rows(tmp_path)
    assert set(found) == {"Walker", "Pad"}
    assert found["Pad"] == "| [Pad](./Pad) | A pad. | 2.0 | [ZIP](./Pad/Pad.zip?raw=true) |"


def test_does_not_list_a_zip_that_cannot_be_extracted_into_saved_games(tmp_path, capsys):
    add_released(tmp_path, "Walker")
    add_zipped(tmp_path, "Loose", inside="")
    assert set(rows(tmp_path)) == {"Walker"}
    assert "Loose" in capsys.readouterr().err
