import json
from unittest.mock import patch

import click
import pytest
from click.testing import CliRunner

import geomarc.config.manager as config_manager
from geomarc.cli.config_cli import config as config_command
from geomarc.cli.config_cli import validate_config_value


def test_load_config_returns_empty_for_missing_or_invalid_file(
    tmp_path,
    monkeypatch,
) -> None:
    config_path = tmp_path / "config.json"
    monkeypatch.setattr(config_manager, "get_config_path", lambda: config_path)

    assert config_manager.load_config() == {}

    config_path.write_text("{", encoding="utf-8")
    assert config_manager.load_config() == {}

    config_path.write_text(json.dumps(["not", "an", "object"]), encoding="utf-8")
    assert config_manager.load_config() == {}


def test_config_manager_saves_reads_updates_and_resets(
    tmp_path,
    monkeypatch,
) -> None:
    config_path = tmp_path / "config.json"
    monkeypatch.setattr(config_manager, "get_config_path", lambda: config_path)

    config_manager.save_config({"count": 4})
    assert config_manager.load_config() == {"count": 4}

    config_manager.set_config_value("opacity", 128)
    assert config_manager.get_config_value("count") == 4
    assert config_manager.get_config_value("opacity") == 128

    with pytest.raises(ValueError, match="Invalid configuration key"):
        config_manager.set_config_value("unknown", 1)

    config_manager.reset_config()
    assert not config_path.exists()
    assert config_manager.load_config() == {}


@pytest.mark.parametrize(
    ("key", "value", "expected"),
    [
        ("complexity", "HIGH", "high"),
        ("count", "3", 3),
        ("opacity", "255", 255),
        ("line_width", "0.1", 0.1),
    ],
)
def test_validate_config_value_accepts_valid_values(
    key: str,
    value: str,
    expected,
) -> None:
    assert validate_config_value(key, value) == expected


@pytest.mark.parametrize(
    ("key", "value", "message"),
    [
        ("complexity", "extra", "Complexity must be low, medium, or high"),
        ("count", "many", "Count must be an integer"),
        ("count", "2", "Count must be between 3 and 10"),
        ("opacity", "bright", "Opacity must be an integer"),
        ("opacity", "256", "Opacity must be between 0 and 255"),
        ("line_width", "wide", "Line width must be a number"),
        ("line_width", "0.09", "Line width must be at least 0.1"),
    ],
)
def test_validate_config_value_rejects_invalid_values(
    key: str,
    value: str,
    message: str,
) -> None:
    with pytest.raises(click.BadParameter, match=message):
        validate_config_value(key, value)


def test_config_cli_set_normalizes_key_and_value() -> None:
    with patch("geomarc.cli.config_cli.set_config_value") as set_value:
        result = CliRunner().invoke(
            config_command,
            ["set", "COMPLEXITY", "HIGH"],
        )

    assert result.exit_code == 0, result.output
    set_value.assert_called_once_with("complexity", "high")


def test_config_cli_show_and_reset() -> None:
    with (
        patch(
            "geomarc.cli.config_cli.load_config",
            return_value={"opacity": 80, "complexity": "low"},
        ),
        patch("geomarc.cli.config_cli.reset_config") as reset,
    ):
        runner = CliRunner()
        shown = runner.invoke(config_command, ["show"])
        reset_result = runner.invoke(config_command, ["reset"])

    assert shown.exit_code == 0, shown.output
    assert shown.output.index("complexity") < shown.output.index("opacity")
    assert reset_result.exit_code == 0, reset_result.output
    reset.assert_called_once_with()
