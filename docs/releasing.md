# Releasing birdcolors

How to publish a version to PyPI, and how to refresh the palettes from the R packages. Last checked 2026-12-16.

Releases go out from GitHub Actions through PyPI **trusted publishing**: PyPI trusts this repo's [publish workflow](../.github/workflows/publish.yml), so no API token is ever created or stored.

## One-time setup

1. Put the repo on GitHub. Done 2026-12-15: [sgmil3/birdcolors-python](https://github.com/sgmil3/birdcolors-python).
2. Create accounts on [PyPI](https://pypi.org/account/register/) and [TestPyPI](https://test.pypi.org/account/register/), and turn on two-factor authentication (PyPI requires it).
3. On PyPI, open **Your account → Publishing → Add a new pending publisher**, and enter:
   - PyPI project name: `birdcolors`
   - Owner and repository: `sgmil3` and `birdcolors-python`
   - Workflow name: `publish.yml`
   - Environment name: `pypi`

   A pending publisher reserves the name until the first upload creates the project.
4. On GitHub, open **Settings → Environments → New environment**, name it `pypi`, and optionally add yourself as a required reviewer so every release waits for a click.
5. Add the repo's URL to `[project.urls]` in `pyproject.toml`, so PyPI links back to it. Done 2026-12-15.
6. Point the README's images and links at GitHub. Done 2026-12-16. PyPI shows the README but not the repo's files, so a relative path like `docs/images/banner.svg` shows as a broken image there. The README uses full URLs instead: `https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/...` for images and `https://github.com/sgmil3/birdcolors-python/blob/main/...` for links to files. Use the same form for any image or link you add.

## Updating the README figures

The banner and example plots in `docs/images/` are drawn by [scripts/make_readme_figures.py](../scripts/make_readme_figures.py). Every example uses its plotting library's own defaults, with only the colours from birdcolors, and is drawn twice: light (the library's default theme) and dark (`dark_background` for matplotlib and seaborn, `plotly_dark` for plotly). The README shows each pair behind a Light/Dark toggle. After changing it, or when palettes change, redraw them and look at each image before committing:

```bash
uv run --group docs python scripts/make_readme_figures.py
```

Because the README loads its images from `main` on GitHub, a redrawn or new image shows in the README only once it is merged to `main`; until then, check the image file itself. GitHub caches these images for a few minutes after a push.

The `docs` dependency group adds seaborn, pandas and kaleido (plotly's image export). kaleido drives an installed Chrome or Edge; on Windows the script points it at Edge unless `BROWSER_PATH` is set.

## Each release

1. On a branch, bump the version: `uv version --bump minor` (or `patch` / `major`). It updates `pyproject.toml` and `uv.lock`.
2. Add the version and date to [CHANGELOG.md](../CHANGELOG.md).
3. Check locally: `uv run python -m pytest`, then `uv build`.
4. Merge the pull request.
5. On GitHub, **Releases → Draft a new release**, create the tag `v<version>` (for example `v0.2.0`) on `main`, and publish it.
6. The publish workflow checks that the tag matches the version, runs the tests, builds and uploads. Check <https://pypi.org/project/birdcolors/> once it finishes.

A PyPI version can never be uploaded twice, even after you delete it. If a release is wrong, fix it and release the next patch version.

### Trying TestPyPI first

To rehearse without touching the real index, build locally and upload to TestPyPI with a TestPyPI API token:

```bash
uv build
uv publish --publish-url https://test.pypi.org/legacy/ --token <your TestPyPI token>
uv run --isolated --no-project --index https://test.pypi.org/simple/ --with birdcolors python -c "import birdcolors; print(birdcolors.__version__)"
```

Keep the token out of the repo and your shell history. Or add a second pending publisher on TestPyPI and a copy of the workflow that sets `--publish-url`.

## Refreshing the palettes

`src/birdcolors/_data.py` is generated from the R sources by [scripts/generate_data.py](../scripts/generate_data.py), which also checks every colour against the source. When either R package adds or changes palettes:

1. Clone the sources into a scratch folder outside this repo: `git clone --depth 1 https://github.com/cran/birdcolors` and `git clone --depth 1 https://github.com/shandiya/feathers`.
2. Add display names for any new birds to the name tables at the top of the script (and the scientific name, for feathers birds).
3. Run it:

   ```bash
   uv run python -I scripts/generate_data.py <birdcolors>/R/base_colors.R <feathers>/R/feathers.R src/birdcolors/_data.py
   ```

4. Update the palette counts in the tests and the palette table in the README, and the upstream versions in `_data.py`'s header and `LICENSE`.

The script stops with an error if the R files gain a palette it has no name for, so new birds can't slip in unnamed.
