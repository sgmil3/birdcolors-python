"""Generate src/birdcolors/_data.py from the upstream R sources.

Usage: python -I gen_data.py <birdcolors base_colors.R> <feathers feathers.R> <out _data.py>
"""

import json
import re
import sys
from pathlib import Path

ENTRY = re.compile(r"(\w+)\s*=\s*c\(([^)]*)\)", re.S)
HEX = re.compile(r'"(#[0-9A-Fa-f]{6})"')


def parse(path, list_name):
    text = Path(path).read_text(encoding="utf-8")
    start = text.index(f"{list_name} <- list(")
    # crude but sufficient: the list body ends at the first line that is just ")"
    body = text[start:]
    end = re.search(r"\n\)\s*\n", body).start()
    body = body[: end + 2]
    out = {}
    for name, inner in ENTRY.findall(body):
        cols = HEX.findall(inner)
        if cols:
            out[name] = cols
    return out


# upstream name -> display name (common name). Keys are derived from the display name.
BIRDCOLORS_NAMES = {
    "Scarlet_Tanager": "Scarlet Tanager",
    "Indigo_Bunting": "Indigo Bunting",
    "Pine_Warbler": "Pine Warbler",
    "Varied_Thrush": "Varied Thrush",
    "Cassin_s_Finch": "Cassin's Finch",
    "Barn_Swallow": "Barn Swallow",
    "Northern_Cardinal": "Northern Cardinal",
    "Eastern_Screech_Owl": "Eastern Screech-Owl",
    "Adelie_Penguin": "Adelie Penguin",
    "Emperor_Penguin": "Emperor Penguin",
    "Lazuli_Bunting": "Lazuli Bunting",
    "Allen_s_Hummingbird": "Allen's Hummingbird",
    "Thick_billed_Euphonia": "Thick-billed Euphonia",
    "Yellow_headed_Amazon": "Yellow-headed Amazon",
    "Costa_s_Hummingbird": "Costa's Hummingbird",
    "Andean_Cock_of_the_Rock": "Andean Cock-of-the-rock",
    "Lovely_Sunbird": "Lovely Sunbird",
    "Curl_crested_Jay": "Curl-crested Jay",
    "Northern_Shoveler": "Northern Shoveler",
    "Blue_footed_Booby": "Blue-footed Booby",
    "Tufted_Titmouse": "Tufted Titmouse",
    "Eastern_Bluebird": "Eastern Bluebird",
    "Belted_Kingfisher": "Belted Kingfisher",
    "Gray_crowned_Rosy_finch": "Gray-crowned Rosy-Finch",
    "Elegant_Euphonia": "Elegant Euphonia",
    "Black_spotted_Bare_eye": "Black-spotted Bare-eye",
    "Painted_Bunting": "Painted Bunting",
    "Malayan_Crested_Fireback": "Malayan Crested Fireback",
    "Sparkling_Violetear": "Sparkling Violetear",
    "Roseate_Spoonbill": "Roseate Spoonbill",
    "Yellow_bellied_Sapsucker": "Yellow-bellied Sapsucker",
    "Blue_Jay": "Blue Jay",
    "King_Penguin": "King Penguin",
    "Paradise_Tanager": "Paradise Tanager",
    "Hairy_crested_Antbird": "Hairy-crested Antbird",
    "Keel_billed_Toucan": "Keel-billed Toucan",
    "Lilac_breasted_Roller": "Lilac-breasted Roller",
    "Lesser_Yellow_headed_Vulture": "Lesser Yellow-headed Vulture",
    "Tricolored_Heron": "Tricolored Heron",
    "Northern_Parula": "Northern Parula",
    "Variable_Sunbird": "Variable Sunbird",
    "Ultramarine_Lorikeet": "Ultramarine Lorikeet",
    "Hildebrandt_s_Starling": "Hildebrandt's Starling",
    "Bluethroat": "Bluethroat",
    "Agami_Heron": "Agami Heron",
    "Ruby_throated_Hummingbird": "Ruby-throated Hummingbird",
    "European_Goldfinch": "European Goldfinch",
    "Black_backed_Dwarf_Kingfisher": "Black-backed Dwarf-Kingfisher",
    "Blue_Pitta": "Blue Pitta",
    "Brown_Pelican": "Brown Pelican",
    "Scarlet_Macaw": "Scarlet Macaw",
    "Eastern_Cattle_Egret": "Eastern Cattle Egret",
    "Scaly_Ground_Roller": "Scaly Ground-Roller",
    "Wood_Duck": "Wood Duck",
}

# Recommended palettes, from rec_bird_palettes in birdcolors (R calls diverging "divergent").
RECOMMENDED = {
    "Ultramarine_Lorikeet": "continuous",
    "Hildebrandt_s_Starling": "continuous",
    "Cassin_s_Finch": "continuous",
    "Lilac_breasted_Roller": "discrete",
    "Scarlet_Macaw": "discrete",
    "European_Goldfinch": "discrete",
    "Bluethroat": "diverging",
    "Lovely_Sunbird": "diverging",
    "Costa_s_Hummingbird": "diverging",
}

# upstream name -> (display name, scientific name), from the feathers README headings.
FEATHERS_NAMES = {
    "spotted_pardalote": ("Spotted Pardalote", "Pardalotus punctatus"),
    "plains_wanderer": ("Plains-wanderer", "Pedionomus torquatus"),
    "bee_eater": ("Rainbow Bee-eater", "Merops ornatus"),
    "rose_crowned_fruit_dove": ("Rose-crowned Fruit-Dove", "Ptilinopus regina"),
    "eastern_rosella": ("Eastern Rosella", "Platycercus eximius"),
    "oriole": ("Olive-backed Oriole", "Oriolus sagittatus"),
    "princess_parrot": ("Princess Parrot", "Polytelis alexandrae"),
    "superb_fairy_wren": ("Superb Fairy-wren", "Malurus cyaneus"),
    "cassowary": ("Southern Cassowary", "Casuarius casuarius"),
    "yellow_robin": ("Eastern Yellow Robin", "Eopsaltria australis"),
    "galah": ("Galah", "Eolophus roseicapilla"),
    "blue_winged_kookaburra": ("Blue-winged Kookaburra", "Dacelo leachii"),
}


def q(v):
    return "None" if v is None else json.dumps(v)


def slug(display):
    s = display.replace("'", "").lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def main(bc_path, fe_path, out_path):
    bc = parse(bc_path, "bird_palettes")
    fe = parse(fe_path, "feathers_palettes")
    assert set(bc) == set(BIRDCOLORS_NAMES), set(bc) ^ set(BIRDCOLORS_NAMES)
    assert set(fe) == set(FEATHERS_NAMES), set(fe) ^ set(FEATHERS_NAMES)

    rows = []
    for up, cols in bc.items():
        disp = BIRDCOLORS_NAMES[up]
        rows.append((slug(disp), disp, None, "birdcolors", up, RECOMMENDED.get(up), cols))
    for up, cols in fe.items():
        disp, sci = FEATHERS_NAMES[up]
        rows.append((slug(disp), disp, sci, "feathers", up, None, cols))

    keys = [r[0] for r in rows]
    assert len(keys) == len(set(keys)), "duplicate keys"

    lines = [
        '"""Palette data.',
        "",
        "Generated from the upstream R sources; do not edit the colours by hand.",
        "",
        "- birdcolors 1.0.1 (CRAN, 2026-04-03), R/base_colors.R. MIT, (c) 2026 Benjamin Tonelli.",
        "  https://github.com/bentonelli/birdcolors",
        "- feathers 0.0.0.9000 (GitHub), R/feathers.R. MIT, (c) 2021 Shandiya Balasubramaniam.",
        "  https://github.com/shandiya/feathers",
        "",
        "Colours are kept exactly as upstream wrote them (including case), in upstream order.",
        "Each row: (key, display name, scientific name, source, upstream name, recommended use, colours).",
        '"""',
        "",
        "from __future__ import annotations",
        "",
        "PALETTE_ROWS: tuple[",
        "    tuple[str, str, str | None, str, str, str | None, tuple[str, ...]], ...",
        "] = (",
    ]
    for key, disp, sci, src, up, rec, cols in rows:
        col_txt = ", ".join(q(c) for c in cols)
        lines.append(f"    ({q(key)}, {q(disp)}, {q(sci)}, {q(src)}, {q(up)}, {q(rec)},")
        lines.append(f"     ({col_txt}{',' if len(cols) == 1 else ''})),")
    lines.append(")")
    lines.append("")
    text = "\n".join(lines)
    # check the generated file parses and round-trips to the upstream colours
    ns = {}
    exec(compile(text, out_path, "exec"), ns)
    got = {r[4]: list(r[6]) for r in ns["PALETTE_ROWS"]}
    assert got == {**bc, **fe}, "colour mismatch"
    Path(out_path).write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {len(rows)} palettes ({len(bc)} birdcolors, {len(fe)} feathers) to {out_path}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
