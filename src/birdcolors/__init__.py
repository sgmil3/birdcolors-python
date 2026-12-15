"""Colour palettes from the plumage of the world's birds, for any Python plotting library.

Palettes come from two R packages, brought together here:

- birdcolors by Ben Tonelli and Casey Youngflesh (birds of the world).
- feathers by Shandiya Balasubramaniam (Australian birds).

Quick start:
    >>> import birdcolors as bc
    >>> bc.palette("Scarlet Macaw")              # a list of hex colours
    >>> bc.palette("bluethroat", expand=50)       # a smooth 50-colour ramp
    >>> bc.palettes(kind="diverging")             # names, filtered
    >>> bc.search("hummingbird")

A palette is a plain list of ``#RRGGBB`` strings, so it works directly with matplotlib,
plotly, seaborn, bokeh, altair and others. ``birdcolors.mpl`` and ``birdcolors.plotly``
add colormaps, colour cycles and templates.
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _version

from birdcolors._color import contrast_ratio, interpolate
from birdcolors._palette import Palette
from birdcolors._registry import (
    KINDS,
    SOURCES,
    UnknownPaletteError,
    info,
    palette,
    palettes,
    recommended,
    search,
)

try:
    __version__ = _version("birdcolors")
except PackageNotFoundError:  # pragma: no cover - running from a source tree
    __version__ = "0.0.0"


def bird_colors(
    palette_name: str = "Scarlet Macaw",
    ncols: int | None = None,
    reverse: bool = False,
    expand_palette: int | bool = False,
) -> Palette:
    """``bird_colors()`` from the birdcolors R package, with the same arguments.

    Prefer :func:`palette` in new code.
    """
    expand = expand_palette if (isinstance(expand_palette, int) and not isinstance(expand_palette, bool)) else None
    return palette(palette_name, ncols, reverse=reverse, expand=expand)


def get_pal(palette_name: str) -> Palette:
    """``get_pal()`` from the feathers R package. Prefer :func:`palette` in new code."""
    return palette(palette_name)


__all__ = [
    "KINDS",
    "SOURCES",
    "Palette",
    "UnknownPaletteError",
    "__version__",
    "bird_colors",
    "contrast_ratio",
    "get_pal",
    "info",
    "interpolate",
    "palette",
    "palettes",
    "recommended",
    "search",
]
