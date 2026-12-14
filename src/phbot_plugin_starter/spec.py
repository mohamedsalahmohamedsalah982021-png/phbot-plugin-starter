"""What a generated project is: one validated plugin name and the rest derived.

Everything the templates need comes from a :class:`PluginSpec`, so a wrong name
is rejected before a single file is written.
"""

from __future__ import annotations

import datetime
import re
import subprocess
from dataclasses import dataclass
from typing import Optional, Tuple

VARIANTS = ("minimal", "gui")

#: File names phBot itself provides as modules, or that would confuse the
#: loader. A plugin file with one of these names could shadow a module the
#: plugin system imports.
RESERVED_MODULES = frozenset(
    ["phbot", "phbotchat", "qtbind", "conftest", "setup", "__init__", "test"]
)

NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")
VERSION_RE = re.compile(r"^\d+\.\d+(?:\.\d+)?$")

#: Hooks every generated plugin defines, in the order the docs list them.
#: The Events page says a plugin should define only the hooks it needs, so the
#: starter leaves out teleported/handle_chat/handle_event/character_listing and
#: names them in the README instead.
HOOKS_COMMON: Tuple[str, ...] = (
    "connected",
    "disconnected",
    "joined_game",
    "event_loop",
    "handle_joymax",
    "handle_silkroad",
    "finished",
)


class SpecError(ValueError):
    """The requested project cannot be generated as asked."""


def default_author() -> str:
    """The git user name, or a visible placeholder.

    A starter should not invent an author, so when git has no name configured
    the placeholder says what it is.
    """
    try:
        completed = subprocess.run(
            ["git", "config", "user.name"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):  # pragma: no cover - no git
        return "TODO: your name"
    name = completed.stdout.decode("utf-8", "replace").strip()
    return name or "TODO: your name"


def _camel(name: str) -> str:
    """``my-plugin`` and ``my_plugin`` both become ``myPlugin``."""
    parts = [part for part in re.split(r"[-_]+", name) if part]
    if not parts:
        return name
    head, tail = parts[0], parts[1:]
    return head + "".join(part[:1].upper() + part[1:] for part in tail)


@dataclass(frozen=True)
class PluginSpec:
    """One plugin to generate."""

    name: str
    module: str
    pname: str
    pversion: str
    pauthor: str
    purl: str
    variant: str
    year: int

    @property
    def hooks(self) -> Tuple[str, ...]:
        return HOOKS_COMMON

    @property
    def is_gui(self) -> bool:
        return self.variant == "gui"

    @property
    def plugin_relpath(self) -> str:
        return "Plugins/%s.py" % self.module

    def index_row(self) -> str:
        """The row a plugin list or collection README shows for this plugin."""
        hooks = ", ".join(self.hooks)
        if self.is_gui:
            hooks += ", GUI tab"
        return "| `%s` | %s | %s | %s | %s |" % (
            self.module,
            self.pversion,
            self.variant,
            hooks,
            self.pauthor,
        )

    @classmethod
    def build(
        cls,
        name: str,
        variant: str = "minimal",
        pversion: str = "0.1.0",
        pauthor: Optional[str] = None,
        pname: Optional[str] = None,
        purl: Optional[str] = None,
        year: Optional[int] = None,
    ) -> "PluginSpec":
        raw = (name or "").strip()
        if not raw:
            raise SpecError("a plugin name is required, for example: my-plugin")
        if not NAME_RE.match(raw):
            raise SpecError(
                "%r is not a usable plugin name: start with a letter and use only "
                "letters, digits, '-' and '_'" % raw
            )
        module = raw.replace("-", "_")
        if module.lower() in RESERVED_MODULES:
            raise SpecError(
                "%r would shadow a module the plugin system provides; pick another name"
                % module
            )
        if variant not in VARIANTS:
            raise SpecError("variant must be one of: %s" % ", ".join(VARIANTS))
        if not VERSION_RE.match(pversion):
            raise SpecError(
                "version %r is not major.minor or major.minor.patch" % pversion
            )
        resolved_author = (pauthor or "").strip() or default_author()
        resolved_purl = (purl or "").strip() or "https://example.invalid/%s.py" % module
        if not resolved_purl.startswith(("http://", "https://")):
            raise SpecError("url %r must start with http:// or https://" % resolved_purl)
        resolved_pname = (pname or "").strip() or _camel(raw)
        if not re.match(r"^[A-Za-z][A-Za-z0-9 _.+-]*$", resolved_pname):
            raise SpecError("%r is not a usable pName" % resolved_pname)
        return cls(
            name=raw,
            module=module,
            pname=resolved_pname,
            pversion=pversion,
            pauthor=resolved_author,
            purl=resolved_purl,
            variant=variant,
            year=year if year is not None else datetime.date.today().year,
        )
