import pytest

from geomarc.utils.colors import (
    color_to_pdf,
    parse_color,
    parse_colors,
    resolve_color_for_index,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("#abc", (170, 187, 204)),
        ("A1B2C3", (161, 178, 195)),
        ("12, 34, 56", (12, 34, 56)),
    ],
)
def test_parse_color_accepts_hex_and_rgb(
    value: str,
    expected: tuple[int, int, int],
) -> None:
    assert parse_color(value) == expected


def test_parse_color_defaults_and_random() -> None:
    assert parse_color(None) == (255, 255, 255)
    assert parse_color("  ") == (255, 255, 255)
    assert parse_color("RANDOM") == "random"


@pytest.mark.parametrize(
    ("value", "message"),
    [
        ("#12", "Invalid color"),
        ("1,2", "exactly 3 values"),
        ("1,2,256", "Blue color value must be between 0 and 255"),
        ("1,x,3", "Green color value must be an integer"),
    ],
)
def test_parse_color_rejects_invalid_values(value: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        parse_color(value)


def test_parse_colors_accepts_palette_and_random() -> None:
    assert parse_colors("#FF0000;0,128,255") == [
        (255, 0, 0),
        (0, 128, 255),
    ]
    assert parse_colors("random") == "random"


@pytest.mark.parametrize(
    ("value", "message"),
    [
        (" ; ", "Color palette cannot be empty"),
        ("#FF0000;random", "'random' cannot be mixed"),
    ],
)
def test_parse_colors_rejects_invalid_palette(value: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        parse_colors(value)


def test_resolve_color_for_index_cycles_palette_and_seeds_random() -> None:
    palette = [(1, 2, 3), (4, 5, 6)]
    assert resolve_color_for_index(palette, 2, seed=7) == palette[0]
    assert resolve_color_for_index("random", 1, seed=7) == resolve_color_for_index(
        "random",
        1,
        seed=7,
    )
    assert resolve_color_for_index("random", 1, seed=7) != resolve_color_for_index(
        "random",
        2,
        seed=7,
    )


def test_color_to_pdf_normalizes_rgb_channels() -> None:
    assert color_to_pdf((0, 128, 255)) == pytest.approx(
        (0, 128 / 255, 1)
    )
