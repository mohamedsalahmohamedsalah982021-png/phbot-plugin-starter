"""``phbot-plugin-new``: scaffold one phBot plugin project."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional, Sequence

from .render import write_project
from .spec import PluginSpec, SpecError

EPILOG = """\
examples:
  phbot-plugin-new my-plugin
  phbot-plugin-new party-notes --gui --author "Your Name" --out ~/src
  phbot-plugin-new my-plugin --dry-run

The generated project is tested with phbot-plugin-kit:
https://github.com/mohamedsalahmohamedsalah982021-png/phbot-plugin-kit
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="phbot-plugin-new",
        description="Scaffold a phBot plugin: plugin file, README, LICENSE, "
        "tests against phbot-plugin-kit, and CI.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("name", help="plugin name, e.g. my-plugin (becomes myPlugin / my_plugin.py)")
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument(
        "--gui",
        dest="variant",
        action="store_const",
        const="gui",
        help="add a QtBind tab with a label, check box, line edit and button",
    )
    variant.add_argument(
        "--minimal",
        dest="variant",
        action="store_const",
        const="minimal",
        help="no GUI, hooks only (default)",
    )
    parser.set_defaults(variant="minimal")
    parser.add_argument("--out", default=".", help="parent directory for the project (default: .)")
    parser.add_argument("--version", dest="pversion", default="0.1.0", help="pVersion (default: 0.1.0)")
    parser.add_argument("--author", default=None, help="pAuthor (default: git user.name)")
    parser.add_argument("--pname", default=None, help="pName (default: camelCase of the name)")
    parser.add_argument("--url", default=None, help="pUrl (default: https://example.invalid/<module>.py)")
    parser.add_argument("--force", action="store_true", help="write into a directory that is not empty")
    parser.add_argument("--dry-run", action="store_true", help="list the files and write nothing")
    parser.add_argument("--json", action="store_true", help="machine-readable summary")
    return parser


def _summary(spec: PluginSpec, root: Path, written: List[Path], dry_run: bool) -> str:
    lines = [
        "%s %d files in %s (variant: %s)"
        % ("would create" if dry_run else "created", len(written), root, spec.variant),
    ]
    for path in written:
        try:
            relative = path.relative_to(root)
        except ValueError:  # pragma: no cover - paths are always under root
            relative = path
        note = ""
        if str(relative) == spec.plugin_relpath:
            note = "   <- phBot loads this file"
        elif str(relative) == "README.md":
            note = "   <- description, plugin-index row, what is documented"
        lines.append("  %s%s" % (relative, note))
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        spec = PluginSpec.build(
            args.name,
            variant=args.variant,
            pversion=args.pversion,
            pauthor=args.author,
            pname=args.pname,
            purl=args.url,
        )
        root = Path(args.out).expanduser() / spec.module
        written = write_project(spec, root, force=args.force, dry_run=args.dry_run)
    except SpecError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2

    if args.json:
        print(
            json.dumps(
                {
                    "root": str(root),
                    "variant": spec.variant,
                    "pName": spec.pname,
                    "pVersion": spec.pversion,
                    "dry_run": bool(args.dry_run),
                    "files": [str(path) for path in written],
                },
                indent=2,
            )
        )
        return 0

    print(_summary(spec, root, written, args.dry_run))
    placeholders = []
    if spec.pauthor.startswith("TODO"):
        placeholders.append("pAuthor")
    if "example.invalid" in spec.purl:
        placeholders.append("pUrl")
    if placeholders:
        print("\nnote: %s is still a placeholder; edit it before publishing." % " and ".join(placeholders))
    if args.dry_run:
        print("\nnothing was written (--dry-run)")
        return 0
    print(
        "\nnext:\n"
        "  cd %s\n"
        "  python -m pip install -r requirements-dev.txt\n"
        "  python -m pytest\n"
        "  python -m phbot_kit.lint %s"
        % (root, "Plugins/")
    )
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
