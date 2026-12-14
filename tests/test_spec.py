"""Name handling: what the generator accepts, rejects and derives."""

import pytest

from phbot_plugin_starter.spec import PluginSpec, SpecError


def test_a_hyphenated_name_becomes_a_module_and_a_camel_case_pname():
    spec = PluginSpec.build("my-plugin", pauthor="A")
    assert spec.module == "my_plugin"
    assert spec.pname == "myPlugin"
    assert spec.plugin_relpath == "Plugins/my_plugin.py"


def test_an_underscored_name_gets_the_same_pname():
    assert PluginSpec.build("my_plugin", pauthor="A").pname == "myPlugin"


def test_a_camel_case_name_is_left_alone():
    spec = PluginSpec.build("AutoStyria", pauthor="A")
    assert spec.module == "AutoStyria"
    assert spec.pname == "AutoStyria"


@pytest.mark.parametrize("name", ["", "   ", "9lives", "my plugin", "my/plugin", "naïve", "-leading"])
def test_bad_names_are_rejected(name):
    with pytest.raises(SpecError):
        PluginSpec.build(name, pauthor="A")


@pytest.mark.parametrize("name", ["phBot", "qtbind", "phBotChat", "conftest"])
def test_names_that_would_shadow_a_plugin_module_are_rejected(name):
    with pytest.raises(SpecError) as excinfo:
        PluginSpec.build(name, pauthor="A")
    assert "shadow" in str(excinfo.value)


@pytest.mark.parametrize("version", ["1", "1.0.0.0", "v1.0", ""])
def test_bad_versions_are_rejected(version):
    with pytest.raises(SpecError):
        PluginSpec.build("my-plugin", pversion=version, pauthor="A")


def test_the_url_must_be_http():
    with pytest.raises(SpecError):
        PluginSpec.build("my-plugin", purl="ftp://example.com/x.py", pauthor="A")


def test_defaults_are_visible_placeholders_not_inventions():
    spec = PluginSpec.build("my-plugin", pauthor="")
    assert spec.purl == "https://example.invalid/my_plugin.py"
    assert spec.pauthor  # git name or a TODO placeholder, never empty


def test_the_index_row_names_the_plugin_version_and_hooks():
    row = PluginSpec.build("my-plugin", pauthor="A B").index_row()
    assert row.startswith("| `my_plugin` | 0.1.0 | minimal |")
    assert "handle_joymax" in row
    assert row.endswith("| A B |")


def test_the_gui_variant_says_so_in_the_row():
    row = PluginSpec.build("my-plugin", variant="gui", pauthor="A").index_row()
    assert "| gui |" in row
    assert "GUI tab" in row


def test_an_unknown_variant_is_rejected():
    with pytest.raises(SpecError):
        PluginSpec.build("my-plugin", variant="fancy", pauthor="A")
