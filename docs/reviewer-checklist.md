# What a reviewer outside Silkroad can judge

phBot is a bot for a 2005 MMO, and this repository is a scaffolding tool for
its plugins. Almost nothing here needs the game to check.

## Checkable in ten minutes

1. **It runs and it is tested.**
   `python -m pip install -e ".[dev]" && python -m pytest`.
   The suite generates both variants into a temp directory, lints each with
   phbot-plugin-kit's linter, then runs each generated project's own pytest
   suite in a subprocess. The captured run is in `proof/`.
2. **One command does the work.**
   `phbot-plugin-new my-plugin --dry-run` lists eleven files and writes
   nothing; drop `--dry-run` and they appear. `--gui` switches the plugin
   template.
3. **The output is a real project, not a sketch.**
   Open any generated `README.md`: install steps, a plugin-index row, a layout
   table, a documented-versus-convention table and a limits section.
4. **It is honest about its sources.**
   The root README maps every hook, argument count and `QtBind` call to a page
   of <https://plugins.phbot.org>, and states plainly that `pName`,
   `pVersion`, `pAuthor` and `pUrl` are ecosystem convention with no
   documentation page behind them. The generated README says the same.
5. **Nothing in it is game code.**
   Search the tree for `socket`, `requests`, `urllib`, `inject`, `walk`,
   `attack`: no hits at all. Searching for `opcode` and `packet` finds the
   documented hook signature `handle_joymax(opcode, data)`, comments saying
   packets are forwarded untouched, and two tests that pass three bytes and
   assert `forwarded is True`. There is no packet layout, no opcode table, no
   network call and no account anywhere.
6. **The names phBot reads are tested, not assumed.**
   `tests/test_plugin_contract.py` in a generated project fails if `pName`,
   `pVersion`, a hook name, a hook's arity or the README row drifts.
7. **The linter is the ecosystem's, not one this generator invented.**
   The generated project depends on phbot-plugin-kit from git at a pinned
   commit, and CI runs `python -m phbot_kit.lint Plugins/` before `pytest`.

## Checkable with a little patience

- **Template discipline.** `src/phbot_plugin_starter/templates/` holds the
  files; `render.py` fills `@@name@@` placeholders and refuses unknown ones,
  so a typo in a template fails a test instead of shipping.
- **Determinism.** Generating twice with the same arguments produces
  byte-identical trees (`test_generating_twice_produces_identical_bytes`).
- **Refusals.** Bad names, reserved module names, bad versions, non-http URLs
  and non-empty target directories are refused with a message that says what
  to do; each has a test.
- **Test design.** The generated behaviour tests assert what a plugin did (log
  lines written, packets forwarded, a label's text), not how it did it.
- **The Python 3.4 guard.** phBot's docs put the plugin interpreter at Python
  3.4/3.8, so a generated test parses the plugin and fails on f-strings,
  walrus operators or `match`. That is a static check, and the README says so.

## Not checkable without the game

- Whether a generated plugin behaves correctly in game: timing, packet
  ordering, whether a `QtBind` method exists on the user's phBot build.
- Whether phBot's undocumented behaviour matches the kit's strictness about
  packet hooks returning `None`.
- Whether a plugin's Python stays compatible with the interpreter inside a
  particular phBot release.

## Questions a reviewer should ask

- Does the generator invent facts, or does it say which parts are convention?
  (It says which, in the root README and in every generated README.)
- Can a generated project pass its own tests and still be wrong? (Yes: the
  tests cover the plugin's logic and its API contract, not the game.)
- Does `--gui` produce a plugin whose callbacks actually resolve? (Yes: the
  generated test fires each widget's callback by name through the fake
  `QtBind`, so a renamed function fails.)
- Is the dependency pinned? (`requirements-dev.txt` and `pyproject.toml` both
  pin phbot-plugin-kit to a commit, not a branch.)
