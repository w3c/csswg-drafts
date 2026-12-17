#!/usr/bin/env python3
"""Generate ../images/hsl-vs-oklch-interpolation.svg

Two rows of five swatches with the same first and last colors,
interpolated in HSL and in Oklch, with the deltaEOK2 between neighbors.

Usage: python hsl-vs-oklch-interpolation.py
"""

import colorsys
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ in the repository
from swatches import delta_eok2, oklch_to_srgb, svg_start, swatch_row, write_svg

OUTPUT = Path(__file__).resolve().parent.parent / "images" / "hsl-vs-oklch-interpolation.svg"

LIGHTNESS = 0.74
CHROMA = 0.15
HUES = [39, 66, 93, 120, 147]  # equal steps of Oklch hue


def build_rows():
    """Return (heading, sRGB colors, labels) for each row."""
    oklch = [oklch_to_srgb(LIGHTNESS, CHROMA, h) for h in HUES]
    oklch_labels = [f"oklch({LIGHTNESS:.0%} {CHROMA} {h})" for h in HUES]

    # colorsys uses (hue, lightness, saturation), each from 0 to 1.
    # The hue difference between the endpoints is less than half a turn,
    # so linear interpolation takes the shorter arc.
    start = colorsys.rgb_to_hls(*oklch[0])
    end = colorsys.rgb_to_hls(*oklch[-1])
    steps = len(HUES) - 1
    mixed = [
        tuple(a + (b - a) * i / steps for a, b in zip(start, end))
        for i in range(len(HUES))
    ]
    hsl = [colorsys.hls_to_rgb(*m) for m in mixed]
    hsl_labels = [f"hsl({h * 360:.0f} {s:.0%} {l:.0%})" for h, l, s in mixed]

    return [
        ("HSL interpolation", hsl, hsl_labels),
        ("Oklch interpolation", oklch, oklch_labels),
    ]


def build_svg(rows):
    differences = [
        [f"{delta_eok2(a, b):.3f}" for a, b in zip(colors, colors[1:])]
        for _, colors, _ in rows
    ]
    svg = svg_start(
        700, 455,
        "Interpolating between two colors in HSL and in Oklch",
        "Two rows of five colors, both starting at the same coral and ending "
        "at the same green. The top row is interpolated in HSL; the ΔEOK2 between neighboring "
        f'colors is {", ".join(differences[0])}. The bottom row is interpolated in Oklch; '
        f'the ΔEOK2 values are {", ".join(differences[1])}.',
    )

    for n, (heading, colors, labels) in enumerate(rows):
        y = 30 + 220 * n
        svg += swatch_row(y, heading, colors, labels)

        # bracket and difference for each pair of neighboring swatches
        for i, difference in enumerate(differences[n]):
            x = 30 + 130 * i
            svg.append(f'  <path d="M{x + 64} {y + 163}v7h122v-7" fill="none" stroke="#777"/>')
            svg.append(f'  <text x="{x + 125}" y="{y + 187}" font-size="13" text-anchor="middle">ΔEOK2 {difference}</text>')

    return svg


if __name__ == "__main__":
    write_svg(OUTPUT, build_svg(build_rows()))
