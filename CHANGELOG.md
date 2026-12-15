# Changelog

All notable changes to this package. Versions follow [semantic versioning](https://semver.org/).

## 0.1.0 (unreleased)

First release.

- All 54 palettes from the R package birdcolors 1.0.1, and all 12 from feathers, with the colours exactly as upstream.
- `palette()` with `n`, `reverse` and `expand`, in the same order as birdcolors' `bird_colors()`. Names match in any spelling, and the feathers short names still work.
- `palettes()`, `search()`, `recommended()` and `info()` to find palettes.
- `Palette`: a `list` of hex strings with `reversed()`, `select()`, `expand()`, `rgb`, `rgb255`, `colorscale()`, `to_cmap()`, `contrast()` and Jupyter swatches.
- CIE Lab interpolation (`interpolate()`), matching R's `colorRampPalette(space = "Lab")`.
- WCAG contrast checks (`contrast_ratio()`, `Palette.contrast()`).
- `birdcolors.mpl`: register colormaps, set the colour cycle, draw palette swatches.
- `birdcolors.plotly`: colorscales and templates.
- `bird_colors()` and `get_pal()` aliases with the R argument names.
- README banner, plus example figures drawn by `scripts/make_readme_figures.py` in each library's default style with only the colours changed, each in a light and a dark version behind a toggle: Lilac-breasted Roller and Eastern Rosella charts in matplotlib, and a Bluethroat correlation matrix and density plot in matplotlib, seaborn and plotly. Each palette is shown beside a photograph of its bird, credited to the photographer under its Creative Commons licence.
