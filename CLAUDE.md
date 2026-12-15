# birdcolors (Python)

A pure-Python package of bird colour palettes, published to PyPI as `birdcolors`. It ports the R packages birdcolors (Ben Tonelli, Casey Youngflesh) and feathers (Shandiya Balasubramaniam), both MIT. This is a public, general-purpose library, not a CA analytics project: no warehouse, Azure or cricket terminology applies.

Shared skills that apply: `house-rules` (environments, Application Control), `docs-structure`, `git-workflow`.

## Rules

- **No runtime dependencies.** The core (`_color`, `_palette`, `_registry`, `_data`) uses only the standard library. matplotlib and plotly are optional extras, imported inside functions in `mpl.py` and `plotly.py`, never at module level.
- **Never edit colours in `src/birdcolors/_data.py` by hand.** Regenerate them with `scripts/generate_data.py` (see [docs/releasing.md](docs/releasing.md)). Colours must stay exactly as upstream.
- **Keep the credits.** The upstream copyright notices in `LICENSE` and the credits in the README are required by the MIT licence.
- **Palette keys are public API.** Renaming a key breaks users. Add an alias rather than renaming.
- Tests use plotly `graph_objects`, not `plotly.express`, because express needs pandas and pandas isn't a dev dependency.
- Supports Python 3.11+. Develop on 3.12 (`.python-version`).

## Setup

`uv sync`, then `uv run python -m pytest`. Without uv: `python -m venv .venv`, then `.venv\Scripts\python -m pip install -e . pytest matplotlib==3.11.2 plotly==7.2.0`.

## Application Control (WDAC) results

| Package | Version | Date | Machine | Result |
| --- | --- | --- | --- | --- |
| matplotlib (with numpy 2.5.5, pillow 13.0.0, kiwisolver 1.5.1, contourpy 1.4.0) | 3.11.2 | 2026-12-15 | CA laptop, Python 3.12.10 | loads |
| plotly (pure Python, with narwhals 2.31.0) | 7.2.0 | 2026-12-15 | CA laptop, Python 3.12.10 | loads |
| pandas (native `_libs` modules checked) | 3.1.2 | 2026-12-15 | CA laptop, Python 3.12.10 | loads |
| seaborn | 0.13.2 | 2026-12-15 | CA laptop, Python 3.12.10 | loads |
| kaleido (with choreographer 1.4.0), driving the installed Edge | 1.5.2 | 2026-12-15 | CA laptop, Python 3.12.10 | loads, exports PNG |

These are pinned in the `dev` and `docs` dependency groups. Recheck before bumping them. The `docs` group is only for `scripts/make_readme_figures.py`; run it with `uv run --group docs python scripts/make_readme_figures.py` and look at every image it writes.
