import pytest

from geomarc.generator.placement import Placement
from geomarc.generator.placement.bounds import (
    bounding_box,
    expanded_bounding_box,
    rotated_bounds,
)


def test_rotated_bounds_swaps_dimensions_at_ninety_degrees() -> None:
    assert rotated_bounds(10, 20, 90) == pytest.approx((20, 10))


def test_bounding_box_includes_rotation() -> None:
    placement = Placement(
        x=5,
        y=10,
        width=10,
        height=20,
        rotation=90,
    )

    assert bounding_box(placement) == pytest.approx((5, 10, 25, 20))


def test_expanded_bounding_box_adds_spacing_on_every_side() -> None:
    placement = Placement(
        x=10,
        y=20,
        width=30,
        height=40,
        rotation=0,
    )

    assert expanded_bounding_box(placement, 5) == (5, 15, 45, 65)
