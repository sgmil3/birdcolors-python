"""matplotlib helpers. Needs matplotlib: ``pip install "birdcolors[matplotlib]"``.

Example:
    >>> import birdcolors.mpl
    >>> birdcolors.mpl.register()           # every palette as a colormap
    >>> plt.imshow(data, cmap="bc.bluethroat")
    >>> birdcolors.mpl.set_cycle("scarlet_macaw")   # default line and bar colours
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING

from birdcolors._registry import palette, palettes, recommended

if TYPE_CHECKING:  # pragma: no cover
    from matplotlib.figure import Figure

PREFIX = "bc."


def register(prefix: str = PREFIX) -> list[str]:
    """Register every palette with matplotlib as a continuous colormap.

    Each palette is registered as ``"<prefix><name>"`` and, reversed, as
    ``"<prefix><name>_r"``, so ``cmap="bc.bluethroat"`` works anywhere matplotlib (or
    seaborn, or pandas plotting) takes a colormap name. Safe to call more than once.

    Returns:
        The names registered.
    """
    import matplotlib

    names = []
    for key in palettes():
        pal = palette(key)
        for suffix, p in (("", pal), ("_r", pal.reversed())):
            cmap_name = f"{prefix}{key}{suffix}"
            if cmap_name not in matplotlib.colormaps:
                matplotlib.colormaps.register(p.to_cmap("continuous", name=cmap_name), name=cmap_name)
            names.append(cmap_name)
    return names


def cmap(name: str, kind: str = "continuous", *, reverse: bool = False, n: int = 256):
    """One palette as a matplotlib colormap, without registering it.

    Args:
        name: The bird.
        kind: ``"continuous"`` (smooth Lab ramp) or ``"discrete"`` (one band per colour).
        reverse: Reverse the palette first.
        n: Number of colours in a continuous map.
    """
    pal = palette(name, reverse=reverse)
    suffix = "_r" if reverse else ""
    return pal.to_cmap(kind, name=f"{PREFIX}{pal.name}{suffix}", n=n)


def set_cycle(name: str, n: int | None = None, *, reverse: bool = False) -> None:
    """Make a palette matplotlib's default colour cycle (lines, bars, scatter series).

    Sets ``rcParams["axes.prop_cycle"]``, so it applies to axes created afterwards.
    """
    import matplotlib as mpl
    from cycler import cycler

    mpl.rcParams["axes.prop_cycle"] = cycler(color=palette(name, n, reverse=reverse).hex)


def show(names: Iterable[str] | str | None = None, ncols: int = 3) -> Figure:
    """Draw palettes as labelled swatches and return the figure.

    Args:
        names: Palette names, ``"recommended"``, ``"birdcolors"``, ``"feathers"``, or
            ``None`` for every palette.
        ncols: Number of columns in the grid.
    """
    import matplotlib.pyplot as plt

    if names is None:
        keys = palettes()
    elif names == "recommended":
        rec = recommended()
        keys = [k for group in rec.values() for k in group]  # type: ignore[union-attr]
    elif names in ("birdcolors", "feathers"):
        keys = palettes(source=names)  # type: ignore[arg-type]
    elif isinstance(names, str):
        keys = [names]
    else:
        keys = list(names)

    pals = [palette(k) for k in keys]
    nrows = max(1, -(-len(pals) // ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(3.2 * ncols, 0.75 * nrows), squeeze=False)
    for ax in axes.flat:
        ax.set_axis_off()
    for ax, pal in zip(axes.flat, pals):
        for i, c in enumerate(pal):
            ax.add_patch(plt.Rectangle((i, 0), 0.94, 1, color=c))
        ax.set_xlim(0, len(pal))
        ax.set_ylim(0, 1)
        ax.set_title(pal.display_name, fontsize=9, loc="left")
    fig.tight_layout()
    return fig
