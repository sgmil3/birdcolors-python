"""plotly helpers. Needs plotly: ``pip install "birdcolors[plotly]"``.

A :class:`~birdcolors.Palette` already works anywhere plotly takes a list of colours,
for example ``px.bar(..., color_discrete_sequence=bc.palette("galah"))``. These helpers
add templates, so a palette can be the default for every figure.

Example:
    >>> import plotly.io as pio
    >>> import birdcolors.plotly
    >>> birdcolors.plotly.register_template("scarlet_macaw")
    'bc.scarlet_macaw'
    >>> pio.templates.default = "plotly_white+bc.scarlet_macaw"
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from birdcolors._registry import palette, palettes

if TYPE_CHECKING:  # pragma: no cover
    from plotly.graph_objects.layout import Template

PREFIX = "bc."


def colorscale(name: str, *, reverse: bool = False, n: int | None = None) -> list[list[object]]:
    """A palette as a plotly colorscale, for ``color_continuous_scale`` or ``colorscale``.

    Interpolated in CIE Lab first (32 stops by default), so plotly's RGB blending between
    stops stays smooth.
    """
    return palette(name, reverse=reverse).colorscale(n)


def template(name: str, *, reverse: bool = False) -> Template:
    """A plotly template that uses the palette for discrete colours and colour scales.

    Sets ``layout.colorway`` (discrete series) and the sequential colorscales. For a
    diverging palette (``palette(name).recommended == "diverging"``) it also sets the
    diverging colorscale.
    """
    import plotly.graph_objects as go

    pal = palette(name, reverse=reverse)
    scale = pal.colorscale()
    colorscales = {"sequential": scale, "sequentialminus": scale}
    if pal.recommended == "diverging":
        colorscales["diverging"] = scale
    return go.layout.Template(layout={"colorway": pal.hex, "colorscale": colorscales})


def register_template(name: str, *, reverse: bool = False, prefix: str = PREFIX) -> str:
    """Add a palette's template to ``plotly.io.templates`` and return its name.

    Combine it with a base template: ``pio.templates.default = "plotly_white+bc.galah"``.
    """
    import plotly.io as pio

    pal = palette(name)
    tname = f"{prefix}{pal.name}{'_r' if reverse else ''}"
    pio.templates[tname] = template(name, reverse=reverse)
    return tname


def register_templates(prefix: str = PREFIX) -> list[str]:
    """Register a template for every palette. Returns the names."""
    return [register_template(k, prefix=prefix) for k in palettes()]
