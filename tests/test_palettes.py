import doctest
import re

import pytest

import birdcolors as bc
from birdcolors import _registry
from birdcolors._data import PALETTE_ROWS

HEX = re.compile(r"^#[0-9A-F]{6}$")


# -- data -------------------------------------------------------------------------


def test_every_palette_is_present():
    assert len(bc.palettes()) == 66
    assert len(bc.palettes(source="birdcolors")) == 54
    assert len(bc.palettes(source="feathers")) == 12


def test_colours_are_valid_hex():
    for key in bc.palettes():
        pal = bc.palette(key)
        assert 2 <= len(pal) <= 11, key
        assert all(HEX.match(c) for c in pal), key


def test_no_two_palettes_share_a_lookup_name():
    seen = {}
    for row in PALETTE_ROWS:
        key, display, _sci, _src, upstream = row[:5]
        for alias in {key, display, upstream}:
            c = _registry._compact(alias)
            assert seen.setdefault(c, key) == key, f"{alias!r} is ambiguous"


def test_known_values_match_upstream():
    # spot checks against the R sources
    assert bc.palette("Scarlet Macaw") == [
        "#FF3D3F", "#3870C5", "#E0AD04", "#262A31", "#B8CBDE", "#33794A", "#273C93",
    ]
    # feathers writes lower case; we normalise to upper case
    assert bc.palette("galah") == ["#FFD2CF", "#E9A7BB", "#D05478", "#AAB9CC", "#8390A2", "#4C5766"]
    assert bc.palette("spotted_pardalote")[0] == "#FECA00"


# -- lookup -----------------------------------------------------------------------


@pytest.mark.parametrize(
    "spelling",
    ["Cassin's Finch", "Cassin_s_Finch", "cassins_finch", "CASSINS FINCH", "cassins-finch"],
)
def test_names_match_in_any_spelling(spelling):
    assert bc.palette(spelling).name == "cassins_finch"


def test_feathers_short_names_still_work():
    assert bc.palette("bee_eater").name == "rainbow_bee_eater"
    assert bc.palette("oriole").name == "olive_backed_oriole"
    assert bc.palette("cassowary").display_name == "Southern Cassowary"


def test_accented_names_match():
    assert bc.palette("Adélie Penguin").name == "adelie_penguin"


def test_unknown_name_suggests_close_matches():
    with pytest.raises(bc.UnknownPaletteError, match="scarlet_macaw"):
        bc.palette("scarlet macow")
    with pytest.raises(ValueError):  # UnknownPaletteError is a ValueError
        bc.palette("not a bird at all")


def test_metadata():
    pal = bc.palette("cassowary")
    assert pal.source == "feathers"
    assert pal.scientific_name == "Casuarius casuarius"
    assert bc.palette("bluethroat").recommended == "diverging"
    assert bc.info("galah")["n_colors"] == 6


def test_search():
    assert bc.search("penguin") == ["adelie_penguin", "emperor_penguin", "king_penguin"]
    assert "rainbow_bee_eater" in bc.search("Merops")  # scientific name
    assert bc.search("zzz") == []


def test_recommended_matches_birdcolors():
    rec = bc.recommended()
    assert rec == {
        "continuous": ["cassins_finch", "ultramarine_lorikeet", "hildebrandts_starling"],
        "discrete": ["lilac_breasted_roller", "european_goldfinch", "scarlet_macaw"],
        "diverging": ["costas_hummingbird", "lovely_sunbird", "bluethroat"],
    }
    assert bc.palettes(kind="divergent") == rec["diverging"]


def test_filters():
    assert all(len(bc.palette(k)) >= 8 for k in bc.palettes(min_colors=8))
    with pytest.raises(ValueError):
        bc.palettes(source="nope")
    with pytest.raises(ValueError):
        bc.palettes(kind="nope")


# -- palette options --------------------------------------------------------------


def test_n_reverse_expand_follow_r_order():
    # R: take first n, then reverse, then expand
    assert bc.palette("Scarlet Macaw", 3) == ["#FF3D3F", "#3870C5", "#E0AD04"]
    assert bc.palette("Scarlet Macaw", 3, reverse=True) == ["#E0AD04", "#3870C5", "#FF3D3F"]
    ramp = bc.palette("Scarlet Macaw", 3, reverse=True, expand=9)
    assert len(ramp) == 9
    assert ramp[0] == "#E0AD04" and ramp[4] == "#3870C5" and ramp[-1] == "#FF3D3F"


def test_too_many_colours_points_to_expand():
    with pytest.raises(ValueError, match="expand=5"):
        bc.palette("Scarlet Tanager", 5)
    assert len(bc.palette("Scarlet Tanager", expand=5)) == 5


def test_r_compatible_aliases():
    assert bc.bird_colors() == bc.palette("Scarlet Macaw")
    assert bc.bird_colors("Bluethroat", 4, reverse=True, expand_palette=15) == bc.palette(
        "Bluethroat", 4, reverse=True, expand=15
    )
    assert bc.bird_colors("Bluethroat", expand_palette=False) == bc.palette("Bluethroat")
    assert bc.get_pal("spotted_pardalote") == bc.palette("spotted_pardalote")


# -- the Palette type -------------------------------------------------------------


def test_palette_is_a_list_of_hex_strings():
    pal = bc.palette("galah")
    assert isinstance(pal, list)
    assert pal.hex == list(pal) and type(pal.hex) is list


def test_slices_and_select_keep_metadata():
    pal = bc.palette("eastern_rosella")
    assert isinstance(pal[:2], bc.Palette) and pal[:2].name == "eastern_rosella"
    # the feathers README example: get_pal("eastern_rosella")[c(2, 7)]
    assert pal.select(1, 6) == ["#F4C623", "#2F7AB9"]
    assert pal.select([1, 6]) == pal.select(1, 6)
    assert len(pal.select(1, 6).expand(50)) == 50


def test_methods_do_not_change_the_palette():
    pal = bc.palette("galah")
    before = list(pal)
    pal.reversed(), pal.expand(20), pal.select(0)
    assert pal == before
    # and the registry is not affected by changing a returned palette
    pal.append("#000000")
    assert len(bc.palette("galah")) == 6


def test_conversions():
    pal = bc.Palette(["#FF0000", "00ff00", "#00F"])
    assert pal == ["#FF0000", "#00FF00", "#0000FF"]
    assert pal.rgb == [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)]
    assert pal.rgb255[2] == (0, 0, 255)


def test_colorscale():
    scale = bc.palette("bluethroat").colorscale()
    assert len(scale) == 32
    assert scale[0] == [0.0, "#1C4070"] and scale[-1] == [1.0, "#6A3816"]
    assert bc.palette("bluethroat").colorscale(n=5)[2][0] == 0.5


def test_contrast():
    assert bc.contrast_ratio("#000000", "#FFFFFF") == pytest.approx(21)
    assert bc.palette("emperor_penguin").contrast("#FFFFFF") == pytest.approx([21, 1])


def test_reprs():
    pal = bc.palette("Scarlet Tanager")
    assert repr(pal) == "Palette('scarlet_tanager', ['#34323F', '#AA2720'])"
    assert "Scarlet Tanager" in pal._repr_html_()


def test_docstring_examples():
    result = doctest.testmod(_registry)
    assert result.attempted > 0 and result.failed == 0
