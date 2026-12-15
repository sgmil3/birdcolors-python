import pytest

import birdcolors as bc


@pytest.fixture
def mpl():
    matplotlib = pytest.importorskip("matplotlib")
    matplotlib.use("Agg")
    import birdcolors.mpl

    yield birdcolors.mpl
    matplotlib.rcdefaults()


def test_register_colormaps(mpl):
    import matplotlib
    from matplotlib.colors import to_hex

    names = mpl.register()
    assert len(names) == 2 * len(bc.palettes())
    cmap = matplotlib.colormaps["bc.bluethroat"]
    assert to_hex(cmap(0.0)).upper() == "#1C4070"
    assert to_hex(cmap(1.0)).upper() == "#6A3816"
    assert to_hex(matplotlib.colormaps["bc.bluethroat_r"](0.0)).upper() == "#6A3816"
    mpl.register()  # safe to call twice


def test_discrete_cmap(mpl):
    cmap = mpl.cmap("galah", "discrete")
    assert cmap.N == 6
    with pytest.raises(ValueError):
        bc.palette("galah").to_cmap("nope")


def test_set_cycle(mpl):
    import matplotlib

    mpl.set_cycle("scarlet_macaw", 3)
    colors = matplotlib.rcParams["axes.prop_cycle"].by_key()["color"]
    assert colors == ["#FF3D3F", "#3870C5", "#E0AD04"]


def test_palette_works_as_plain_matplotlib_colours(mpl):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots()
    ax.bar(range(6), range(6), color=bc.palette("galah"))
    ax.scatter(range(6), range(6), c=range(6), cmap=bc.palette("galah").to_cmap())
    plt.close(fig)


def test_show(mpl):
    import matplotlib.pyplot as plt

    fig = mpl.show("recommended")
    assert len([ax for ax in fig.axes if ax.patches]) == 9
    plt.close(fig)


# plotly.express needs pandas when it isn't given a dataframe, so these tests use
# graph_objects, which takes the same colour values.


def test_plotly_template():
    pytest.importorskip("plotly")
    import plotly.graph_objects as go
    import plotly.io as pio

    import birdcolors.plotly as bcp

    t = bcp.template("bluethroat")
    assert list(t.layout.colorway) == bc.palette("bluethroat").hex
    assert t.layout.colorscale.diverging is not None
    assert bcp.template("galah").layout.colorscale.diverging is None

    name = bcp.register_template("galah")
    assert name == "bc.galah" and name in pio.templates
    fig = go.Figure(go.Bar(x=["a"], y=[1]), layout_template="plotly_white+bc.galah")
    assert list(fig.layout.template.layout.colorway) == bc.palette("galah").hex
    # the base template's other settings survive the merge
    assert fig.layout.template.layout.plot_bgcolor == "white"
    assert bcp.register_template("galah", reverse=True) == "bc.galah_r"


def test_palette_works_as_plain_plotly_colours():
    pytest.importorskip("plotly")
    import plotly.graph_objects as go

    import birdcolors.plotly as bcp

    fig = go.Figure(go.Heatmap(z=[[1, 2], [3, 4]], colorscale=bcp.colorscale("bluethroat")))
    assert fig.data[0].colorscale[0][1] == "#1C4070"
    fig = go.Figure(go.Bar(x=["a", "b"], y=[1, 2], marker_color=bc.palette("galah", 2)))
    assert list(fig.data[0].marker.color) == ["#FFD2CF", "#E9A7BB"]
    fig = go.Figure(layout_colorway=bc.palette("galah"))
    assert fig.layout.colorway[0] == "#FFD2CF"
