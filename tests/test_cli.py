"""The command line: exit codes, the summary, --json, and the placeholder note."""

import json

from phbot_plugin_starter.cli import main


def test_a_plain_run_creates_the_project(tmp_path, capsys):
    assert main(["my-plugin", "--author", "A B", "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "created 11 files" in out
    assert "phBot loads this file" in out
    assert (tmp_path / "my_plugin" / "Plugins" / "my_plugin.py").is_file()


def test_a_bad_name_exits_2_with_a_usable_message(tmp_path, capsys):
    assert main(["9lives", "--out", str(tmp_path)]) == 2
    assert "not a usable plugin name" in capsys.readouterr().err


def test_a_taken_directory_exits_2(tmp_path, capsys):
    root = tmp_path / "my_plugin"
    root.mkdir()
    (root / "keep.txt").write_text("x")
    assert main(["my-plugin", "--author", "A", "--out", str(tmp_path)]) == 2
    assert "--force" in capsys.readouterr().err


def test_placeholders_are_called_out(tmp_path, capsys):
    assert main(["my-plugin", "--author", "TODO: your name", "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "placeholder" in out
    assert "pAuthor" in out
    assert "pUrl" in out


def test_json_output_is_machine_readable(tmp_path, capsys):
    assert main(["my-plugin", "--author", "A", "--out", str(tmp_path), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["pName"] == "myPlugin"
    assert payload["variant"] == "minimal"
    assert len(payload["files"]) == 11
    assert payload["root"].endswith("my_plugin")


def test_the_gui_flag_reaches_the_output(tmp_path, capsys):
    assert main(["my-plugin", "--gui", "--author", "A", "--out", str(tmp_path), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["variant"] == "gui"


def test_dry_run_says_what_it_would_do_and_writes_nothing(tmp_path, capsys):
    assert main(["my-plugin", "--author", "A", "--out", str(tmp_path), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "would create 11 files" in out
    assert "nothing was written" in out
    assert not (tmp_path / "my_plugin").exists()


def test_version_and_pname_are_carried_through(tmp_path, capsys):
    args = [
        "my-plugin",
        "--author", "A",
        "--version", "2.3.1",
        "--pname", "Custom Name",
        "--out", str(tmp_path),
        "--json",
    ]
    assert main(args) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["pVersion"] == "2.3.1"
    assert payload["pName"] == "Custom Name"
    plugin = (tmp_path / "my_plugin" / "Plugins" / "my_plugin.py").read_text()
    assert "pName = 'Custom Name'" in plugin
    assert "pVersion = '2.3.1'" in plugin
