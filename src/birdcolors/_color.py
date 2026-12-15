"""Colour conversion and interpolation, in pure Python.

Interpolation happens in CIE Lab (D65 white), the same space birdcolors uses through
R's ``colorRampPalette(space = "Lab")``. Lab is close to perceptually uniform, so a
ramp between two colours changes lightness evenly instead of dipping through grey.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence

RGB = tuple[float, float, float]

_HEX = re.compile(r"^#?([0-9a-fA-F]{6})$")
_HEX3 = re.compile(r"^#?([0-9a-fA-F]{3})$")

# sRGB (D65) linear RGB -> XYZ
_M = (
    (0.4124564, 0.3575761, 0.1804375),
    (0.2126729, 0.7151522, 0.0721750),
    (0.0193339, 0.1191920, 0.9503041),
)
_WHITE = (0.95047, 1.0, 1.08883)  # D65
_EPS = (6 / 29) ** 3
_KAPPA = 3 * (6 / 29) ** 2


def _inverse3(m: Sequence[Sequence[float]]) -> tuple[tuple[float, ...], ...]:
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    return (
        ((e * i - f * h) / det, (c * h - b * i) / det, (b * f - c * e) / det),
        ((f * g - d * i) / det, (a * i - c * g) / det, (c * d - a * f) / det),
        ((d * h - e * g) / det, (b * g - a * h) / det, (a * e - b * d) / det),
    )


_M_INV = _inverse3(_M)


def normalize_hex(color: str) -> str:
    """Return ``color`` as upper-case ``#RRGGBB``. Accepts ``RRGGBB``, ``#RGB`` and ``RGB``."""
    s = color.strip()
    m = _HEX.match(s)
    if m:
        return "#" + m.group(1).upper()
    m = _HEX3.match(s)
    if m:
        return "#" + "".join(ch * 2 for ch in m.group(1)).upper()
    raise ValueError(f"not a hex colour: {color!r}")


def hex_to_rgb(color: str) -> RGB:
    """``'#FF8000'`` -> ``(1.0, 0.502, 0.0)``, channels in 0-1."""
    h = normalize_hex(color)
    return tuple(int(h[i : i + 2], 16) / 255 for i in (1, 3, 5))  # type: ignore[return-value]


def rgb_to_hex(rgb: Iterable[float]) -> str:
    """``(1.0, 0.5, 0.0)`` -> ``'#FF8000'``. Channels in 0-1 are clipped and rounded."""
    out = []
    for v in rgb:
        v = min(1.0, max(0.0, float(v)))
        out.append(int(v * 255 + 0.5))
    if len(out) != 3:
        raise ValueError("expected three channels")
    return "#{:02X}{:02X}{:02X}".format(*out)


def _to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _from_linear(c: float) -> float:
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def _f(t: float) -> float:
    return t ** (1 / 3) if t > _EPS else t / _KAPPA + 4 / 29


def _f_inv(t: float) -> float:
    return t**3 if t > 6 / 29 else _KAPPA * (t - 4 / 29)


def rgb_to_lab(rgb: RGB) -> RGB:
    """sRGB (0-1) -> CIE Lab (D65)."""
    lin = [_to_linear(c) for c in rgb]
    x, y, z = (sum(m * c for m, c in zip(row, lin)) for row in _M)
    fx, fy, fz = _f(x / _WHITE[0]), _f(y / _WHITE[1]), _f(z / _WHITE[2])
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def lab_to_rgb(lab: RGB) -> RGB:
    """CIE Lab (D65) -> sRGB (0-1), clipped into gamut."""
    L, a, b = lab
    fy = (L + 16) / 116
    xyz = (
        _WHITE[0] * _f_inv(fy + a / 500),
        _WHITE[1] * _f_inv(fy),
        _WHITE[2] * _f_inv(fy - b / 200),
    )
    lin = (sum(m * c for m, c in zip(row, xyz)) for row in _M_INV)
    return tuple(min(1.0, max(0.0, _from_linear(min(1.0, max(0.0, c))))) for c in lin)  # type: ignore[return-value]


def interpolate(colors: Sequence[str], n: int) -> list[str]:
    """Spread ``n`` colours evenly along a ramp through ``colors``, interpolating in Lab.

    Matches R's ``colorRampPalette(colors, space = "Lab")(n)``: the input colours sit at
    equal spacing along the ramp, and the first and last outputs are the first and last
    inputs.
    """
    if n < 0:
        raise ValueError("n must be zero or more")
    hexes = [normalize_hex(c) for c in colors]
    if not hexes:
        raise ValueError("need at least one colour to interpolate")
    if n == 0:
        return []
    if len(hexes) == 1:
        return [hexes[0]] * n
    if n == 1:
        return [hexes[0]]

    labs = [rgb_to_lab(hex_to_rgb(h)) for h in hexes]
    segments = len(hexes) - 1
    out = []
    for i in range(n):
        pos = i * segments / (n - 1)
        k = min(int(pos), segments - 1)
        t = pos - k
        if t == 0:
            out.append(hexes[k])
            continue
        if t == 1:
            out.append(hexes[k + 1])
            continue
        lab = tuple(p + (q - p) * t for p, q in zip(labs[k], labs[k + 1]))
        out.append(rgb_to_hex(lab_to_rgb(lab)))  # type: ignore[arg-type]
    return out


def relative_luminance(color: str) -> float:
    """WCAG 2.1 relative luminance of a colour, 0 (black) to 1 (white)."""
    r, g, b = (_to_linear(c) for c in hex_to_rgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a: str, b: str) -> float:
    """WCAG 2.1 contrast ratio between two colours, 1 to 21.

    WCAG AA asks for 3:1 for chart marks and large text against their background,
    and 4.5:1 for body text.
    """
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)
