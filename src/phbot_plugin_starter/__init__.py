"""Scaffold a phBot plugin project that can be tested without phBot or the game.

The generator writes one plugin file the way phBot loads it (a single ``.py``
in ``Plugins/``), plus the project furniture that makes it reviewable: a
README with a plugin-index row, a LICENSE, a pytest suite that runs against
phbot-plugin-kit, and a CI workflow.
"""

from .render import FileSpec, file_plan, render, write_project
from .spec import PluginSpec, SpecError

__version__ = "0.1.0"

__all__ = [
    "FileSpec",
    "PluginSpec",
    "SpecError",
    "file_plan",
    "render",
    "write_project",
    "__version__",
]
