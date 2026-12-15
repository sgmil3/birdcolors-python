import pytest

import birdcolors as bc
from birdcolors import _color


def test_hex_round_trips_through_lab_for_every_palette_colour():
    for key in bc.palettes():
        for c in bc.palette(key):
            assert _color.rgb_to_hex(_color.lab_to_rgb(_color.rgb_to_lab(_color.hex_to_rgb(c)))) == c


def test_lab_reference_values():
    L, a, b = _color.rgb_to_lab((1.0, 1.0, 1.0))
    assert (L, a, b) == pytest.approx((100, 0, 0), abs=1e-3)
    L, a, b = _color.rgb_to_lab(_color.hex_to_rgb("#FF0000"))
    assert (L, a, b) == pytest.approx((53.24, 80.09, 67.20), abs=0.05)


def test_interpolation_runs_in_lab_not_rgb():
    # Lab midpoint of black and white has L = 50, which is #777777 (RGB would give #808080)
    assert bc.interpolate(["#000000", "#FFFFFF"], 3) == ["#000000", "#777777", "#FFFFFF"]


def test_interpolation_keeps_the_input_colours_on_the_ramp():
    cols = ["#1C4070", "#E0D5D6", "#6A3816"]
    out = bc.interpolate(cols, 5)
    assert out[0] == cols[0] and out[2] == cols[1] and out[4] == cols[2]


@pytest.mark.parametrize("n, expected", [(0, 0), (1, 1), (2, 2), (300, 300)])
def test_interpolation_length(n, expected):
    assert len(bc.interpolate(["#000000", "#FFFFFF"], n)) == expected


def test_interpolation_edge_cases():
    assert bc.interpolate(["#123456"], 3) == ["#123456"] * 3
    with pytest.raises(ValueError):
        bc.interpolate([], 3)
    with pytest.raises(ValueError):
        bc.interpolate(["#000000"], -1)


def test_bad_hex_is_rejected():
    with pytest.raises(ValueError):
        _color.normalize_hex("red")
    with pytest.raises(ValueError):
        bc.Palette(["#12345"])
