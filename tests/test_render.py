"""The file plan and the writer: what lands where, and what refuses to."""

import pytest

from phbot_plugin_starter.render import (
    RenderError,
    file_plan,
    render,
    write_project,
)
from phbot_plugin_starter.spec import PluginSpec, SpecError

EXPECTED = {
    "README.md",
    "LICENSE",
    "requirements-dev.txt",
    "pyproject.toml",
    ".gitignore",
    ".github/workflows/ci.yml",
    "Plugins/<module>.py",
    "tests/conftest.py",
    "tests/test_plugin_contract.py",
    "tests/test_behaviour.py",
    "tests/test_readme.py",
}


@pytest.mark.parametrize("variant", ["minimal", "gui"])
def test_both_variants_write_the_same_layout(variant):
    spec = PluginSpec.build("my-plugin", variant=variant, pauthor="A")
    paths = {item.path.replace(spec.module, "<module>") for item in file_plan(spec)}
    assert paths == EXPECTED


def test_an_unknown_placeholder_fails_loudly():
    with pytest.raises(RenderError):
        render("readme.md.tmpl", {"module": "x"})


def test_a_missing_template_fails_loudly():
    with pytest.raises(RenderError):
        render("nope.tmpl", {})


def test_generating_twice_produces_identical_bytes(tmp_path):
    spec = PluginSpec.build("my-plugin", pauthor="A", year=2026)
    first = write_project(spec, tmp_path / "one")
    second = write_project(spec, tmp_path / "two")
    assert [p.relative_to(tmp_path / "one") for p in first] == [
        p.relative_to(tmp_path / "two") for p in second
    ]
    for left, right in zip(first, second):
        assert left.read_bytes() == right.read_bytes(), left.name


def test_a_non_empty_directory_is_refused(tmp_path):
    root = tmp_path / "taken"
    root.mkdir()
    (root / "something").write_text("x")
    with pytest.raises(SpecError) as excinfo:
        write_project(PluginSpec.build("my-plugin", pauthor="A"), root)
    assert "--force" in str(excinfo.value)


def test_force_writes_into_a_non_empty_directory(tmp_path):
    root = tmp_path / "taken"
    root.mkdir()
    (root / "something").write_text("x")
    write_project(PluginSpec.build("my-plugin", pauthor="A"), root, force=True)
    assert (root / "README.md").is_file()
    assert (root / "something").is_file()


def test_dry_run_writes_nothing(tmp_path):
    root = tmp_path / "planned"
    planned = write_project(
        PluginSpec.build("my-plugin", pauthor="A"), root, dry_run=True
    )
    assert planned, "a dry run still reports the files it would write"
    assert not root.exists()


def test_a_file_where_the_project_should_go_is_refused(tmp_path):
    target = tmp_path / "my_plugin"
    target.write_text("not a directory")
    with pytest.raises(SpecError):
        write_project(PluginSpec.build("my-plugin", pauthor="A"), target)


def test_every_template_renders_with_the_standard_context():
    from phbot_plugin_starter.render import TEMPLATE_DIR, context_for

    spec = PluginSpec.build("my-plugin", variant="gui", pauthor="A")
    context = context_for(spec)
    for path in sorted(TEMPLATE_DIR.glob("*.tmpl")):
        assert render(path.name, context)
