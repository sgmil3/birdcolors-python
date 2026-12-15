<p align="center">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/banner.svg" width="100%" alt="birdcolors: colour palettes from the plumage of the world's birds, for matplotlib, plotly, seaborn and any Python plotting library. Shown as a fan of five feathers in the Lilac-breasted Roller's colours: turquoise, salmon, lilac, deep blue and tan.">
</p>

<p align="center">
  <a href="https://pypi.org/project/birdcolors/"><img alt="PyPI version" src="https://img.shields.io/pypi/v/birdcolors?label=pypi&color=A970CB"></a>
  <img alt="Python 3.11 or newer" src="https://img.shields.io/badge/python-3.11%2B-072588">
  <img alt="No dependencies" src="https://img.shields.io/badge/dependencies-none-76CED2">
  <img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-C89858">
</p>

Colour palettes from the plumage of the world's birds, for matplotlib, plotly, seaborn and any other Python plotting library.

The charts below are matplotlib's defaults with one change: the colour cycle, set by `birdcolors.mpl.set_cycle()`. Each sits beside a photo of its bird. Open **Dark theme** to see them on matplotlib's dark background.

<details open>
<summary><b>Light theme</b></summary>
<p align="center">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/header_lilac_breasted_roller_light.png" width="100%" alt="A 2 by 2 grid on matplotlib's default white style: a line chart, a grouped bar chart and a scatter plot in the Lilac-breasted Roller palette, each with five series coloured turquoise, salmon, lilac, deep blue and tan, and a photo of a Lilac-breasted Roller perched on a bare branch showing those colours.">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/header_eastern_rosella_light.png" width="100%" alt="The same 2 by 2 grid in the Eastern Rosella palette, with five series coloured red, yellow, light green, green and dark green, and a photo of a male Eastern Rosella on grass with its red head, white cheeks, yellow underparts and green and blue wings.">
</p>
</details>

<details>
<summary><b>Dark theme</b></summary>
<p align="center">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/header_lilac_breasted_roller_dark.png" width="100%" alt="The same Lilac-breasted Roller grid of three charts and a photo, on matplotlib's dark_background style.">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/header_eastern_rosella_dark.png" width="100%" alt="The same Eastern Rosella grid of three charts and a photo, on matplotlib's dark_background style.">
</p>
</details>

This is a Python port of two R packages, brought together in one place: [birdcolors](https://github.com/bentonelli/birdcolors) by Ben Tonelli and Casey Youngflesh (54 birds from around the world), and [feathers](https://github.com/shandiya/feathers) by Shandiya Balasubramaniam (12 Australian birds). It builds on them with perceptual (CIE Lab) colour ramps, matplotlib colormaps and colour cycles, plotly templates, contrast checks and Jupyter swatches.

The core package is pure Python with no dependencies.

## Install

```bash
pip install birdcolors                 # core only
pip install "birdcolors[matplotlib]"   # with matplotlib helpers
pip install "birdcolors[plotly]"       # with plotly helpers
pip install "birdcolors[all]"          # both
```

With uv: `uv add birdcolors` (or `uv add "birdcolors[all]"`). Python 3.11 or newer.

## Quick start

```python
import birdcolors as bc

bc.palette("Scarlet Macaw")
# Palette('scarlet_macaw', ['#FF3D3F', '#3870C5', '#E0AD04', '#262A31', '#B8CBDE', '#33794A', '#273C93'])

bc.palette("Scarlet Macaw", 3)                 # the first 3 colours
bc.palette("bluethroat", reverse=True)         # reversed
bc.palette("bluethroat", expand=50)            # a smooth 50-colour ramp
bc.palette("galah").select(0, 2, 5)            # pick colours by position
```

Names work in any spelling: `"Cassin's Finch"`, `"cassins_finch"`, `"Cassin_s_Finch"` and `"CASSINS FINCH"` all find the same palette. The original feathers names (`"bee_eater"`, `"oriole"`, `"cassowary"`) still work.

A palette is a plain `list` of `#RRGGBB` strings, so you can pass it anywhere a list of colours is accepted. It also carries the bird's details:

```python
pal = bc.palette("cassowary")
pal.display_name     # 'Southern Cassowary'
pal.scientific_name  # 'Casuarius casuarius'
pal.source           # 'feathers'
pal.rgb              # [(0.741, 0.631, 0.302), ...]  channels 0-1
pal.rgb255           # [(189, 161, 77), ...]
```

In Jupyter, a palette displays as colour swatches.

The full code for every figure in this README is in [scripts/make_readme_figures.py](https://github.com/sgmil3/birdcolors-python/blob/main/scripts/make_readme_figures.py).

## Finding a palette

```python
bc.palettes()                          # every name
bc.palettes(source="feathers")         # Australian birds only
bc.palettes(min_colors=7)              # palettes with 7 or more colours
bc.search("hummingbird")               # by common or scientific name
bc.recommended()                       # birdcolors' picks
# {'continuous': ['cassins_finch', 'ultramarine_lorikeet', 'hildebrandts_starling'],
#  'discrete':   ['lilac_breasted_roller', 'european_goldfinch', 'scarlet_macaw'],
#  'diverging':  ['costas_hummingbird', 'lovely_sunbird', 'bluethroat']}
bc.info("galah")                       # everything about one palette
```

The birdcolors authors chose the recommended palettes as attractive and colour-blind friendly. The others are faithful to the birds, not tested for colour vision deficiency, so check any palette you publish with a simulator such as [Viz Palette](https://projects.susielu.com/viz-palette).

All 66 palettes are listed in the [palette table](#all-palettes) below.

## matplotlib

```python
import matplotlib.pyplot as plt
import birdcolors as bc
import birdcolors.mpl

# A palette is a list of colours
plt.bar(range(5), [3, 5, 2, 6, 4], color=bc.palette("lilac_breasted_roller"))

# Make it the default colour cycle for lines, bars and scatter series
birdcolors.mpl.set_cycle("lilac_breasted_roller")

# Register every palette as a colormap: "bc.<name>" and "bc.<name>_r"
birdcolors.mpl.register()
plt.imshow(data, cmap="bc.bluethroat")

# Or build one colormap without registering
cmap = bc.palette("bluethroat").to_cmap()                              # smooth ramp
cmap = bc.palette("galah").to_cmap("discrete")                         # one band per colour

# See palettes side by side
birdcolors.mpl.show("recommended")
```

The examples in this section and the next two all use the Bluethroat, a diverging palette from deep blue through a pale neutral to rusty brown.

<p align="center">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/330px-Bluethroat_in_Baruipur_February_2024_by_Tisha_Mukherjee_02.jpg" width="330" alt="A Bluethroat perched on a thin stem among dry grass, showing its bright blue throat bordered by a rusty orange band, over a pale belly and brown back.">
  <br><b>Bluethroat</b> · <code>bc.palette("bluethroat")</code>
  <br><sub>Photo: <a href="https://commons.wikimedia.org/wiki/File:Bluethroat_in_Baruipur_February_2024_by_Tisha_Mukherjee_02.jpg">Tisha Mukherjee</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>, via Wikimedia Commons</sub>
</p>

The example below is matplotlib's defaults with the Bluethroat colormap on a correlation matrix and a density plot:

```python
fig, (ax1, ax2) = plt.subplots(1, 2, layout="constrained")
fig.colorbar(ax1.imshow(corr, cmap="bc.bluethroat", vmin=-1, vmax=1), ax=ax1)
fig.colorbar(ax2.contourf(x, y, density, cmap="bc.bluethroat"), ax=ax2)
```

For a diverging palette centred on a value other than the middle of the range, pair the colormap with `matplotlib.colors.TwoSlopeNorm(vcenter=0)`. That's the matplotlib equivalent of `midpoint` in birdcolors' `scale_color_bird()`.

<details open>
<summary><b>Light theme</b></summary>
<p align="center">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/bluethroat_matplotlib_light.png" width="100%" alt="Two matplotlib plots in the Bluethroat colormap on matplotlib's default white style. Left: a correlation matrix, deep blue for minus one through a pale neutral at zero to dark brown for plus one. Right: a filled density contour plot of wing length against mass with two peaks, shading from blue at low density to brown at the peaks.">
</p>
</details>

<details>
<summary><b>Dark theme</b></summary>
<p align="center">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/bluethroat_matplotlib_dark.png" width="100%" alt="The same two matplotlib plots in the Bluethroat colormap on matplotlib's dark_background style.">
</p>
</details>

## seaborn

seaborn takes a palette as `palette=` and a colormap as `cmap=`:

```python
import seaborn as sns
import birdcolors as bc
import birdcolors.mpl

birdcolors.mpl.register()                                  # so cmap="bc.bluethroat" works

sns.heatmap(corr, cmap="bc.bluethroat", vmin=-1, vmax=1)
sns.kdeplot(data=birds, x="wing", y="mass", fill=True, cmap="bc.bluethroat", cbar=True)

sns.scatterplot(data=df, x="wing", y="tail", hue="site", palette=bc.palette("galah"))
sns.set_palette(bc.palette("galah"))                       # default for every plot
```

seaborn mutes bar and box fills to 75% saturation by default. Pass `saturation=1` to `barplot`, `boxplot` and similar to get the bird's true colours.

The example uses seaborn's default theme (`sns.set_theme()`). seaborn has no dark theme of its own, so the dark version uses matplotlib's `dark_background` style.

<details open>
<summary><b>Light theme</b></summary>
<p align="center">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/bluethroat_seaborn_light.png" width="100%" alt="The same correlation matrix and density plot drawn by seaborn in the Bluethroat colormap, on seaborn's default grey-grid theme. The density is a filled kernel density estimate with two peaks.">
</p>
</details>

<details>
<summary><b>Dark theme</b></summary>
<p align="center">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/bluethroat_seaborn_dark.png" width="100%" alt="The same seaborn correlation matrix and density plot in the Bluethroat colormap, on matplotlib's dark_background style.">
</p>
</details>

## plotly

```python
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import birdcolors as bc
import birdcolors.plotly

# Discrete colours
px.bar(df, x="site", y="nests", color="site", color_discrete_sequence=bc.palette("galah"))

# Colour scales (interpolated in Lab, so plotly's blending stays smooth)
scale = birdcolors.plotly.colorscale("bluethroat")
go.Heatmap(z=corr, x=traits, y=traits, zmin=-1, zmax=1, colorscale=scale)
go.Histogram2dContour(x=wing, y=mass, colorscale=scale)
px.imshow(corr, color_continuous_scale=scale, color_continuous_midpoint=0)

# Make a palette the default for every figure
birdcolors.plotly.register_template("galah")
pio.templates.default = "plotly+bc.galah"
```

The example uses plotly's default `plotly` template, and `plotly_dark` for the dark version.

<details open>
<summary><b>Light theme</b></summary>
<p align="center">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/bluethroat_plotly_light.png" width="100%" alt="The same correlation matrix and density plot drawn by plotly in the Bluethroat colorscale, with plotly's default template. The density is a filled two-dimensional histogram contour with two peaks.">
</p>
</details>

<details>
<summary><b>Dark theme</b></summary>
<p align="center">
  <img src="https://raw.githubusercontent.com/sgmil3/birdcolors-python/main/docs/images/bluethroat_plotly_dark.png" width="100%" alt="The same plotly correlation matrix and density plot in the Bluethroat colorscale, with plotly's plotly_dark template.">
</p>
</details>

## Any other library

Anything that takes colour names or hex codes works with a palette as it is: bokeh, altair, pygal, plotnine, folium and so on. Use `pal.rgb` or `pal.rgb255` where a library wants tuples, and `pal.expand(n)` when you need more colours than the bird has.

To build a ramp from a few of a bird's colours, as the feathers README does with `colorRampPalette()`:

```python
seq = bc.palette("eastern_rosella").select(1, 3, 4).expand(50)     # sequential
div = bc.palette("oriole").select(0, 4, 9).expand(50)              # diverging
bc.interpolate(["#1C4070", "#FFFFFF", "#6A3816"], 11)              # any colours
```

For a sequential ramp, pick colours that get steadily darker and stay close in hue. The feathers README pairs the rosella's yellow with its blue (`select(1, 6)`), but that ramp passes through flat grey in the middle. Yellow to olive to dark green (`select(1, 3, 4)`) keeps its colour the whole way.

`expand` and `interpolate` blend in CIE Lab, as R's `colorRampPalette(space = "Lab")` does, so lightness changes evenly instead of dipping through grey.

## Accessibility

Chart marks need a contrast of at least 3:1 against their background (WCAG 2.1 AA). Check a palette before you use it:

```python
bc.palette("galah").contrast("#FFFFFF")
# [1.4, 2.0, 4.0, 2.0, 3.2, 7.3]  - the first, second and fourth are too pale on white
bc.contrast_ratio("#D05478", "#FFFFFF")
```

Don't rely on colour alone to carry meaning. Label series directly or vary the marker shape too.

## Coming from R

| R                                                                   | Python                                                 |
| ------------------------------------------------------------------- | ------------------------------------------------------ |
| `bird_colors("Scarlet Macaw")`                                      | `bc.palette("Scarlet Macaw")`                          |
| `bird_colors("Bluethroat", 4, reverse = TRUE, expand_palette = 15)` | `bc.palette("Bluethroat", 4, reverse=True, expand=15)` |
| `get_pal("spotted_pardalote")`                                      | `bc.palette("spotted_pardalote")`                      |
| `get_pal("eastern_rosella")[c(2, 7)]`                               | `bc.palette("eastern_rosella").select(1, 6)` (0-based) |
| `colorRampPalette(cols, space = "Lab")(50)`                         | `bc.interpolate(cols, 50)`                             |
| `bird_menu("rec")`                                                  | `bc.recommended()`                                     |
| `bird_menu("all")`                                                  | `bc.palettes()`                                        |
| `bird_search("Hummingbird")`                                        | `bc.search("Hummingbird")`                             |
| `bird_palette_visualizer("rec")` / `print_pal(x)`                   | `birdcolors.mpl.show("recommended")`                   |
| `scale_color_bird(cols)`                                            | `bc.palette(...).to_cmap()` or `.colorscale()`         |

`bc.bird_colors()` and `bc.get_pal()` also exist, with the R argument names, to make porting code easier.

## All palettes

<details>
<summary>All 66 palettes</summary>

| Name                            | Bird                                          | Colours | Source     | Recommended for |
| ------------------------------- | --------------------------------------------- | ------- | ---------- | --------------- |
| `scarlet_tanager`               | Scarlet Tanager                               | 2       | birdcolors | -               |
| `indigo_bunting`                | Indigo Bunting                                | 2       | birdcolors | -               |
| `pine_warbler`                  | Pine Warbler                                  | 2       | birdcolors | -               |
| `varied_thrush`                 | Varied Thrush                                 | 2       | birdcolors | -               |
| `cassins_finch`                 | Cassin's Finch                                | 2       | birdcolors | continuous      |
| `barn_swallow`                  | Barn Swallow                                  | 2       | birdcolors | -               |
| `northern_cardinal`             | Northern Cardinal                             | 2       | birdcolors | -               |
| `eastern_screech_owl`           | Eastern Screech-Owl                           | 2       | birdcolors | -               |
| `adelie_penguin`                | Adelie Penguin                                | 2       | birdcolors | -               |
| `emperor_penguin`               | Emperor Penguin                               | 2       | birdcolors | -               |
| `lazuli_bunting`                | Lazuli Bunting                                | 3       | birdcolors | -               |
| `allens_hummingbird`            | Allen's Hummingbird                           | 3       | birdcolors | -               |
| `thick_billed_euphonia`         | Thick-billed Euphonia                         | 3       | birdcolors | -               |
| `yellow_headed_amazon`          | Yellow-headed Amazon                          | 3       | birdcolors | -               |
| `costas_hummingbird`            | Costa's Hummingbird                           | 3       | birdcolors | diverging       |
| `andean_cock_of_the_rock`       | Andean Cock-of-the-rock                       | 3       | birdcolors | -               |
| `lovely_sunbird`                | Lovely Sunbird                                | 3       | birdcolors | diverging       |
| `curl_crested_jay`              | Curl-crested Jay                              | 3       | birdcolors | -               |
| `northern_shoveler`             | Northern Shoveler                             | 3       | birdcolors | -               |
| `blue_footed_booby`             | Blue-footed Booby                             | 3       | birdcolors | -               |
| `tufted_titmouse`               | Tufted Titmouse                               | 3       | birdcolors | -               |
| `eastern_bluebird`              | Eastern Bluebird                              | 3       | birdcolors | -               |
| `belted_kingfisher`             | Belted Kingfisher                             | 4       | birdcolors | -               |
| `gray_crowned_rosy_finch`       | Gray-crowned Rosy-Finch                       | 4       | birdcolors | -               |
| `elegant_euphonia`              | Elegant Euphonia                              | 4       | birdcolors | -               |
| `black_spotted_bare_eye`        | Black-spotted Bare-eye                        | 4       | birdcolors | -               |
| `painted_bunting`               | Painted Bunting                               | 4       | birdcolors | -               |
| `malayan_crested_fireback`      | Malayan Crested Fireback                      | 4       | birdcolors | -               |
| `sparkling_violetear`           | Sparkling Violetear                           | 4       | birdcolors | -               |
| `roseate_spoonbill`             | Roseate Spoonbill                             | 4       | birdcolors | -               |
| `yellow_bellied_sapsucker`      | Yellow-bellied Sapsucker                      | 4       | birdcolors | -               |
| `blue_jay`                      | Blue Jay                                      | 4       | birdcolors | -               |
| `king_penguin`                  | King Penguin                                  | 4       | birdcolors | -               |
| `paradise_tanager`              | Paradise Tanager                              | 5       | birdcolors | -               |
| `hairy_crested_antbird`         | Hairy-crested Antbird                         | 5       | birdcolors | -               |
| `keel_billed_toucan`            | Keel-billed Toucan                            | 5       | birdcolors | -               |
| `lilac_breasted_roller`         | Lilac-breasted Roller                         | 5       | birdcolors | discrete        |
| `lesser_yellow_headed_vulture`  | Lesser Yellow-headed Vulture                  | 5       | birdcolors | -               |
| `tricolored_heron`              | Tricolored Heron                              | 5       | birdcolors | -               |
| `northern_parula`               | Northern Parula                               | 5       | birdcolors | -               |
| `variable_sunbird`              | Variable Sunbird                              | 5       | birdcolors | -               |
| `ultramarine_lorikeet`          | Ultramarine Lorikeet                          | 5       | birdcolors | continuous      |
| `hildebrandts_starling`         | Hildebrandt's Starling                        | 5       | birdcolors | continuous      |
| `bluethroat`                    | Bluethroat                                    | 5       | birdcolors | diverging       |
| `agami_heron`                   | Agami Heron                                   | 5       | birdcolors | -               |
| `ruby_throated_hummingbird`     | Ruby-throated Hummingbird                     | 5       | birdcolors | -               |
| `european_goldfinch`            | European Goldfinch                            | 6       | birdcolors | discrete        |
| `black_backed_dwarf_kingfisher` | Black-backed Dwarf-Kingfisher                 | 6       | birdcolors | -               |
| `blue_pitta`                    | Blue Pitta                                    | 6       | birdcolors | -               |
| `brown_pelican`                 | Brown Pelican                                 | 6       | birdcolors | -               |
| `scarlet_macaw`                 | Scarlet Macaw                                 | 7       | birdcolors | discrete        |
| `eastern_cattle_egret`          | Eastern Cattle Egret                          | 7       | birdcolors | -               |
| `scaly_ground_roller`           | Scaly Ground-Roller                           | 8       | birdcolors | -               |
| `wood_duck`                     | Wood Duck                                     | 9       | birdcolors | -               |
| `spotted_pardalote`             | Spotted Pardalote (_Pardalotus punctatus_)    | 6       | feathers   | -               |
| `plains_wanderer`               | Plains-wanderer (_Pedionomus torquatus_)      | 7       | feathers   | -               |
| `rainbow_bee_eater`             | Rainbow Bee-eater (_Merops ornatus_)          | 7       | feathers   | -               |
| `rose_crowned_fruit_dove`       | Rose-crowned Fruit-Dove (_Ptilinopus regina_) | 8       | feathers   | -               |
| `eastern_rosella`               | Eastern Rosella (_Platycercus eximius_)       | 7       | feathers   | -               |
| `olive_backed_oriole`           | Olive-backed Oriole (_Oriolus sagittatus_)    | 10      | feathers   | -               |
| `princess_parrot`               | Princess Parrot (_Polytelis alexandrae_)      | 8       | feathers   | -               |
| `superb_fairy_wren`             | Superb Fairy-wren (_Malurus cyaneus_)         | 5       | feathers   | -               |
| `southern_cassowary`            | Southern Cassowary (_Casuarius casuarius_)    | 8       | feathers   | -               |
| `eastern_yellow_robin`          | Eastern Yellow Robin (_Eopsaltria australis_) | 7       | feathers   | -               |
| `galah`                         | Galah (_Eolophus roseicapilla_)               | 6       | feathers   | -               |
| `blue_winged_kookaburra`        | Blue-winged Kookaburra (_Dacelo leachii_)     | 11      | feathers   | -               |

</details>

## Credits

The palettes are the work of the authors of the R packages. Please cite them if you use these colours in published work.

- **birdcolors**: Tonelli, B.A., Youngflesh, C. (2026) birdcolors: Create Palettes from the Colors of the World's Birds. R package version 1.0.1. Contributors: Chris Sayers, Ellie Magaldi. <https://github.com/bentonelli/birdcolors>
- **feathers**: Balasubramaniam, S. (2021) feathers: Colour Palettes Based On Australian Bird Plumage. <https://github.com/shandiya/feathers>. Where males and females of a species look different, feathers uses the female's colours, to highlight the often-overlooked beauty of female birds.

Both R packages are MIT licensed, as is this package. See [LICENSE](https://github.com/sgmil3/birdcolors-python/blob/main/LICENSE) for the full notices.

The bird photographs in this README are not covered by the MIT licence. They come from Wikimedia Commons, as 330-pixel-wide thumbnails of the originals, under their photographers' own licences:

- Lilac-breasted Roller: [Whit Welles](https://commons.wikimedia.org/wiki/File:Lilac_Breasted_Roller.jpg), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- Eastern Rosella (_Platycercus eximius diemenensis_, male): [JJ Harrison](https://commons.wikimedia.org/wiki/File:Platycercus_eximius_diemenensis_male.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- Bluethroat: [Tisha Mukherjee](https://commons.wikimedia.org/wiki/File:Bluethroat_in_Baruipur_February_2024_by_Tisha_Mukherjee_02.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Development

```bash
uv sync                      # create .venv with the dev tools
uv run python -m pytest      # run the tests
uv build                     # build the sdist and wheel into dist/
```

Without uv: `python -m venv .venv`, then `.venv\Scripts\python -m pip install -e . pytest matplotlib plotly` (on macOS or Linux, `.venv/bin/python`), then `.venv\Scripts\python -m pytest`.

The palette colours in `src/birdcolors/_data.py` are generated from the R sources. Don't edit them by hand; see [docs/releasing.md](https://github.com/sgmil3/birdcolors-python/blob/main/docs/releasing.md) for how to refresh them and how to publish a release.
