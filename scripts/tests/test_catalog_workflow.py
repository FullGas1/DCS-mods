"""The catalogue workflow cannot be run here: its structure is what is checked, since the guarantees live in it."""
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

WORKFLOW = Path(__file__).parents[2] / ".github" / "workflows" / "catalog.yml"


@pytest.fixture(scope="module")
def workflow():
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def triggers(workflow):
    return workflow.get("on", workflow.get(True))  # YAML reads a bare `on` as the boolean True


def commands(job):
    return "\n".join(step.get("run", "") for step in job["steps"])


def test_runs_on_a_push_to_main_and_by_hand_and_nothing_else(workflow):
    on = triggers(workflow)
    assert set(on) == {"push", "workflow_dispatch"}
    assert on["push"]["branches"] == ["main"]


def test_neither_job_runs_from_another_branch(workflow):
    for job in workflow["jobs"].values():
        assert job["if"] == "github.ref == 'refs/heads/main'"


def test_the_page_is_deployed_after_the_catalogue_has_committed(workflow):
    assert workflow["jobs"]["pages"]["needs"] == "catalog"
    checkout = workflow["jobs"]["pages"]["steps"][0]
    assert checkout["with"]["ref"] == "main"  # main as it is after the catalogue's commit, not the commit that started the run


def test_the_page_job_has_only_the_permissions_pages_needs(workflow):
    assert workflow["jobs"]["pages"]["permissions"] == {"contents": "read", "pages": "write", "id-token": "write"}
    assert workflow["permissions"] == {"contents": "write"}  # the catalogue job commits; nothing more at the top


def test_the_page_is_built_into_a_folder_and_uploaded_from_it(workflow):
    pages = workflow["jobs"]["pages"]
    assert "--site _site" in commands(pages)
    upload = [step for step in pages["steps"] if step.get("uses", "").startswith("actions/upload-pages-artifact")]
    assert [step["with"]["path"] for step in upload] == ["_site"]


def test_an_up_to_date_catalogue_does_not_stop_the_page(workflow):
    # the script exits 1 when nothing changed: that is not a failure of the build
    assert "|| test $? -eq 1" in commands(workflow["jobs"]["pages"])


def test_the_page_is_never_committed(workflow):
    assert "_site" not in commands(workflow["jobs"]["catalog"])
    assert "git add" not in commands(workflow["jobs"]["pages"])
    assert "_site/" in (WORKFLOW.parents[2] / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_deploys_to_the_github_pages_environment_once_at_a_time(workflow):
    pages = workflow["jobs"]["pages"]
    assert pages["environment"]["name"] == "github-pages"
    assert pages["concurrency"] == {"group": "pages", "cancel-in-progress": False}
    assert [step for step in pages["steps"] if step.get("uses", "").startswith("actions/deploy-pages")]
