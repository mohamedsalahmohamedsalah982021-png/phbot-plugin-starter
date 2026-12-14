"""End to end: generate a project, lint it with the kit, run its tests.

These are the tests that matter. Everything else in this suite checks the
generator's own parts; this one checks the thing a user receives, using the
same two commands the generated README and CI workflow tell them to run.
"""

import ast
import subprocess
import sys

import pytest

from phbot_kit import lint_paths

from phbot_plugin_starter.cli import main

VARIANTS = ["minimal", "gui"]


def generate(tmp_path, variant="minimal", name="my-plugin", author="Test Author"):
    args = [name, "--author", author, "--out", str(tmp_path)]
    if variant == "gui":
        args.insert(1, "--gui")
    assert main(args) == 0
    return tmp_path / name.replace("-", "_")


def run(args, cwd):
    return subprocess.run(
        [sys.executable] + args,
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        universal_newlines=True,
    )


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_project_is_complete(tmp_path, variant):
    root = generate(tmp_path, variant)
    for relative in (
        "README.md",
        "LICENSE",
        "requirements-dev.txt",
        "pyproject.toml",
        ".gitignore",
        ".github/workflows/ci.yml",
        "Plugins/my_plugin.py",
        "tests/conftest.py",
        "tests/test_plugin_contract.py",
        "tests/test_behaviour.py",
        "tests/test_readme.py",
    ):
        assert (root / relative).is_file(), relative


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_plugin_lints_clean_with_the_kits_linter(tmp_path, variant):
    root = generate(tmp_path, variant)
    report = lint_paths([root / "Plugins"])
    findings = [
        finding.render(path) for path, items in report.items() for finding in items
    ]
    assert findings == []


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_kit_linter_passes_from_the_project_root(tmp_path, variant):
    root = generate(tmp_path, variant)
    result = run(["-m", "phbot_kit.lint", "Plugins/"], root)
    assert result.returncode == 0, result.stdout
    assert "clean" in result.stdout


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_generated_tests_pass(tmp_path, variant):
    root = generate(tmp_path, variant)
    result = run(["-m", "pytest", "-p", "no:cacheprovider"], root)
    assert result.returncode == 0, result.stdout
    assert " passed" in result.stdout


def test_the_gui_project_tests_its_widgets(tmp_path):
    root = generate(tmp_path, "gui")
    result = run(["-m", "pytest", "-p", "no:cacheprovider", "-v", "-o", "addopts="], root)
    assert result.returncode == 0, result.stdout
    assert "test_the_tab_is_created_once_with_the_module_name" in result.stdout
    assert "test_ticking_the_box_announces_once_per_login" in result.stdout


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_plugin_uses_no_syntax_phbot_cannot_load(tmp_path, variant):
    root = generate(tmp_path, variant)
    source = (root / "Plugins" / "my_plugin.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in ast.walk(tree):
        assert not isinstance(node, ast.JoinedStr), "f-string at line %d" % node.lineno
        if hasattr(ast, "NamedExpr"):
            assert not isinstance(node, ast.NamedExpr), "walrus at line %d" % node.lineno
    compile(source, "plugin.py", "exec")


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_readme_row_matches_the_plugin(tmp_path, variant):
    root = generate(tmp_path, variant)
    readme = (root / "README.md").read_text(encoding="utf-8")
    rows = [line for line in readme.splitlines() if line.startswith("| `my_plugin` |")]
    assert len(rows) == 1
    assert "| 0.1.0 |" in rows[0]
    assert "| %s |" % variant in rows[0]


def test_the_readme_says_which_names_are_convention(tmp_path):
    root = generate(tmp_path, "minimal")
    readme = (root / "README.md").read_text(encoding="utf-8")
    for name in ("pName", "pVersion", "pAuthor", "pUrl"):
        row = [line for line in readme.splitlines() if line.startswith("| `%s`" % name)]
        assert row, "no documented/convention row for %s" % name
        assert "convention" in row[0]
    assert "plugins.phbot.org/phbot-api/events" in readme


def test_the_ci_workflow_runs_the_same_two_commands(tmp_path):
    root = generate(tmp_path, "minimal")
    workflow = (root / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert "phbot_kit.lint Plugins/" in workflow
    assert "python -m pytest" in workflow
    assert "requirements-dev.txt" in workflow
    assert "3.8" in workflow


def test_the_dev_requirements_pin_the_kit(tmp_path):
    root = generate(tmp_path, "minimal")
    requirements = (root / "requirements-dev.txt").read_text(encoding="utf-8")
    assert "phbot-plugin-kit @ git+https://github.com/" in requirements
    assert "@407c679fae9e09cd2c25b49e58eb1774bdfa37e7" in requirements


def test_a_renamed_plugin_keeps_every_file_in_step(tmp_path):
    root = generate(tmp_path, "gui", name="party-notes", author="Sam")
    plugin = (root / "Plugins" / "party_notes.py").read_text(encoding="utf-8")
    assert "pName = 'partyNotes'" in plugin
    assert "pAuthor = 'Sam'" in plugin
    readme = (root / "README.md").read_text(encoding="utf-8")
    assert "# partyNotes" in readme
    assert (root / "tests" / "test_behaviour.py").read_text(encoding="utf-8").count(
        "partyNotes"
    ) > 1
