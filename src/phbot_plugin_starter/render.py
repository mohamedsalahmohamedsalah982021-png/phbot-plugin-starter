"""Turn a :class:`PluginSpec` into files on disk.

Templates live next to this module and use ``@@name@@`` placeholders. That
syntax is used instead of :class:`string.Template` because the templates carry
GitHub Actions expressions (``${{ matrix.python-version }}``), shell snippets and
Python ``%`` formatting, and none of those should need escaping.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, NamedTuple

from .spec import PluginSpec, SpecError

TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"
PLACEHOLDER_RE = re.compile(r"@@([a-z_]+)@@")

#: GitHub commit of phbot-plugin-kit the generated project pins. Bump it here
#: when the kit changes; the generated requirements file and README both use it.
KIT_URL = "https://github.com/mohamedsalahmohamedsalah982021-png/phbot-plugin-kit"
KIT_REVISION = "407c679fae9e09cd2c25b49e58eb1774bdfa37e7"


class RenderError(ValueError):
    """A template asked for a value the spec does not provide."""


class FileSpec(NamedTuple):
    """One file to write: where it goes and which template fills it."""

    path: str
    template: str
    overrides: Dict[str, str]


def context_for(spec: PluginSpec) -> Dict[str, str]:
    """Every value the templates may use."""
    return {
        "name": spec.name,
        "module": spec.module,
        "pname": spec.pname,
        "pversion": spec.pversion,
        "pauthor": spec.pauthor,
        "purl": spec.purl,
        "variant": spec.variant,
        "year": str(spec.year),
        "plugin_relpath": spec.plugin_relpath,
        "index_row": spec.index_row(),
        "hook_names": repr(list(spec.hooks)),
        "hook_list": ", ".join(spec.hooks),
        "kit_url": KIT_URL,
        "kit_revision": KIT_REVISION,
        "kit_requirement": "phbot-plugin-kit @ git+%s@%s" % (KIT_URL, KIT_REVISION),
        "gui_section": "",
    }


def render(template_name: str, context: Dict[str, str]) -> str:
    """Render one template, failing loudly on an unknown placeholder."""
    path = TEMPLATE_DIR / template_name
    if not path.is_file():
        raise RenderError("missing template %s" % path)
    text = path.read_text(encoding="utf-8")

    def replace(match):
        key = match.group(1)
        if key not in context:
            raise RenderError(
                "template %s uses @@%s@@, which the spec does not provide"
                % (template_name, key)
            )
        return context[key]

    rendered = PLACEHOLDER_RE.sub(replace, text).replace("\r\n", "\n")
    if not rendered.endswith("\n"):
        rendered += "\n"
    return rendered


def file_plan(spec: PluginSpec) -> List[FileSpec]:
    """The files a generated project contains, in a stable order."""
    plugin_template = (
        "plugin_gui.py.tmpl" if spec.is_gui else "plugin_minimal.py.tmpl"
    )
    behaviour_template = (
        "behaviour_gui.py.tmpl" if spec.is_gui else "behaviour_minimal.py.tmpl"
    )
    return [
        FileSpec("README.md", "readme.md.tmpl", {}),
        FileSpec("LICENSE", "license.tmpl", {}),
        FileSpec("requirements-dev.txt", "requirements-dev.txt.tmpl", {}),
        FileSpec("pyproject.toml", "pyproject.toml.tmpl", {}),
        FileSpec(".gitignore", "gitignore.tmpl", {}),
        FileSpec(".github/workflows/ci.yml", "ci.yml.tmpl", {}),
        FileSpec(spec.plugin_relpath, plugin_template, {}),
        FileSpec("tests/conftest.py", "conftest.py.tmpl", {}),
        FileSpec("tests/test_plugin_contract.py", "test_contract.py.tmpl", {}),
        FileSpec("tests/test_behaviour.py", behaviour_template, {}),
        FileSpec("tests/test_readme.py", "test_readme.py.tmpl", {}),
    ]


def write_project(
    spec: PluginSpec,
    root: Path,
    force: bool = False,
    dry_run: bool = False,
) -> List[Path]:
    """Write the project under ``root`` and return the paths written."""
    root = Path(root)
    if root.exists():
        if not root.is_dir():
            raise SpecError("%s exists and is not a directory" % root)
        existing = sorted(child.name for child in root.iterdir())
        if existing and not force:
            raise SpecError(
                "%s is not empty (%s); pass --force to write into it"
                % (root, ", ".join(existing[:5]))
            )
    base = context_for(spec)
    if spec.is_gui:
        base["gui_section"] = render("gui_section.md.tmpl", base)
    written: List[Path] = []
    for item in file_plan(spec):
        target = root / item.path
        if dry_run:
            written.append(target)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        text = render(item.template, dict(base, **item.overrides))
        target.write_text(text, encoding="utf-8", newline="\n")
        written.append(target)
    return written
