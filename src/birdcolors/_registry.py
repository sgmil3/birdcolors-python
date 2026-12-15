"""Looking palettes up by name, listing them and searching them."""

from __future__ import annotations

import difflib
import re
import unicodedata
from dataclasses import dataclass

from birdcolors._data import PALETTE_ROWS
from birdcolors._palette import Palette

SOURCES = ("birdcolors", "feathers")
KINDS = ("continuous", "discrete", "diverging")
_KIND_ALIASES = {"divergent": "diverging", "sequential": "continuous", "qualitative": "discrete"}


class UnknownPaletteError(ValueError):
    """Raised when no palette matches the name asked for."""


@dataclass(frozen=True)
class _Entry:
    key: str
    display_name: str
    scientific_name: str | None
    source: str
    upstream_name: str
    recommended: str | None
    colors: tuple[str, ...]


def _compact(name: str) -> str:
    """Fold a name to letters and digits only, so every spelling of it matches."""
    s = unicodedata.normalize("NFKD", name)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^0-9a-z]", "", s.lower())


_ENTRIES: dict[str, _Entry] = {row[0]: _Entry(*row) for row in PALETTE_ROWS}
_INDEX: dict[str, str] = {}
for _e in _ENTRIES.values():
    for _alias in (_e.key, _e.display_name, _e.upstream_name):
        _INDEX.setdefault(_compact(_alias), _e.key)


def _resolve(name: str) -> _Entry:
    if not isinstance(name, str):
        raise TypeError(f"palette name must be a string, not {type(name).__name__}")
    key = _INDEX.get(_compact(name))
    if key is None:
        close = difflib.get_close_matches(_compact(name), list(_INDEX), n=3, cutoff=0.6)
        hint = ""
        if close:
            names = sorted({_INDEX[c] for c in close})
            hint = " Did you mean: " + ", ".join(names) + "?"
        raise UnknownPaletteError(
            f"No palette called {name!r}.{hint} See birdcolors.palettes() for every name."
        )
    return _ENTRIES[key]


def _normalize_kind(kind: str) -> str:
    k = _KIND_ALIASES.get(kind.lower(), kind.lower())
    if k not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)} (got {kind!r})")
    return k


def palette(
    name: str,
    n: int | None = None,
    *,
    reverse: bool = False,
    expand: int | None = None,
) -> Palette:
    """Get a bird's palette.

    Steps happen in the same order as ``bird_colors()`` in birdcolors: take the first
    ``n`` colours, then reverse, then expand.

    Args:
        name: The bird, in any spelling: ``"Scarlet Macaw"``, ``"scarlet_macaw"``,
            ``"Scarlet_Macaw"``, ``"Cassin's Finch"``. The feathers names
            (``"bee_eater"``, ``"oriole"``) work too.
        n: Keep only the first ``n`` colours. Defaults to all of them.
        reverse: Reverse the order.
        expand: Interpolate the result to this many colours (in CIE Lab), for a smooth
            ramp or more colours than the bird has.

    Returns:
        A :class:`Palette`, which is a ``list`` of ``#RRGGBB`` strings.

    Example:
        >>> palette("Scarlet Macaw", 3)
        Palette('scarlet_macaw', ['#FF3D3F', '#3870C5', '#E0AD04'])
    """
    e = _resolve(name)
    pal = Palette(
        e.colors,
        name=e.key,
        display_name=e.display_name,
        source=e.source,
        recommended=e.recommended,
        scientific_name=e.scientific_name,
    )
    if n is not None:
        if n < 1:
            raise ValueError("n must be at least 1")
        if n > len(pal):
            raise ValueError(
                f"{e.display_name} has only {len(pal)} colours, not {n}. "
                f"Ask for fewer, choose another bird, or pass expand={n} to interpolate."
            )
        pal = pal[:n]
    if reverse:
        pal = pal.reversed()
    if expand is not None:
        pal = pal.expand(expand)
    return pal


def palettes(
    source: str | None = None,
    kind: str | None = None,
    min_colors: int | None = None,
) -> list[str]:
    """List palette names, optionally filtered.

    Args:
        source: ``"birdcolors"`` or ``"feathers"``.
        kind: Only palettes recommended for ``"continuous"``, ``"discrete"`` or
            ``"diverging"`` use (``"divergent"`` is accepted too).
        min_colors: Only palettes with at least this many colours.
    """
    if source is not None and source not in SOURCES:
        raise ValueError(f"source must be one of {', '.join(SOURCES)} (got {source!r})")
    k = _normalize_kind(kind) if kind is not None else None
    return [
        e.key
        for e in _ENTRIES.values()
        if (source is None or e.source == source)
        and (k is None or e.recommended == k)
        and (min_colors is None or len(e.colors) >= min_colors)
    ]


def recommended(kind: str | None = None) -> dict[str, list[str]] | list[str]:
    """The palettes birdcolors recommends as attractive and colour-blind friendly.

    With no ``kind``, returns ``{"continuous": [...], "discrete": [...], "diverging": [...]}``.
    With a ``kind``, returns that list.
    """
    if kind is not None:
        return palettes(kind=kind)
    return {k: palettes(kind=k) for k in KINDS}


def search(text: str) -> list[str]:
    """Names of palettes whose bird's name contains ``text`` (any case or spelling).

    >>> search("penguin")
    ['adelie_penguin', 'emperor_penguin', 'king_penguin']
    """
    needle = _compact(text)
    return [
        e.key
        for e in _ENTRIES.values()
        if needle in _compact(e.display_name)
        or needle in _compact(e.upstream_name)
        or (e.scientific_name and needle in _compact(e.scientific_name))
    ]


def info(name: str) -> dict[str, object]:
    """Everything known about one palette, as a dict."""
    e = _resolve(name)
    return {
        "name": e.key,
        "display_name": e.display_name,
        "scientific_name": e.scientific_name,
        "source": e.source,
        "upstream_name": e.upstream_name,
        "recommended": e.recommended,
        "n_colors": len(e.colors),
        "colors": palette(e.key).hex,
    }
