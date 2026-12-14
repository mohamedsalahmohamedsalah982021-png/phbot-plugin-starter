# phbot-plugin-starter

One command that scaffolds a phBot plugin project someone can actually review:
the plugin file, a README with a plugin-index row, a LICENSE, a pytest suite
that runs against [phbot-plugin-kit](https://github.com/mohamedsalahmohamedsalah982021-png/phbot-plugin-kit),
and a CI workflow.

phBot loads a plugin as a single `.py` file in its `Plugins` folder and calls
functions in it by name. There is no package, no entry point and no registry,
which is why plugin repositories tend to be one file with no tests. This
generator keeps the single file, and adds the parts that make it testable
without phBot and without the game.

```bash
$ phbot-plugin-new my-plugin
created 11 files in ./my_plugin (variant: minimal)
  README.md   <- description, plugin-index row, what is documented
  LICENSE
  requirements-dev.txt
  pyproject.toml
  .gitignore
  .github/workflows/ci.yml
  Plugins/my_plugin.py   <- phBot loads this file
  tests/conftest.py
  tests/test_plugin_contract.py
  tests/test_behaviour.py
  tests/test_readme.py
```

## Install

```bash
git clone https://github.com/mohamedsalahmohamedsalah982021-png/phbot-plugin-starter
cd phbot-plugin-starter
python -m pip install -e ".[dev]"
phbot-plugin-new --help
```

Python 3.8 or newer, standard library only; the generator itself has no
dependencies. `python -m phbot_plugin_starter` works the same as the
`phbot-plugin-new` script.

## Use

```bash
phbot-plugin-new my-plugin                  # hooks only
phbot-plugin-new party-notes --gui          # hooks plus a QtBind tab
phbot-plugin-new my-plugin --dry-run        # list the files, write nothing
phbot-plugin-new my-plugin --author "Your Name" --url https://example.com/my_plugin.py
phbot-plugin-new my-plugin --version 0.2.0 --pname MyPlugin --out ~/src
```

The name becomes three things, and `--pname` overrides the second:

| Input | Module and file | `pName` |
| --- | --- | --- |
| `my-plugin` | `my_plugin.py` | `myPlugin` |
| `my_plugin` | `my_plugin.py` | `myPlugin` |
| `AutoStyria` | `AutoStyria.py` | `AutoStyria` |

Names that would shadow a module the plugin system provides (`phBot`,
`QtBind`, `phBotChat`, `conftest`) are refused, as is anything that is not a
letter followed by letters, digits, `-` or `_`. A non-empty target directory is
refused unless you pass `--force`.

## What gets generated

```
my_plugin/
├── Plugins/my_plugin.py          the plugin phBot loads
├── tests/conftest.py             loads the plugin the way phBot does
├── tests/test_plugin_contract.py lints clean, names set, hooks present, no too-new syntax
├── tests/test_behaviour.py       what the hooks do, through the kit's simulator
├── tests/test_readme.py          the plugin-index row still matches pName/pVersion
├── requirements-dev.txt          phbot-plugin-kit pinned to a commit, plus pytest
├── pyproject.toml                pytest config only; the repo is not a package
├── .github/workflows/ci.yml      lint and test on 3.8, 3.10, 3.12
├── README.md                     install, plugin-index row, documented-vs-convention table
└── LICENSE                       MIT
```

### `--minimal`

The documented hooks a plugin usually needs, each a stub that logs:
`connected`, `disconnected`, `joined_game`, `event_loop`, `handle_joymax`,
`handle_silkroad`, `finished`. The Events page says not to define hooks you do
not need, so `teleported`, `handle_chat`, `handle_event` and
`character_listing` are named in the README rather than stubbed.

### `--gui`

The same hooks plus a tab on phBot's Plugins page: a status label, an
"Announce on login" check box, a message line and a "Preview message" button.
`QtBind.init` gets `__name__` once at load time and the callbacks are passed by
name as strings, which is what the GUI API requires. The generated tests drive
those widgets through the kit's fake `QtBind`, so a callback name that does not
exist fails in CI instead of in the bot.

## What the generated tests prove

Run in the generated project:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest                       # 15 tests (minimal) or 16 (gui)
python -m phbot_kit.lint Plugins/      # clean
```

They prove the file phBot will load has the names phBot reads, that every hook
has the right arity, that the packet hooks always return `True`/`False`, that
the plugin does what its tests say when a login is played at it, and that the
README's plugin-index row still matches the plugin. They cannot prove the
plugin works in game: there is no client, no server, no packet layout and no
account anywhere in this tree.

## Where the API knowledge comes from

Every hook name, argument count and `QtBind` call in the templates comes from
phBot's published plugin documentation, checked on 14 December 2026:

| Claim | Source |
| --- | --- |
| A plugin is one `.py` file in `Plugins/`; the plugin interpreter is Python 3.4/3.8 | <https://plugins.phbot.org/> |
| Hook names and arguments (`connected`, `joined_game`, `event_loop`, `handle_joymax(opcode, data)`, `handle_chat(t, player, msg)`, ...) | <https://plugins.phbot.org/phbot-api/events> |
| `joined_game` runs before any character data is loaded | <https://plugins.phbot.org/phbot-api/events> |
| `event_loop` runs every 500 ms | <https://plugins.phbot.org/phbot-api/events> |
| Packet hooks return `True` to keep a packet, `False` to drop it | <https://plugins.phbot.org/example-plugins> |
| `QtBind.init(ModuleName, TabName)` takes `__name__`, runs once at load, callbacks by name | <https://plugins.phbot.org/gui-api> |
| `createLabel`, `createCheckBox`, `createLineEdit`, `createButton`, `setText`, `text` and their argument order | <https://plugins.phbot.org/gui-api> |
| `log(text)` writes to the bot log | <https://plugins.phbot.org/phbot-api/log> |

Four module-level names are **not** on any page of that documentation:

| Name | Status |
| --- | --- |
| `pName` | ecosystem convention: plugin lists and managers read it; no doc page names it |
| `pVersion` | ecosystem convention, same |
| `pAuthor` | ecosystem convention |
| `pUrl` | ecosystem convention |

The generator writes all four and says so in every generated README, because
the alternative is a plugin that silently does not show up in a plugin list.
phbot-plugin-kit's linter treats `pName`/`pVersion` the same way (PK001-PK004),
for the same reason. Two more choices in the templates are this project's, not
the docs': the load line logs `pName` where the docs' example logs `__name__`,
and `pName` defaults to camelCase of the file name. Both are listed in the
generated README under "What is documented, and what is convention", and
`--pname` changes the second.

## What this is not

- No game, phBot, packet or automation code. The templates log, tick, forward
  packets untouched and set a label; nothing walks, attacks, trades or injects.
- No publishing. The generator writes files and stops; nothing is pushed,
  uploaded or released.
- Not a plugin loader. It does not import the plugin itself; the generated
  tests use phbot-plugin-kit for that.

## Reviewer checklist

[`docs/reviewer-checklist.md`](docs/reviewer-checklist.md) lists what someone
who has never played Silkroad can check in ten minutes, what needs a little
patience, and what genuinely cannot be checked without the game.

## Limits

- The generated plugin is a stub. It logs; it does not do anything a player
  would want yet.
- The kit's fake `QtBind` records widget calls and never lays anything out, so
  a tab that passes tests can still be laid out badly in the bot.
- Which `QtBind` methods a given phBot build exposes cannot be checked here;
  some builds are missing methods other builds have.
- The generator pins the kit to one commit. When the kit changes, `KIT_REVISION`
  in `src/phbot_plugin_starter/render.py` is the single place to bump.

## Layout

```
src/phbot_plugin_starter/  spec.py (names)  render.py (templates -> files)  cli.py
src/phbot_plugin_starter/templates/  the files a generated project is made of
tests/                     spec, render, cli, and the end-to-end generated-project tests
docs/                      reviewer checklist
proof/                     captured run: generator tests, generated project lint and tests
```

## License

MIT. phBot itself is commercial software by ProjectHax; this package contains
no phBot code and no game code.
