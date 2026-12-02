import json
from pathlib import Path
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from geomarc.cli.pdf_cli import pdf


@pytest.fixture
def input_pdf(tmp_path: Path) -> Path:
    path = tmp_path / "input.pdf"
    path.write_bytes(b"%PDF-1.4 test")
    return path


def test_pdf_command_forwards_options_and_custom_pattern(
    tmp_path: Path,
    input_pdf: Path,
) -> None:
    output_pdf = tmp_path / "nested" / "output.pdf"
    pattern_file = tmp_path / "pattern.json"
    pattern_file.write_text(
        json.dumps({"points": 5, "extra_lines": 3, "polygons": 2}),
        encoding="utf-8",
    )

    with patch("geomarc.cli.pdf_cli.apply_watermark") as apply:
        result = CliRunner().invoke(
            pdf,
            [
                str(input_pdf),
                str(output_pdf),
                "--interval", "2",
                "--complexity", "HIGH",
                "--style", "minimal",
                "--line-width", "1.5",
                "--opacity", "125",
                "--seed", "42",
                "--count", "4",
                "--colors", "#00FF00;#0000FF",
                "--protect", "1,2,3,4",
                "--protect", "5,6,7,8",
                "--pattern-file", str(pattern_file),
            ],
        )

    assert result.exit_code == 0, result.output
    apply.assert_called_once_with(
        input_path=input_pdf,
        output_path=output_pdf,
        complexity="high",
        style="minimal",
        line_width=1.5,
        opacity=125,
        seed=42,
        count=4,
        interval=2,
        protect=("1,2,3,4", "5,6,7,8"),
        custom_points=5,
        custom_extra_lines=3,
        custom_polygons=2,
        colors=[(0, 255, 0), (0, 0, 255)],
    )
    assert "Watermark applied" in result.output


def test_pdf_command_accepts_single_color(
    tmp_path: Path,
    input_pdf: Path,
) -> None:
    with patch("geomarc.cli.pdf_cli.apply_watermark") as apply:
        result = CliRunner().invoke(
            pdf,
            [
                str(input_pdf),
                str(tmp_path / "output.pdf"),
                "--color",
                "#FF5733",
            ],
        )

    assert result.exit_code == 0, result.output
    assert apply.call_args.kwargs["colors"] == [(255, 87, 51)]


def test_pdf_command_rejects_same_input_and_output_path(input_pdf: Path) -> None:
    with patch("geomarc.cli.pdf_cli.apply_watermark") as apply:
        result = CliRunner().invoke(pdf, [str(input_pdf), str(input_pdf)])

    assert result.exit_code == 2
    assert "Input and output files must be different." in result.output
    apply.assert_not_called()


def test_pdf_command_rejects_zero_interval(
    tmp_path: Path,
    input_pdf: Path,
) -> None:
    with patch("geomarc.cli.pdf_cli.apply_watermark") as apply:
        result = CliRunner().invoke(
            pdf,
            [str(input_pdf), str(tmp_path / "output.pdf"), "--interval", "0"],
        )

    assert result.exit_code == 2
    assert "Invalid value for '--interval' / '-i'" in result.output
    apply.assert_not_called()


@pytest.mark.parametrize(
    ("error", "message"),
    [
        (ValueError("Invalid PDF"), "Error: Invalid PDF"),
        (FileNotFoundError("missing input"), "Error: missing input"),
    ],
)
def test_pdf_command_reports_watermark_errors(
    tmp_path: Path,
    input_pdf: Path,
    error: Exception,
    message: str,
) -> None:
    with patch(
        "geomarc.cli.pdf_cli.apply_watermark",
        side_effect=error,
    ):
        result = CliRunner().invoke(
            pdf,
            [str(input_pdf), str(tmp_path / "output.pdf")],
        )

    assert result.exit_code == 1
    assert message in result.output
