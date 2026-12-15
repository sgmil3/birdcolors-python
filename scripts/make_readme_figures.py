"""Draw the README's banner and example figures into docs/images/.

Usage: uv run --group docs python scripts/make_readme_figures.py

Every example figure uses its plotting library's own defaults; only the colours come
from birdcolors. Each is drawn twice, light and dark, with the library's own themes:

- matplotlib: the default style, and the built-in "dark_background" style.
- seaborn: sns.set_theme() defaults, and matplotlib's "dark_background" style
  (seaborn has no dark theme of its own).
- plotly: the default "plotly" template, and the built-in "plotly_dark" template.

The data is made up (seeded, so the figures are reproducible), and each figure says so.

plotly's image export (kaleido) needs Chrome or Edge installed. On Windows the script
points it at Edge unless BROWSER_PATH is already set.
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from matplotlib.transforms import Affine2D  # noqa: E402

import birdcolors as bc  # noqa: E402
import birdcolors.mpl  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "docs" / "images"
THEMES = ("light", "dark")
DPI = 150
NOTE = "Illustrative data."

SITES = ["Sabi", "Kruger", "Okavango", "Serengeti", "Etosha"]
YEARS = ["2024", "2025", "2026"]
TRAITS = ["Wing", "Tail", "Bill", "Tarsus", "Mass", "Crest", "Eye"]


# -- data -------------------------------------------------------------------------


@dataclass
class GalleryData:
    months: np.ndarray
    lines: dict[str, np.ndarray]
    bars: dict[str, np.ndarray]
    points: dict[str, np.ndarray]


def gallery_data() -> GalleryData:
    """Five sites: monthly sightings, nests per year, and wing/tail measurements."""
    rng = np.random.default_rng(7)
    months = np.arange(36)
    lines = {}
    for name, start in zip(SITES, [62, 48, 40, 30, 22]):
        trend = np.linspace(0, rng.uniform(-6, 22), months.size)
        walk = np.cumsum(rng.normal(0, 1.4, months.size))
        lines[name] = start + trend + walk - walk[0]
    bars = {name: rng.uniform(18, 60, len(YEARS)) + i * 3 for i, name in enumerate(SITES)}
    centres = [(2.0, 7.4), (6.3, 7.8), (4.3, 4.6), (7.5, 2.4), (1.9, 2.0)]
    points = {name: rng.normal(c, 0.62, (34, 2)) for name, c in zip(SITES, centres)}
    return GalleryData(months, lines, bars, points)


@dataclass
class BluethroatData:
    corr: np.ndarray      # TRAITS x TRAITS correlation matrix
    wing: np.ndarray      # samples for the density plot
    mass: np.ndarray
    grid_x: np.ndarray    # a kernel density estimate of (wing, mass) on a grid,
    grid_y: np.ndarray    # for matplotlib, which has no density plot of its own
    density: np.ndarray


def bluethroat_data() -> BluethroatData:
    rng = np.random.default_rng(3)
    a = rng.normal(size=(60, len(TRAITS)))
    a[:, 1] += a[:, 0] * 1.2
    a[:, 4] += a[:, 0] * 0.9 + a[:, 3] * 0.7
    a[:, 5] -= a[:, 2] * 1.1
    a[:, 6] -= a[:, 4] * 0.6
    corr = np.corrcoef(a, rowvar=False)

    # two populations of birds, so the density has two peaks
    n1, n2 = 260, 180
    wing = np.concatenate([rng.normal(78, 2.6, n1), rng.normal(85, 2.2, n2)])
    mass = np.concatenate([rng.normal(17, 1.4, n1), rng.normal(21, 1.3, n2)]) + 0.25 * (wing - wing.mean())

    # Gaussian KDE with Scott's bandwidth, the same rule seaborn uses
    data = np.vstack([wing, mass])
    cov = np.cov(data) * len(wing) ** (-2 / 6)
    inv = np.linalg.inv(cov)
    gx = np.linspace(wing.min() - 3, wing.max() + 3, 160)
    gy = np.linspace(mass.min() - 2, mass.max() + 2, 160)
    xx, yy = np.meshgrid(gx, gy)
    d = np.stack([xx.ravel(), yy.ravel()])[:, :, None] - data[:, None, :]
    expo = np.einsum("inj,ik,knj->nj", d, inv, d)
    density = np.exp(-0.5 * expo).sum(axis=1).reshape(xx.shape)
    density /= len(wing) * 2 * np.pi * np.sqrt(np.linalg.det(cov))
    return BluethroatData(corr, wing, mass, gx, gy, density)


# -- banner -----------------------------------------------------------------------


def banner() -> None:
    roller = bc.palette("lilac_breasted_roller")
    bg = roller[3]  # deep blue, #072588
    fig = plt.figure(figsize=(12.8, 3.2), facecolor=bg)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 3.2)
    ax.set_axis_off()
    ax.set_facecolor(bg)

    ax.text(0.75, 1.78, "birdcolors", fontsize=60, fontweight="bold", color="white", va="center")
    ax.text(0.8, 0.98, "Colour palettes from the plumage of the world's birds",
            fontsize=17, color=roller[0], va="center")
    ax.text(0.8, 0.55, "for matplotlib, plotly, seaborn and any Python plotting library",
            fontsize=13, color="#C9D3F5", va="center")

    # a fan of five feathers, one per colour, pivoting from a point below the frame
    pivot = (10.55, -0.55)
    angles = [34, 17, 0, -17, -34]
    for idx in [4, 1, 3, 2, 0]:  # back to front, so the fan overlaps nicely
        w, h = 0.62, 3.25
        edge = bg if idx != 3 else "#C9D3F5"
        rotate = Affine2D().rotate_deg_around(*pivot, angles[idx]) + ax.transData
        feather = FancyBboxPatch((pivot[0] - w / 2, pivot[1] + 0.15), w, h,
                                 boxstyle="round,pad=0,rounding_size=0.31",
                                 facecolor=roller[idx], edgecolor=edge, linewidth=2.2)
        feather.set_transform(rotate)
        ax.add_patch(feather)
        quill = plt.Line2D([pivot[0], pivot[0]], [pivot[1] + 0.4, pivot[1] + h - 0.15],
                           color=edge, linewidth=1.2, alpha=0.55)
        quill.set_transform(rotate)
        ax.add_line(quill)

    fig.savefig(OUT / "banner.svg", facecolor=bg)
    plt.close(fig)


# -- matplotlib and seaborn themes ------------------------------------------------


@contextmanager
def mpl_theme(theme: str) -> Iterator[None]:
    """matplotlib's own default or dark_background style, restored afterwards."""
    with plt.style.context("default" if theme == "light" else "dark_background"):
        yield


@contextmanager
def seaborn_theme(theme: str) -> Iterator[None]:
    """seaborn's set_theme() defaults, or matplotlib's dark_background style."""
    import seaborn as sns

    with plt.rc_context():
        matplotlib.rcdefaults()
        if theme == "light":
            sns.set_theme()
        else:
            plt.style.use("dark_background")
        yield


def note(fig) -> None:
    fig.text(0.005, 0.005, NOTE, fontsize=8, alpha=0.7)


# -- header: the gallery, in matplotlib -------------------------------------------

# Wikimedia Commons thumbnails in docs/images, with the credit their licences require
PHOTOS = {
    "lilac_breasted_roller": (
        "330px-Lilac_Breasted_Roller.jpg",
        "Photo: Whit Welles, CC BY 3.0, via Wikimedia Commons",
    ),
    "eastern_rosella": (
        "330px-Platycercus_eximius_diemenensis_male.jpg",
        "Photo: JJ Harrison, CC BY-SA 3.0, via Wikimedia Commons",
    ),
}


def gallery(data: GalleryData, palette_name: str, theme: str) -> None:
    """Lines, grouped bars, a scatter plot and a photo of the bird, in a 2 x 2 grid."""
    with mpl_theme(theme):
        birdcolors.mpl.set_cycle(palette_name)  # the only change from matplotlib's defaults
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(11, 8), layout="constrained")

        for name in SITES:
            ax1.plot(data.months, data.lines[name], label=name)
        ax1.set_xticks([0, 12, 24], YEARS)
        ax1.set(title="Lines", ylabel="Sightings per month")
        ax1.legend()

        x = np.arange(len(YEARS))
        width = 0.8 / len(SITES)
        for i, name in enumerate(SITES):
            ax2.bar(x - 0.4 + width * (i + 0.5), data.bars[name], width, label=name)
        ax2.set_xticks(x, YEARS)
        ax2.set(title="Bars", ylabel="Nests counted")

        for name in SITES:
            ax3.scatter(data.points[name][:, 0], data.points[name][:, 1], label=name)
        ax3.set(title="Scatter", xlabel="Wing length (index)", ylabel="Tail length (index)")

        photo, credit = PHOTOS[palette_name]
        ax4.imshow(plt.imread(OUT / photo))
        ax4.set_axis_off()
        ax4.set_title(bc.palette(palette_name).display_name)
        ax4.text(0.5, -0.03, credit, transform=ax4.transAxes, ha="center", va="top", fontsize=8)

        fig.suptitle(f'bc.palette("{palette_name}")')
        note(fig)
        fig.savefig(OUT / f"header_{palette_name}_{theme}.png", dpi=DPI)
        plt.close(fig)


# -- examples: Bluethroat matrix and density, in each library ---------------------


def bluethroat_matplotlib(data: BluethroatData, theme: str) -> None:
    with mpl_theme(theme):
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")

        im = ax1.imshow(data.corr, cmap="bc.bluethroat", vmin=-1, vmax=1)
        ax1.set_xticks(range(len(TRAITS)), TRAITS, rotation=45)
        ax1.set_yticks(range(len(TRAITS)), TRAITS)
        ax1.set_title("Correlation matrix")
        fig.colorbar(im, ax=ax1)

        cs = ax2.contourf(data.grid_x, data.grid_y, data.density, cmap="bc.bluethroat")
        ax2.set(title="Density", xlabel="Wing length (mm)", ylabel="Mass (g)")
        fig.colorbar(cs, ax=ax2)

        note(fig)
        fig.savefig(OUT / f"bluethroat_matplotlib_{theme}.png", dpi=DPI)
        plt.close(fig)


def bluethroat_seaborn(data: BluethroatData, theme: str) -> None:
    import pandas as pd
    import seaborn as sns

    corr = pd.DataFrame(data.corr, index=TRAITS, columns=TRAITS)
    birds = pd.DataFrame({"Wing length (mm)": data.wing, "Mass (g)": data.mass})
    with seaborn_theme(theme):
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")

        sns.heatmap(corr, cmap="bc.bluethroat", vmin=-1, vmax=1, ax=ax1)
        ax1.set_title("Correlation matrix")

        sns.kdeplot(data=birds, x="Wing length (mm)", y="Mass (g)", fill=True,
                    cmap="bc.bluethroat", cbar=True, ax=ax2)
        ax2.set_title("Density")

        note(fig)
        fig.savefig(OUT / f"bluethroat_seaborn_{theme}.png", dpi=DPI)
        plt.close(fig)


def bluethroat_plotly(data: BluethroatData, theme: str) -> None:
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    import birdcolors.plotly as bcp

    edge = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
    if os.name == "nt" and "BROWSER_PATH" not in os.environ and edge.exists():
        os.environ["BROWSER_PATH"] = str(edge)  # kaleido drives Chrome or Edge to render

    scale = bcp.colorscale("bluethroat")
    fig = make_subplots(rows=1, cols=2, subplot_titles=["Correlation matrix", "Density"],
                        horizontal_spacing=0.15)
    # two colour bars would sit on top of each other at the right, so move the first
    fig.add_trace(go.Heatmap(z=data.corr, x=TRAITS, y=TRAITS, zmin=-1, zmax=1, colorscale=scale,
                             colorbar={"x": 0.43}), row=1, col=1)
    fig.add_trace(go.Histogram2dContour(x=data.wing, y=data.mass, colorscale=scale), row=1, col=2)
    fig.update_yaxes(autorange="reversed", row=1, col=1)  # first row at the top, as in the others
    fig.update_xaxes(title_text="Wing length (mm)", row=1, col=2)
    fig.update_yaxes(title_text="Mass (g)", row=1, col=2)
    fig.add_annotation(text=NOTE, xref="paper", yref="paper", x=0, y=-0.2, showarrow=False,
                       xanchor="left", font={"size": 10})
    fig.update_layout(template="plotly" if theme == "light" else "plotly_dark",
                      width=1100, height=460)
    fig.write_image(OUT / f"bluethroat_plotly_{theme}.png", scale=2)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    birdcolors.mpl.register()
    banner()
    g, b = gallery_data(), bluethroat_data()
    for theme in THEMES:
        gallery(g, "lilac_breasted_roller", theme)
        gallery(g, "eastern_rosella", theme)
        bluethroat_matplotlib(b, theme)
        bluethroat_seaborn(b, theme)
        bluethroat_plotly(b, theme)
    for p in sorted(OUT.iterdir()):
        print(f"{p.relative_to(OUT.parents[1])}  {p.stat().st_size // 1024} KB")
