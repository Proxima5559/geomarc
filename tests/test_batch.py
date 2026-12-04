from pathlib import Path
from unittest.mock import patch

import pytest

from geomarc.image.watermark import apply_watermark_batch


def test_apply_watermark_batch_records_success_and_failure(
    tmp_path: Path,
) -> None:
    first = tmp_path / "first.png"
    second = tmp_path / "second.png"
    output_dir = tmp_path / "output"

    with patch(
        "geomarc.image.watermark.apply_watermark",
        side_effect=[None, ValueError("invalid image")],
    ) as apply:
        results = apply_watermark_batch([first, second], output_dir, seed=10)

    assert [result.success for result in results] == [True, False]
    assert results[1].error == "invalid image"
    assert results[0].output_path == output_dir / first.name
    assert apply.call_count == 2


def test_apply_watermark_batch_rejects_duplicate_filenames(
    tmp_path: Path,
) -> None:
    first = tmp_path / "one" / "same.png"
    second = tmp_path / "two" / "same.png"
    output_dir = tmp_path / "output"

    with pytest.raises(ValueError, match="duplicate names"):
        apply_watermark_batch([first, second], output_dir)

    assert not output_dir.exists()


def test_apply_watermark_batch_marks_same_input_output_as_failed(
    tmp_path: Path,
) -> None:
    output_dir = tmp_path / "output"
    input_path = output_dir / "same.png"

    with patch("geomarc.image.watermark.apply_watermark") as apply:
        results = apply_watermark_batch([input_path], output_dir)

    assert len(results) == 1
    assert not results[0].success
    assert "same as input path" in results[0].error
    apply.assert_not_called()


def test_apply_watermark_batch_uses_preview_processor_when_inspecting(
    tmp_path: Path,
) -> None:
    input_path = tmp_path / "input.png"

    with (
        patch("geomarc.image.watermark.apply_watermark") as apply,
        patch("geomarc.image.watermark.preview_watermark") as preview,
    ):
        results = apply_watermark_batch(
            [input_path],
            tmp_path / "output",
            inspect=True,
        )

    assert results[0].success
    preview.assert_called_once()
    apply.assert_not_called()
