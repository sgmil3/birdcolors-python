"""The Palette type: a list of hex colours that knows which bird it came from."""

from __future__ import annotations

import html
from collections.abc import Iterable
from typing import TYPE_CHECKING, Any, SupportsIndex, overload

from birdcolors import _color

if TYPE_CHECKING:  # pragma: no cover
    from matplotlib.colors import Colormap


class Palette(list):
    """A list of ``#RRGGBB`` strings, plus the bird it came from.

    Because it is a plain ``list`` of hex strings, a ``Palette`` can be passed to
    anything that takes a list of colours: matplotlib, plotly, seaborn, bokeh,
    altair, and so on. Its methods return new palettes; they never change it.

    Attributes:
        name: The palette's key, for example ``"scarlet_macaw"``.
        display_name: The bird's common name, for example ``"Scarlet Macaw"``.
        source: ``"birdcolors"``, ``"feathers"`` or ``None`` for a custom palette.
        recommended: ``"continuous"``, ``"discrete"``, ``"diverging"`` or ``None``.
        scientific_name: The bird's scientific name, where the source gives one.
    """

    name: str | None
    display_name: str | None
    source: str | None
    recommended: str | None
    scientific_name: str | None

    def __init__(
        self,
        colors: Iterable[str] = (),
        *,
        name: str | None = None,
        display_name: str | None = None,
        source: str | None = None,
        recommended: str | None = None,
        scientific_name: str | None = None,
    ) -> None:
        super().__init__(_color.normalize_hex(c) for c in colors)
        self.name = name
        self.display_name = display_name
        self.source = source
        self.recommended = recommended
        self.scientific_name = scientific_name

    # -- derived palettes ---------------------------------------------------------

    def _derive(self, colors: Iterable[str]) -> Palette:
        return Palette(
            colors,
            name=self.name,
            display_name=self.display_name,
            source=self.source,
            recommended=self.recommended,
            scientific_name=self.scientific_name,
        )

    @overload
    def __getitem__(self, index: SupportsIndex) -> str: ...
    @overload
    def __getitem__(self, index: slice) -> Palette: ...
    def __getitem__(self, index: Any) -> Any:
        result = super().__getitem__(index)
        return self._derive(result) if isinstance(index, slice) else result

    def reversed(self) -> Palette:
        """The palette in reverse order."""
        return self._derive(self[::-1])

    def select(self, *indices: int) -> Palette:
        """Pick colours by position (0-based), in the order given.

        ``pal.select(1, 6)`` is the Python form of ``get_pal(...)[c(2, 7)]`` in R.
        """
        if len(indices) == 1 and isinstance(indices[0], (list, tuple)):
            indices = tuple(indices[0])
        return self._derive(list.__getitem__(self, i) for i in indices)

    def expand(self, n: int) -> Palette:
        """Interpolate to ``n`` colours along the palette, in CIE Lab.

        Use it to turn a palette into a smooth sequential or diverging ramp, or to get
        more colours than the bird has. Same as ``expand_palette = n`` in birdcolors.
        """
        return self._derive(_color.interpolate(self, n))

    # -- conversions --------------------------------------------------------------

    @property
    def hex(self) -> list[str]:
        """The colours as a plain ``list`` of ``#RRGGBB`` strings."""
        return list(self)

    @property
    def rgb(self) -> list[tuple[float, float, float]]:
        """The colours as ``(r, g, b)`` tuples with channels from 0 to 1 (matplotlib style)."""
        return [_color.hex_to_rgb(c) for c in self]

    @property
    def rgb255(self) -> list[tuple[int, int, int]]:
        """The colours as ``(r, g, b)`` tuples with channels from 0 to 255."""
        return [tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)) for c in self]  # type: ignore[misc]

    def contrast(self, background: str = "#FFFFFF") -> list[float]:
        """WCAG 2.1 contrast ratio of each colour against ``background``.

        Chart marks need at least 3:1 against what they sit on (WCAG 2.1 AA).
        """
        return [_color.contrast_ratio(c, background) for c in self]

    def colorscale(self, n: int | None = None) -> list[list[Any]]:
        """A plotly colorscale: ``[[0.0, '#..'], ..., [1.0, '#..']]``.

        Plotly blends between stops in RGB, so by default the palette is first expanded
        to at least 32 colours in Lab to keep the blend smooth. Pass ``n`` to choose.
        """
        cols = self.expand(n if n is not None else max(len(self), 32)) if len(self) > 1 else self
        if len(cols) == 1:
            return [[0.0, cols[0]], [1.0, cols[0]]]
        last = len(cols) - 1
        return [[i / last, c] for i, c in enumerate(cols)]

    def to_cmap(self, kind: str = "continuous", name: str | None = None, n: int = 256) -> Colormap:
        """A matplotlib colormap. Needs matplotlib installed.

        Args:
            kind: ``"continuous"`` for a smooth ramp of ``n`` Lab-interpolated colours,
                or ``"discrete"`` for one band per colour.
            name: Colormap name. Defaults to ``"bc.<palette name>"``.
            n: Number of colours in a continuous map.
        """
        from matplotlib.colors import ListedColormap

        cmap_name = name or f"bc.{self.name or 'custom'}"
        if kind == "continuous":
            return ListedColormap(self.expand(n).hex, name=cmap_name)
        if kind == "discrete":
            return ListedColormap(self.hex, name=cmap_name)
        raise ValueError("kind must be 'continuous' or 'discrete'")

    # -- display ------------------------------------------------------------------

    def __repr__(self) -> str:
        if self.name:
            return f"Palette({self.name!r}, {list.__repr__(self)})"
        return f"Palette({list.__repr__(self)})"

    def _repr_html_(self) -> str:
        """Colour swatches, for Jupyter and other rich displays."""
        title = html.escape(self.display_name or self.name or "Palette")
        cells = "".join(
            f'<div title="{c}" style="flex:1;min-width:14px;height:36px;background:{c}"></div>'
            for c in self
        )
        labels = "".join(
            f'<div style="flex:1;min-width:14px;text-align:center">{c}</div>'
            for c in self
        ) if len(self) <= 12 else ""
        return (
            '<div style="font-family:sans-serif;font-size:12px;max-width:640px">'
            f"<div><strong>{title}</strong> ({len(self)} colours)</div>"
            f'<div style="display:flex;gap:2px;margin:4px 0">{cells}</div>'
            f'<div style="display:flex;gap:2px;font-family:monospace;font-size:10px">{labels}</div>'
            "</div>"
        )
